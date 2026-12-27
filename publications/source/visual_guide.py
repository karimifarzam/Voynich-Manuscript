"""Typeset the visual guide to Beinecke MS 408.

The guide is written as one HTML document with a fixed 1280 x 800 page, printed to PDF by
headless Chromium and then given bookmarks and metadata with PyMuPDF. Every manuscript image
is cropped from the tracked facsimile; every chart reads its numbers from a table in this
repository or computes them from the transcriptions.

Run from the repository root:
    python publications/source/visual_guide.py

Set VOYNICH_CHROME to a Chrome or Chromium executable if one is not found automatically.
"""
import csv
import glob
import html
import io
import os
import re
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

import pymupdf
from PIL import Image

from paths import BUILD, ROOT, SCAN

HERE = Path(__file__).resolve().parent
FONTS = HERE / 'fonts'
OUT = BUILD / 'visual-guide'
IMG = OUT / 'img'
VS = ROOT / 'research' / 'visual-sources'
REPO = 'https://github.com/karimifarzam/Voynich-Manuscript/blob/main/'
YALE = 'https://collections.library.yale.edu/catalog/2002046'
sys.path.insert(0, str(ROOT / 'text-analysis/boundaries'))
import ivtff  # noqa: E402

E = html.escape

# Seven kinds of page, named for their pictures, with one colour each.
SECTIONS = {
    'herbal': ('Herbal', '#4A9D6F'),
    'astronomical': ('Astronomical', '#4F7BE0'),
    'zodiac': ('Zodiac', '#E09A2E'),
    'biological': ('Bathing', '#2DA5B5'),
    'cosmological': ('Cosmological', '#9172DE'),
    'pharmaceutical': ('Pharmaceutical', '#E06D48'),
    'stars': ('Recipes', '#D6577A'),
    'text only': ('Text only', '#B9B9BE'),
    'marginal writing': ('Text only', '#B9B9BE'),
    'binding / flyleaf': ('Binding', '#E3E3E8'),
}
CHAPTERS = [
    ('book', 'The book', 'What it is made of, how it is organized and where it has been.'),
    ('inside', 'Inside the book', 'Seven kinds of page, from plants to stars.'),
    ('writing', 'The writing', 'An unknown script whose words follow a strict pattern.'),
    ('reading', 'Attempts at reading', 'A century of solutions, put to the test.'),
    ('between', 'Between the words', 'New measurements of the spaces in the text.'),
    ('hypothesis', 'The hypothesis', 'A Jewish mystical handbook? The case and its tests.'),
]


def read_csv(path):
    with (ROOT / path).open(newline='', encoding='utf-8') as stream:
        return list(csv.DictReader(stream))


# ---------------------------------------------------------------- images

class Pictures:
    """Crop the facsimile and repository images into JPEG files beside the HTML."""

    def __init__(self):
        IMG.mkdir(parents=True, exist_ok=True)
        self.doc = pymupdf.open(SCAN)
        self.cache = {}

    def page(self, n):
        if n not in self.cache:
            page = self.doc[n - 1]
            raw = self.doc.extract_image(page.get_images()[0][0])['image']
            self.cache[n] = Image.open(io.BytesIO(raw)).convert('RGB')
        return self.cache[n]

    @staticmethod
    def crop(im, box):
        if not box:
            return im
        l, t, r, b = box
        return im.crop((round(l * im.width), round(t * im.height), round(r * im.width), round(b * im.height)))

    def save(self, im, name, side=1700, quality=82):
        im = im.copy()
        im.thumbnail((side, side), Image.Resampling.LANCZOS)
        im.save(IMG / f'{name}.jpg', quality=quality, optimize=True)
        return f'img/{name}.jpg'

    def scan(self, n, box=None, name=None, side=1700):
        return self.save(self.crop(self.page(n), box), name or f'scan{n:03d}', side)

    def file(self, path, box=None, name=None, side=1700):
        with Image.open(path) as im:
            return self.save(self.crop(im.convert('RGB'), box), name or Path(path).stem, side)

    def close(self):
        self.doc.close()


# ---------------------------------------------------------------- data

def register():
    rows = read_csv('inputs/facsimile/scan-register.csv')
    for r in rows:
        r['n'] = int(r['pdf_page'])
        r['kind'] = r['illustration_class'].split(';')[0].strip()
        r['first'] = re.split(r'\s*/\s*', r['folio_or_panels'])[0]
    return rows


def scan_variables(rows):
    """Currier language and Davis hand of the first panel on each scan (ZL headers)."""
    pages = {p.name: p for p in ivtff.load('ZL')}
    out = {}
    for r in rows:
        page = pages.get(r['first'])
        if page:
            out[r['n']] = (page.variables.get('L', ''), page.variables.get('H', ''))
    return out


def word_counts():
    """Plain ZL word tokens, counting every doubtful space as a break."""
    words = [t.text for p in ivtff.load('ZL') for l in p.loci for t in l.tokens if t.clean]
    return words, Counter(words)


# ---------------------------------------------------------------- charts

def svg(w, h, body, cls=''):
    return f'<svg class="{cls}" width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">{body}</svg>'


def book_strip(rows, w=1136, h=56, value=None, colors=None, codex_only=False):
    """One bar per scan in book order."""
    rows = [r for r in rows if not codex_only or 3 <= r['n'] <= 206]
    step = w / len(rows)
    bars = []
    for i, r in enumerate(rows):
        key = value(r) if value else r['kind']
        color = (colors or {k: v[1] for k, v in SECTIONS.items()}).get(key, '#E3E3E8')
        bars.append(f'<rect x="{i * step:.2f}" y="0" width="{max(step - 1.1, .8):.2f}" height="{h}" rx="1.2" fill="{color}"/>')
    return svg(w, h, ''.join(bars)), step, rows


TICKS = [('f1r', 'f1'), ('f33r', 'f33'), ('f57r', 'f57'), ('f67r1', 'f67'), ('f75r', 'f75'),
         ('f88r', 'f88'), ('f103r', 'f103'), ('f116v', 'f116')]


def folio_ticks(rows, step, marks=TICKS, w=1136):
    index = {r['first']: i for i, r in enumerate(rows)}
    out = []
    for folio, label in marks:
        i = index[folio]
        x = i * step + step / 2
        anchor = 'start' if x < 20 else 'end' if x > w - 20 else 'middle'
        out.append(f'<line x1="{x:.1f}" y1="0" x2="{x:.1f}" y2="6" stroke="#86868b" stroke-width="1"/>'
                   f'<text x="{x:.1f}" y="20" text-anchor="{anchor}" class="tick">{E(label)}</text>')
    return svg(w, 24, ''.join(out))


def hbar(items, w, row=34, label_w=110, value_fmt='{:,}', color='#1d1d1f', mono=True):
    top = max(v for _, v in items)
    span = w - label_w - 70
    parts = []
    for i, (label, v) in enumerate(items):
        y = i * row
        bw = span * v / top
        cls = 'evatick' if mono else 'lab'
        parts.append(f'<text x="0" y="{y + row / 2 + 5}" class="{cls}">{E(label)}</text>'
                     f'<rect x="{label_w}" y="{y + 7}" width="{bw:.1f}" height="{row - 14}" rx="4" fill="{color}"/>'
                     f'<text x="{label_w + bw + 10:.1f}" y="{y + row / 2 + 5}" class="val">{value_fmt.format(v)}</text>')
    return svg(w, row * len(items), ''.join(parts))


# ---------------------------------------------------------------- page furniture

class Guide:
    def __init__(self):
        self.pages = []

    def add(self, key, chapter, title, body, theme='light', style=''):
        n = len(self.pages) + 1
        foot = ''
        if key != 'cover':
            label = dict((c[0], c[1]) for c in CHAPTERS).get(chapter, '')
            left = 'The Voynich Manuscript' + (f'<span class="dot">·</span>{E(label)}' if label else '')
            foot = (f'<footer><span>{left}</span>'
                    f'<span><a href="#contents">Contents</a><span class="num">{n:02d}</span></span></footer>')
        self.pages.append((key, chapter, title))
        return (f'<section class="page {theme}" id="{key}" style="{style}">{body}{foot}</section>')


def head(eyebrow, title, lede=None, color=None):
    style = f' style="color:{color}"' if color else ''
    out = f'<div class="eyebrow"{style}>{E(eyebrow)}</div><h2>{title}</h2>'
    if lede:
        out += f'<p class="lede">{lede}</p>'
    return out


def links(*items):
    return '<div class="links">' + ''.join(f'<a class="more" href="{u}">{E(t)}</a>' for t, u in items) + '</div>'


def eva(word):
    return f'<span class="eva">{E(word)}</span>'


def figure(src, caption=None, cls='', style=''):
    cap = f'<figcaption>{caption}</figcaption>' if caption else ''
    return f'<figure class="{cls}" style="{style}"><img src="{src}" alt="">{cap}</figure>'


def spell(n):
    words = ('zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine')
    return words[int(n)] if int(n) < 10 else str(n)


def stat(value, label, cls=''):
    return f'<div class="stat {cls}"><div class="v">{value}</div><div class="l">{label}</div></div>'


# ---------------------------------------------------------------- the pages

# ---------------------------------------------------------------- the hypothesis chapter

HY, HYD = '#5E5CE6', '#9B99FF'
CHIPS = {'seen': 'Observed', 'lead': 'Suggestive', 'open': 'Not yet found', 'fail': 'Test failed', 'ctx': 'Context'}
ZODIAC = [  # sign, Hebrew month, figures on the wheel, days in the month, image, festival
    ('Pisces', 'Adar', '29', '29', 'pisces', ''), ('Aries', 'Nisan', '30', '30', 'aries', 'Passover'),
    ('Taurus', 'Iyar', '30', '29', 'taurus', ''), ('Gemini', 'Sivan', '30', '30', 'gemini', 'Shavuot'),
    ('Cancer', 'Tammuz', '30', '29', 'cancer', ''), ('Leo', 'Av', '30', '30', 'leo', ''),
    ('Virgo', 'Elul', '30', '29', 'virgo', ''), ('Libra', 'Tishri', '30', '30', 'libra', 'Sukkot'),
    ('Scorpio', 'Marheshvan', '30', '29–30', 'scorpio', ''), ('Sagittarius', 'Kislev', '30', '29–30', 'sagittarius', ''),
    ('Capricorn', 'Tevet', '', '', None, ''), ('Aquarius', 'Shevat', '', '', None, '')]


def chip(kind, text=None):
    return f'<span class="chip {kind}">{E(text or CHIPS[kind])}</span>'


def stands(text):
    return f'<div class="stands"><b>Where it stands</b><span>{text}</span></div>'


def hypothesis(g, pics, rows, counts_by):
    """The hypothesis chapter: the proposal, six lines of evidence, the story, the plants, the tests."""
    out = []
    H = VS / 'hypothesis'

    def im(name, box=None, side=1500):
        return pics.file(H / f'{name}.jpg', box, f'hy-{name}' + ('' if box is None else '-c'), side)

    def ev(n, title, lede):
        return head(f'The hypothesis · Evidence {n} of 6', title, lede, HY)

    # Opener ----------------------------------------------------------------
    out.append(g.add('hypothesis', 'hypothesis', 'A book for the Bride', f'''
      <div class="hy-hero"><img src="{im('enclosure')}" alt=""><div class="main-cap">Folio 82r. Bathers wearing bands and crowns</div></div>
      <div class="hy-open">
        <div><div class="eyebrow" style="color:{HYD}">The hypothesis</div><h2>A book for<br>the Bride</h2></div>
        <div><p class="lede">The proposal: the Voynich Manuscript is a Jewish mystical handbook. Its text is concealed Hebrew. Its plants, stars and bathers teach the purification and adornment of the Shekhinah, the divine presence that Kabbalah pictures as a bride.</p>
        <p class="hy-note">This chapter argues the case. Each page marks what is observed, what is only suggestive and what has not been found.</p></div>
      </div>''', 'dark landscape'))

    # One reading for the whole book ----------------------------------------
    reading = [('herbal', 'Plants and their powers. In rabbinic lore each herb answers to a star above it.'),
               ('astronomical', 'Sun, moon and stars: the powers that govern growth below.'),
               ('zodiac', 'The year. Twelve signs for the twelve Hebrew months and their festivals.'),
               ('biological', 'Purification. A bride and her maidens immerse at a spring.'),
               ('cosmological', 'A map of the divine powers, with a thirteen-rayed rose.'),
               ('pharmaceutical', 'Roots, leaves and fragrances, prepared and named.'),
               ('stars', 'Instructions, set out paragraph by paragraph.')]
    cards = ''
    for kind, text in reading:
        name, color = SECTIONS[kind]
        cards += f'''<div class="rd-card"><div class="rd-img" style="background-image:url('img/map-{kind}.jpg')"></div>
          <div class="sec-name"><i style="background:{color}"></i>{E(name)}</div><p>{E(text)}</p></div>'''
    out.append(g.add('reading', 'hypothesis', 'One reading for the whole book', f'''
      {head('The hypothesis', 'One reading for the whole book', 'Medieval Jewish sources describe a chain of influence: from the heavens, into plants and water, to the body. In Kabbalah the presence at the end of that chain is feminine. The proposal reads the manuscript’s sections as that chain.', HY)}
      <div class="rd-grid">{cards}</div>
      <div class="rd-foot">{chip('lead', 'A reading, not a translation')}<span>No word of the text has been read. The mapping rests on the pictures and on dated Jewish texts that join the same subjects.</span></div>
      {links(('The hypothesis and its four evidence reviews', REPO + 'research/hypothesis/README.md'), ('Plants, stars and women in the sources', REPO + 'interpretation/sukkot/README.md'))}'''))

    # Six lines of evidence -------------------------------------------------
    census = {(r['edition'], r['doubtful_spaces'], r['subset']): r for r in read_csv('text-analysis/corpus/label-census.csv')}
    al, lab, herb = (census['ZL', 'split', k] for k in ('all', 'labels', 'herbal_paragraphs'))
    once_all = int(al['singletons_in_subset']) / int(al['distinct_types'])
    once_lab = int(lab['singletons_in_subset']) / int(lab['distinct_types'])
    once_lab_any = int(lab['global_singletons_in_subset']) / int(lab['distinct_types'])
    five = [('1st of 380', 'Hebrew underneath', 'A language-identification measure ranked Hebrew first among 380 languages. A rerun on the whole book agrees.', 'lead', 'Word shapes, not proof', 'ev-hebrew'),
            ('1409–34', 'A reason to hide', 'Jewish books were examined, banned and seized while the parchment was being made. Kabbalah also guarded its own secrets.', 'ctx', 'Context, not proof', 'ev-hide'),
            (f'{once_all:.0%}', 'Words used once', f'Two-thirds of the distinct words occur exactly once. So do {once_lab:.0%} of label spellings.', 'seen', 'Measured', 'ev-labels'),
            ('10 of 12', 'A zodiac calendar', 'Ten signs survive and two fall on a lost leaf. Libra’s thirty figures match the thirty days of Tishri.', 'lead', 'Partly matches', 'ev-zodiac'),
            ('13', 'Mystical symbols', 'A roundel has thirteen blue rays, the number of petals on the rose that opens the Zohar.', 'lead', 'One number matches', 'ev-symbols'),
            ('2 pools', 'A ritual bath', 'Jewish law describes an upper and a lower pool joined by a pipe. Four bathing pages draw exactly that.', 'seen', 'Layout matches', 'ev-pools')]
    cards = ''.join(f'''<a class="five-card" href="#{key}"><div class="five-n">{i + 1}</div><div class="five-v">{E(v)}</div>
        <div class="five-t">{E(t)}</div><p>{E(d)}</p>{chip(kind, label)}</a>''' for i, (v, t, d, kind, label, key) in enumerate(five))
    out.append(g.add('five', 'hypothesis', 'Six lines of evidence', f'''
      {head('The hypothesis', 'Six lines of evidence', 'None settles the question alone. The case is that six independent observations point the same way.', HY)}
      <div class="five">{cards}</div>
      <a class="five-story" href="#story"><b>And one story that would tie them together</b><span>The Zohar’s bride and her attendants at a fragrant spring</span></a>'''))

    # 1 Hebrew --------------------------------------------------------------
    letters = ''.join(f'<span class="pt-l{" r" if c in "se" else ""}">{c}</span>' for c in 'seems')
    ordinal = lambda n: f'{n}{"st" if n == 1 else "nd" if n == 2 else "rd" if n == 3 else "th"}'  # noqa: E731
    units = ('EVA characters', 'benched groups joined', 'benches and i-strokes joined')
    rerun = {(r['edition'], r['glyph_units']): r for r in read_csv('interpretation/hebrew-ranking/ranking.csv')
             if r['text'] == 'whole text' and r['method'] == 'word patterns' and r['doubtful_spaces'] == 'split'}
    controls = read_csv('interpretation/hebrew-ranking/controls.csv')
    cipher = {r['glyph_units']: int(r['hebrew_rank']) for r in controls if r['text'].startswith('Naibbe')}
    generated = [int(r['hebrew_rank']) for r in controls if 'generator' in r['text']]

    def pills(ranks):
        return ''.join(f'<span class="rk{" top" if n == 1 else ""}">{ordinal(n)}</span>' for n in ranks)

    def rank_row(label, cells):
        return f'<div class="rr"><span>{E(label)}</span><div>{cells}</div></div>'
    zl = rerun['ZL', units[0]]
    rows_html = ''.join(rank_row(name, pills(int(rerun[ed, u]['hebrew_rank']) for u in units))
                        for ed, name in (('ZL', 'Voynich, Zandbergen–Landini text'), ('IT', 'Voynich, Takahashi text')))
    control_html = (rank_row('Latin put through a modern cipher', pills(cipher[u] for u in units))
                    + rank_row('Generated text with no message', f'<span class="rk-t">1st in {spell(sum(n == 1 for n in generated))} '
                               f'of {spell(len(generated))} rankings, never below {ordinal(max(generated))}</span>'))
    out.append(g.add('ev-hebrew', 'hypothesis', 'Hebrew underneath', f'''
      {ev(1, 'Hebrew underneath', 'In 2016 two computer scientists at the University of Alberta compared the Voynich text with samples of 380 languages. On their measure of how letters repeat inside words, Hebrew came first.')}
      <div class="two hy-two">
        <div>
          <div class="hy-big" style="color:{HY}">1st of 380</div>
          <div class="sub">Hauer and Kondrak, 2016: 43 pages and 17,597 words of the manuscript</div>
          <div class="pt"><div class="pt-word">{letters}</div><div class="pt-arrow">→</div><div class="pt-out">2 · 2 · 1</div></div>
          <p class="small pt-note">The measure counts how often each letter repeats inside a word. Hebrew is written largely without vowels, and Kabbalists had long permuted the letters of sacred words, so the authors proposed vowelless Hebrew with the letters of each word rearranged.</p>
        </div>
        <div>
          <h4 class="ch">Rerun on the whole manuscript</h4>
          <div class="sub">Hebrew’s rank among {zl['languages']} languages for all {int(zl['words']):,} words of running text, with the signs divided three ways.</div>
          {rows_html}
          <div class="rr-h">The same measure on texts that are not Hebrew</div>
          {control_html}
        </div>
      </div>
      {stands('The ranking holds across the whole book, and medieval Hebrew fits as well as modern. But the measure also puts Hebrew first for enciphered Latin and for text with no message: it describes the shape of the words, not their language. The 2016 authors found no coherent passage. Still needed: one continuous Hebrew passage from a leaf held back in advance.')}
      {links(('Hauer and Kondrak, 2016', 'https://aclanthology.org/Q16-1006/'), ('The rerun and its controls', REPO + 'interpretation/hebrew-ranking/README.md'), ('Critiques and reading tests', REPO + 'research/hypothesis/hebrew-and-labels.md'))}'''))

    # 2 Concealment ---------------------------------------------------------
    events = [('1409', 'A pope sends an inquisitor against “Christians and Jews who are sorcerers”, from Avignon to Savoy.'),
              ('1415', 'A papal bull bans owning or reading the Talmud.'),
              ('1416–29', 'Savoy: Hebrew books are seized, the Talmud is burned, houses are searched.'),
              ('1420–21', 'Vienna: executions and expulsion. Hebrew books are seized.'),
              ('1434', 'Castile: a “Book of Raziel”, owned by a Christian noble, is burned.')]
    cards = ''.join(f'<div class="pe"><div class="pe-d">{E(d)}</div><p>{E(t)}</p></div>' for d, t in events)
    out.append(g.add('ev-hide', 'hypothesis', 'A reason to hide', f'''
      {ev(2, 'A reason to hide', 'A Jewish mystical book of the early fifteenth century had two reasons to be unreadable: a tradition that guarded its teaching, and authorities that hunted Jewish books.')}
      <div class="pe-wrap"><div class="pe-band"><span>All within the years the parchment was made, 1404–1438</span></div><div class="pe-row">{cards}</div></div>
      <div class="cols3 hy-cols">
        <div><h4>Secrecy from within</h4><p>The Mishnah forbids expounding the work of creation before two students, or the divine chariot before one. Kabbalah kept the habit: teaching passed from master to pupil.</p></div>
        <div><h4>Hebrew was no hiding place</h4><p>In Savoy the examiners were converted Jewish physicians who could read every word. A chronicler describes a book kept “at the bottom of wells” until the danger passed.</p></div>
        <div><h4>The means existed</h4><p>Jewish scribes used letter ciphers and “angelic” alphabets. An eleventh-century petition from Cairo is written in a private alphabet that has been deciphered.</p></div>
      </div>
      {stands('This is motive and means, not a link. The bans named the Talmud, blasphemy and sorcery, never Kabbalah. Known Jewish ciphers cover a name or a page, not a whole book. And nothing ties the manuscript to a Jewish maker: its documented history begins two centuries later, in Prague.')}
      {links(('Dated records and cipher examples', REPO + 'research/hypothesis/concealment.md'), ('Research notes and sources', REPO + 'research/notes/jewish-mystical-handbook-evidence/concealment_and_persecution.md'))}'''))

    # 3 Labels --------------------------------------------------------------
    bars = [('Label spellings that never repeat as a label', once_lab, HY),
            ('All distinct words that occur exactly once', once_all, HY),
            ('Label spellings found nowhere else in the book', once_lab_any, '#8e8e93'),
            ('Words on a plant page found on no other page', int(herb['tokens_on_one_panel_globally']) / int(herb['clean_tokens']), '#8e8e93')]
    chart = ''
    for i, (label, v, color) in enumerate(bars):
        y = i * 62
        chart += (f'<text x="0" y="{y + 14}" class="lab">{E(label)}</text>'
                  f'<rect x="0" y="{y + 24}" width="420" height="16" rx="8" fill="#f5f5f7"/>'
                  f'<rect x="0" y="{y + 24}" width="{420 * v:.0f}" height="16" rx="8" fill="{color}"/>'
                  f'<text x="436" y="{y + 38}" class="lab">{v:.0%}</text>')
    out.append(g.add('ev-labels', 'hypothesis', 'Words used once', f'''
      {ev(3, 'Words used once', 'Codebreakers need repetition. Much of the Voynich vocabulary appears a single time, and the labels beside plants, stars and figures are the rarest words of all.')}
      <div class="two hy-two">
        {figure(pics.scan(176, (.38, .0, .98, .3), 'hy-labels', 1000), 'Folio 99v. Each root carries a short label. Most such labels are never written again.', 'hy-fig')}
        <div>
          {svg(500, 248, chart)}
          <p class="small">Zandbergen–Landini transcription: {int(al['distinct_types']):,} distinct words, {int(lab['distinct_types'])} distinct label spellings.</p>
        </div>
      </div>
      {stands(f'The rarity is measured, and it is what a book of names would produce. But labels hold only {int(lab["clean_tokens"]) / int(al["clean_tokens"]):.0%} of the words, so they cannot explain the unread paragraphs. And a word written once cannot confirm any proposed plant name.')}
      {links(('The label census, both transcriptions', REPO + 'research/hypothesis/hebrew-and-labels.md'), ('Counts', REPO + 'text-analysis/corpus/label-census.csv'))}'''))

    # 4 Zodiac --------------------------------------------------------------
    tiles = ''
    for sign, month, figs, days, img, fest in ZODIAC:
        if img:
            pic = f'<div class="zo-img" style="background-image:url(\'{im(img, None, 360)}\')"></div>'
            cls = 'match' if figs == days else 'vary' if '–' in days else 'miss'
            nums = f'<div class="zo-n {cls}">{figs} · {days}</div>'
        else:
            pic = '<div class="zo-img lost"><span>lost</span></div>'
            nums = '<div class="zo-n vary">leaf 74</div>'
        tag = f'<div class="zo-f">{E(fest)}</div>' if fest else '<div class="zo-f"></div>'
        tiles += f'<div class="zo">{pic}<b>{E(sign)}</b><span>{E(month)}</span>{nums}{tag}</div>'
    out.append(g.add('ev-zodiac', 'hypothesis', 'A zodiac calendar', f'''
      {ev(4, 'A zodiac calendar', 'Jewish tradition pairs each sign with a Hebrew month. Read that way, the wheels become a ritual year, with a figure for each day.')}
      <div class="zo-row">{tiles}</div>
      <div class="zo-key"><span class="key"><i style="background:#1E8E3E"></i>figures on the wheel · days in the month: equal</span><span class="key"><i style="background:#C26A00"></i>one apart</span><span class="key"><i style="background:#8e8e93"></i>month length varies</span></div>
      <div class="cols3 hy-cols zo-notes">
        <div><h4>Twelve signs, ten surviving</h4><p>The series runs in order from Pisces to Sagittarius. Capricorn and Aquarius would complete it, on the missing leaf 74.</p></div>
        <div><h4>Days, not only degrees</h4><p>Pisces has 29 figures, not 30: the length of Adar. Libra’s 30 match Tishri, the month of Sukkot. Five of eight fixed months agree.</p></div>
        <div><h4>Stars and the body</h4><p>Hebrew regimen calendars of the 1200s and 1300s head each month with its sign and give rules for bathing, bloodletting and herbs. A Hebrew medical codex joins a zodiac to drawings of the child in the womb.</p></div>
      </div>
      {stands('The order of the signs is secure. But the emblems follow a Christian calendar model from the German-speaking lands, and none of the marks of Jewish zodiac art appears. A Jewish maker could have borrowed that model, as Ashkenazi prayer-book painters did. Three months miss by a day; thirty degrees per sign is the rival reading.')}
      {links(('Zodiac order, counts and the Hebrew calendar test', REPO + 'research/hypothesis/stars-and-symbols.md'))}'''))

    # 5 Symbols -------------------------------------------------------------
    rays = {r['roundel']: r['blue_sectors'] for r in read_csv('interpretation/jewish-mysticism/rose/rays.csv')}
    nodes = {r['zone']: r for r in read_csv('interpretation/jewish-mysticism/diagrams/medallions.csv')}
    tree = ''
    def nx(v): return 10 + (int(v) - 2400) / 8900 * 120  # noqa: E704
    def ny(v): return 8 + (int(v) - 2800) / 12900 * 150  # noqa: E704
    for r in read_csv('interpretation/jewish-mysticism/diagrams/channels.csv'):
        a, b = nodes[r['node_a']], nodes[r['node_b']]
        tree += (f'<line x1="{nx(a["image_x"]):.0f}" y1="{ny(a["image_y"]):.0f}" x2="{nx(b["image_x"]):.0f}" '
                 f'y2="{ny(b["image_y"]):.0f}" stroke="#c7c7cc" stroke-width="1.5"/>')
    for zone, n in nodes.items():
        centre = n['name'] == 'Tiferet'
        tree += (f'<circle cx="{nx(n["image_x"]):.0f}" cy="{ny(n["image_y"]):.0f}" r="{9 if centre else 7}" '
                 f'fill="{HY if centre else "#fff"}" stroke="{HY}" stroke-width="2"/>')
    out.append(g.add('ev-symbols', 'hypothesis', 'Mystical symbols', f'''
      {ev(5, 'Mystical symbols', 'The Zohar opens with a rose. Its thirteen petals stand for the thirteen qualities of compassion that surround the Assembly of Israel, a name for the Shekhinah.')}
      <div class="sy">
        <div class="sy-rose"><img src="{im('rose-13')}" alt=""><div class="sy-n">{rays['R4']}</div><div class="sy-cap">Thirteen blue rays. Rosettes foldout, upper middle</div></div>
        <div class="sy-side">
          <blockquote>“Just as a rose has thirteen petals, so Assembly of Israel has thirteen qualities of compassion surrounding Her on every side.”<cite>Zohar 1:1a, translated by Daniel Matt</cite></blockquote>
          <div class="sy-three">
            <div><div class="sy-mini" style="background-image:url('{im('sun', None, 500)}')"></div><b>Sun and moon</b><span>Both have faces. In the Zohar the moon is the Shekhinah, lit by the sun.</span></div>
            <div><div class="sy-mini tree">{svg(140, 166, tree)}</div><b>A centre and eight</b><span>Like the Rosettes, a Kabbalistic tree dated by its script to the late 1300s sets eight powers round one.</span></div>
            <div><div class="sy-mini" style="background-image:url('{im('hub', (.38, .5, 1, 1), 600)}')"></div><b>Six into one</b><span>On f83r six streams join a single vessel, as in the Bahir.</span></div>
          </div>
        </div>
      </div>
      {stands(f'Only the number matches the rose: the Zohar’s red and white and its five leaves are absent, and a nearby roundel has {spell(rays["R6"])} rays. The rose passage opens the printed Zohar of 1558; its place in earlier copies is not known. Tests of the 72 divine names and of ordered Jewish name lists against the wheel labels did no better than chance.')}
      {links(('The rose and the thirteen rays', REPO + 'interpretation/jewish-mysticism/rose/README.md'), ('Name lists tested on the wheels', REPO + 'interpretation/celestial-lists/README.md'), ('Symbols, sources and tests', REPO + 'research/hypothesis/stars-and-symbols.md'))}'''))

    # 6 Two pools and a pipe ------------------------------------------------
    two = read_csv('research/visual-sources/hypothesis/two-pools.csv')
    with_channel = sum(r['channel_between_pools'] == 'one' for r in two)
    law = svg(190, 496, ''.join([
        '<rect x="14" y="54" width="162" height="92" rx="20" fill="#DCEEF9" stroke="#4F9BD0" stroke-width="2"/>',
        '<path d="M30 84 q10 -7 20 0 t20 0 t20 0 t20 0 t20 0 t20 0" fill="none" stroke="#4F9BD0" stroke-width="1.5"/>',
        '<text x="95" y="116" text-anchor="middle" class="tick" fill="#2F6F9F">rain or spring water</text>',
        '<path d="M134 146 C134 200 150 220 150 262 C150 300 134 316 134 340" fill="none" stroke="#4F9BD0" stroke-width="9" stroke-linecap="round"/>',
        '<path d="M134 146 C134 200 150 220 150 262 C150 300 134 316 134 340" fill="none" stroke="#DCEEF9" stroke-width="5" stroke-linecap="round"/>',
        '<rect x="14" y="340" width="162" height="92" rx="20" fill="#DCEEF9" stroke="#4F9BD0" stroke-width="2"/>',
        '<path d="M30 370 q10 -7 20 0 t20 0 t20 0 t20 0 t20 0 t20 0" fill="none" stroke="#4F9BD0" stroke-width="1.5"/>',
        '<text x="95" y="398" text-anchor="middle" class="tick" fill="#2F6F9F">valid once the</text>',
        '<text x="95" y="413" text-anchor="middle" class="tick" fill="#2F6F9F">waters touch</text>']))
    labels = ''.join(f'<div class="tp-l" style="top:{t}%"><b>{E(a)}</b><span>{E(b)}</span></div>'
                     for t, a, b in ((20, 'Upper pool', 'seven bathers'), (50, 'One pipe', 'a single channel'), (78, 'Lower pool', 'eight bathers')))
    thumbs = ''.join(
        f'<div class="tp-t"><div style="background-image:url(\'{im("tp-" + r["folio"], None, 420)}\')"></div><b>{E(r["folio"])}</b>'
        f'<span class="{"ok" if r["channel_between_pools"] == "one" else "no"}">{"one channel" if r["channel_between_pools"] == "one" else "unclear"}</span></div>'
        for r in two)
    out.append(g.add('ev-pools', 'hypothesis', 'Two pools and a pipe', f'''
      <div class="tp-wrap">
        <div class="tp" id="tp-plate">
          <div class="tp-col"><div class="tp-h">What the page shows</div><div class="tp-photo"><img src="{im('two-pools')}" alt=""><div class="main-cap">Folio 78r</div></div></div>
          <div class="tp-mid">{labels}</div>
          <div class="tp-col"><div class="tp-h">What the law describes</div>{law}</div>
        </div>
        <div class="tp-text">
          {ev(6, 'Two pools and a pipe', 'A Jewish ritual bath must be filled by rain or a spring, never by water carried in vessels. The Mishnah lets a second pool be made valid by joining it to the first with “a pipe of earthenware or of lead”, so that the waters touch.')}
          <h4 class="ch tp-ch">Five pages, one layout</h4>
          <div class="tp-strip">{thumbs}</div>
          <p class="tp-q">A Kabbalistic text copied in 1437 says that after a woman’s immersion “the king bestows influence upon her, and all of this alludes to the female” above.</p>
        </div>
      </div>
      {stands(f'{spell(with_channel).capitalize()} of the five two-pool pages show the single channel. But the law concerns the water, with nobody in the pools. Ritual baths built at the time were single pools entered alone, and ordinary bathhouses had adjoining pools too.')}
      {links(('Mishnah Mikvaot 6:8', 'https://www.sefaria.org/Mishnah_Mikvaot.6.8'), ('The five pages, one by one', REPO + 'research/visual-sources/hypothesis/two-pools.csv'), ('Pools, immersion and the 1437 text', REPO + 'research/reports/jewish-handbook-new-evidence.md'))}'''))

    # The story, as the Zohar tells it --------------------------------------
    scenes = [('The vigil', 'On the night the Bride is joined to her Husband, Rabbi Shimon and his companions stay awake and study.', 'Zohar 1:8a'),
              ('The adornments', 'Their study is her dress: “these are her adornments and her finery.” She and her maidens stand over them.', 'Zohar 1:8a'),
              ('The spring', 'The groom’s mother prepares a house of immersion, a place of welling waters ringed with scents and spices. The Bride enters with her maidens.', 'Zohar 3:98b'),
              ('The canopy', 'She is dressed, adorned and crowned. Those who kept the vigil are called members of the canopy, and are crowned with her.', 'Zohar 3:98b · 1:8a')]
    sc = ''.join(f'<div class="scn"><div class="scn-n">{i + 1}</div><div><h4>{E(t)}</h4><p>{E(d)}</p><span>{E(r)}</span></div></div>'
                 for i, (t, d, r) in enumerate(scenes))
    out.append(g.add('story', 'hypothesis', 'The Bride and her attendants', f'''
      <div class="sec-layout"><div class="sec-main"><img src="{im('pools')}" alt=""><div class="main-cap">Folio 78r</div></div>
      <div class="sec-text">
        <div class="eyebrow" style="color:{HYD}">The hypothesis · The story</div>
        <h2>The Bride and her attendants</h2>
        <p class="lede">The Zohar tells of the Shekhinah made ready for her wedding at Shavuot. For seven weeks she is purified, as a bride counts seven clean days.</p>
        <div class="scns">{sc}</div>
        <div class="themes">
          <div><h4>People take part</h4><p>Study and good deeds adorn the divine presence and prepare her for union.</p></div>
          <div><h4>Renewal</h4><p>Living water and fragrance revive a dry land, as wisdom revives the soul.</p></div>
        </div>
        <div class="scn-foot">{chip('seen', 'Composed in Castile, c. 1280s')}{chip('seen', 'A copy of the spring passage, c. 1400')}{chip('lead', 'The vigil as custom: first recorded 1530s')}</div>
        {links(('The passages and their manuscripts', REPO + 'interpretation/feminine/transmission.md'), ('Texts and dates', REPO + 'interpretation/bridal-ornaments/zohar.md'))}
      </div></div>''', 'dark portrait narrow'))

    # The story on the page -------------------------------------------------
    shared = Counter(r['group_in_shared_water'] for r in read_csv('interpretation/feminine/pools/observations.csv'))
    beats = [(im('pools', (0, 0, 1, .36), 800), 'A place of welling waters', 'Pipes feed two linked pools.', 'seen', 'Folio 78r'),
             (im('pool-upper'), 'The bride and her maidens', 'Women share the water, page after page.', 'seen', f'{shared["yes"]} of {sum(shared.values())} bathing pages'),
             (im('crowned'), 'Crowned', 'One bather wears a crown, beside a pouring pipe.', 'lead', 'Folio 80r'),
             (im('reach'), 'An attendant’s hand', 'A figure reaches toward another’s head.', 'open', 'Folio 80r. No handover of a crown seen')]
    tiles = ''.join(f'''<div class="beat"><div class="beat-img" style="background-image:url('{src}')"></div>
        <h4>{E(t)}</h4><p>{E(d)}</p>{chip(kind, label)}</div>''' for src, t, d, kind, label in beats)
    out.append(g.add('story-page', 'hypothesis', 'The story on the page', f'''
      <div class="eyebrow" style="color:{HYD}">The hypothesis · The story</div>
      <h2>The story on the page</h2>
      <p class="lede">The bathing section shows what the passage describes: flowing water, a company of women, a crown. It does not yet show the sequence.</p>
      <div class="beats">{tiles}</div>
      <div class="story-foot">
        <div><b>Still missing</b><span>One woman who can be followed from the water to the crown.</span></div>
        <div><b>Keep in mind</b><span>In the Zohar the maidens stand for scholars, and the scene is one sentence of a parable about study.</span></div>
      </div>
      {links(('All nineteen bathing pages, gesture by gesture', REPO + 'interpretation/feminine/pools/README.md'), ('Bridal, ritual and medical readings compared', REPO + 'research/hypothesis/ritual-and-purpose.md'))}''', 'dark'))

    # The plants ------------------------------------------------------------
    herbal = {r['measure']: r['count'] for r in read_csv('interpretation/sukkot/herbal/summary.csv')}
    parts = ''.join(f'<div class="gd-l" style="top:{t}%"><b>{E(a)}</b><span>{b}</span></div>' for t, a, b in (
        (11, 'Fruit', '“each branch produces<br>fruit after its kind”'),
        (43, 'Branches and leaves', 'the other holy names,<br>“drawn from the trunk”'),
        (74, 'Trunk', 'God’s four-letter name'),
        (94, 'Root', 'the highest name,<br>the source')))
    ideas = ''.join(f'<div class="gd-i"><h4>{E(a)}</h4><p>{E(q)}</p><span>{E(src)}</span></div>' for a, q, src in (
        ('The divine powers are a tree', '“The powers of the Holy One … resemble a tree”, and it bears fruit “by means of the waters”.', 'Bahir §119 · Provence, late 1100s'),
        ('The Shekhinah is the garden', '“We establish greenery and put walls around it, drawing water into it … and bringing forth all kinds of plants.”', 'Ezra of Gerona on Song of Songs 4:12 · Catalonia, before 1245'),
        ('Every herb has a power above', '“Every kind of herb has its counterpart above.”', 'Zohar II 15b · Castile, 1280s'),
        ('And the knowledge is hidden', '“The Holy One has purposely hidden this wisdom from men.”', 'Zohar II 80b')))
    out.append(g.add('garden', 'hypothesis', 'A locked garden', f'''
      <div class="gd-wrap">
        <div class="gd" id="gd-plate">
          <div class="gd-h">Gikatilla’s tree of divine names, late 1200s, on a Voynich plant</div>
          <div class="gd-row">
            <div class="gd-photo"><img src="{im('garden-f2r')}" alt=""><div class="main-cap">Folio 2r</div></div>
            <div class="gd-mid">{parts}</div>
          </div>
        </div>
        <div class="gd-text">
          {head('The hypothesis · The plants', 'A locked garden', 'The Song of Songs calls the bride “a garden locked, a fountain sealed”. Kabbalists read that garden as the Shekhinah, and its plants as the powers that flow into her.', HY)}
          <div class="gd-ideas">{ideas}</div>
        </div>
      </div>
      {stands('This gives a mystical book a reason to hold a garden, and to keep it locked. It names no plant, and any plant can be read this way. Kabbalah’s own books carry diagrams, not plant portraits. Herbals with strange roots and invented plants were being made in northern Italy at this date, as books of remedies.')}
      {links(('Mayse, Gardens of the Spirit', 'https://shc.stanford.edu/arcade/publications/dibur/unusual-gardens-towards-poetics-cultivated-earth/gardens-spirit-land-text'), ('Sources on plants in Kabbalah', REPO + 'research/notes/plants-as-kabbalistic-garden/kabbalah_plants_and_sefirot.md'), ('What kind of plant the theology predicts', REPO + 'interpretation/sukkot/plant-growth.md'))}'''))

    # The ten powers drawn as the usual tree, coloured by the plant each group is given.
    node = {'Keter': (150, 34), 'Hokhmah': (240, 86), 'Binah': (60, 86), 'Hesed': (240, 186), 'Gevurah': (60, 186),
            'Tiferet': (150, 236), 'Netzah': (240, 326), 'Hod': (60, 326), 'Yesod': (150, 372), 'Malkhut': (150, 456)}
    tint = {'Keter': 'w', 'Hokhmah': 'w', 'Binah': 'w', 'Hesed': 'm', 'Gevurah': 'm', 'Tiferet': 'm',
            'Netzah': 'a', 'Hod': 'a', 'Yesod': 'p', 'Malkhut': 's'}
    paint = {'w': ('#E3F0FA', '#4F9BD0'), 'm': ('#DDF0E0', '#3E9B58'), 'a': ('#EEF3D6', '#9AAE3C'),
             'p': ('#F6EBCF', '#C59B2E'), 's': ('#ECEBFF', HY)}
    paths = ('Keter Hokhmah', 'Keter Binah', 'Hokhmah Binah', 'Hokhmah Hesed', 'Binah Gevurah', 'Hesed Gevurah',
             'Keter Tiferet', 'Hesed Tiferet', 'Gevurah Tiferet', 'Hesed Netzah', 'Gevurah Hod', 'Netzah Hod',
             'Tiferet Netzah', 'Tiferet Hod', 'Tiferet Yesod', 'Netzah Yesod', 'Hod Yesod', 'Yesod Malkhut')
    tree = ''.join(f'<line x1="{node[a][0]}" y1="{node[a][1]}" x2="{node[b][0]}" y2="{node[b][1]}" stroke="#d2d2d7" stroke-width="1.5"/>'
                   for a, b in (pair.split() for pair in paths))
    tree += ''.join(f'<circle cx="{x}" cy="{y}" r="27" fill="{paint[tint[name]][0]}" stroke="{paint[tint[name]][1]}" stroke-width="2"/>'
                    f'<text x="{x}" y="{y + 3.5}" text-anchor="middle" class="sf">{name}</text>' for name, (x, y) in node.items())
    groups = ''.join(f'<div class="sf-l" style="top:{t}%"><i style="background:{paint[k][1]}"></i><b>{E(a)}</b><span>{E(b)}</span></div>' for t, k, a, b in (
        (17, 'w', 'The spring', '“flowing forth from Eden”'),
        (42, 'm', 'Myrtle', 'three branches'),
        (65, 'a', 'Willow', 'two branches'),
        (75, 'p', 'Palm frond', 'one'),
        (92, 's', 'Citron, rose, orchard', 'the Shekhinah: the garden itself')))
    species = [('Myrtle', 'Three leaves from each node.', im('f30r', (.0, .1, 1, .82), 400), 'Blades in threes, f30r', 'lead'),
               ('Willow', 'A long, smooth-edged leaf on a red stem.', im('f17r', (.0, .2, 1, .92), 400), 'Narrow blades, f17r', 'lead'),
               ('Palm frond', 'A closed, upright shoot of the date palm.', None, f'None among {herbal["Herbal panels screened"]} plant pages', 'open'),
               ('Citron', 'A fruit held apart from the bundle.', None, 'No candidate', 'open'),
               ('Rose', 'Thirteen petals around the Assembly of Israel.', im('rose-13', None, 400), 'Thirteen rays on a roundel', 'lead'),
               ('Apple, nut, cedar, hyssop', 'Each given a meaning in the Zohar.', None, 'Not yet looked for', 'ctx')]
    sought = ''
    for name, rule, src, lead, kind in species:
        pic = f'<div class="sk-img" style="background-image:url(\'{src}\')"></div>' if src else '<div class="sk-img none"></div>'
        sought += f'<div class="sk">{pic}<div><b>{E(name)}</b><span>{E(rule)}</span></div>{chip(kind, lead)}</div>'
    out.append(g.add('species', 'hypothesis', 'Ten powers and their plants', f'''
      <div class="gd-wrap">
        <div class="gd">
          <div class="gd-h">The ten divine powers, and the plants Kabbalah gives them</div>
          <div class="gd-row">{svg(300, 496, tree, 'sf-tree')}<div class="gd-mid">{groups}</div></div>
        </div>
        <div class="gd-text">
          {head('The hypothesis · The plants', 'Ten powers and their plants', 'Kabbalah gives about sixteen plants a meaning of their own. Only the Four Species of Sukkot get a full scheme: together they take seven of the ten powers. The rose and the orchard stand for the last, the Shekhinah.', HY)}
          <h4 class="ch tp-ch">Looked for on the page</h4>
          <div class="sk-list">{sought}</div>
        </div>
      </div>
      {stands(f'Leads, not identifications. Most of the plants the texts name are trees. The manuscript draws {herbal["Herbal panels screened"]} plants, and they look like herbs. No botanist has proposed citron, palm or myrtle for any of them, and f30r has been read as bogbean. Jewish art shows the four species as a cut bundle with a fruit, and no page does.')}
      {links(('All 129 herbal pages screened', REPO + 'interpretation/sukkot/herbal/README.md'), ('The four names tested', REPO + 'interpretation/sukkot/names/README.md'), ('Every named plant, with its source', REPO + 'research/notes/plants-as-kabbalistic-garden/kabbalah_plants_and_sefirot.md'))}'''))

    # The tests -------------------------------------------------------------
    score = [('The zodiac is an ordered cycle of the signs', 'seen', None),
             ('Most labels are words used once', 'seen', 'Measured'),
             ('A roundel has thirteen rays', 'seen', None),
             ('Groups of women share water', 'seen', None),
             ('Two pools are joined by one channel', 'seen', None),
             ('Word shapes rank closest to Hebrew', 'seen', None),
             ('A continuous Hebrew passage', 'open', None),
             ('A bride is crowned after bathing', 'open', None),
             ('A plant is identified', 'open', None),
             ('Hebrew names appear in the labels', 'fail', None)]
    rows_html = ''.join(f'<div class="sc-row"><span>{E(t)}</span>{chip(kind, label)}</div>' for t, kind, label in score)
    tests = [('Read a leaf nobody trained on', 'Fix the key first. Then produce one continuous Hebrew passage from an unused page, and have Hebrew readers judge it.'),
             ('Follow one woman', 'Find the same bather washed, then dressed, then crowned. Two readers should mark her independently.'),
             ('Name a second plant', 'A key that names one plant must name another, on a page chosen in advance.')]
    tests_html = ''.join(f'<div class="ts"><div class="ts-n">{i + 1}</div><div><h4>{E(a)}</h4><p>{E(b)}</p></div></div>' for i, (a, b) in enumerate(tests))
    out.append(g.add('tests', 'hypothesis', 'What would settle it', f'''
      {head('The hypothesis', 'What would settle it', 'A good hypothesis says how it could fail. Here is the score so far, and the three results that would change it.', HY)}
      <div class="two hy-two">
        <div><h4 class="ch">The score so far</h4><div class="sc">{rows_html}</div></div>
        <div><h4 class="ch">Three tests</h4>{tests_html}
          <div class="rival"><b>The main rival</b><span>A practical handbook of plants, bathing and the stars explains the same pictures without a hidden language. A Jewish medical setting could be both at once.</span></div></div>
      </div>
      {links(('What would change each judgment', REPO + 'research/HANDOFF.md'), ('Competing explanations, ranked', REPO + 'interpretation/ranking/README.md'), ('The essay', 'https://farzamkarimi.com/projects/voynich/#essay'))}'''))
    return out


def build():
    pics = Pictures()
    rows = register()
    variables = scan_variables(rows)
    words, counts = word_counts()
    g = Guide()
    out = []
    S = lambda k: SECTIONS[k][1]  # noqa: E731

    # 1 Cover ---------------------------------------------------------------
    out.append(g.add('cover', '', 'The Voynich Manuscript', f'''
      <img class="cover-img" src="{pics.scan(66, (.19, 0, 1, 1), 'cover', 1800)}" alt="">
      <div class="cover-text">
        <div class="eyebrow" style="color:#a1a1a6">Yale University · Beinecke MS 408</div>
        <h1>The Voynich<br>Manuscript</h1>
        <p class="cover-sub">A visual guide to an illustrated book that no one has yet been able to read.</p>
        <a class="cover-cta more" href="#contents">Open the guide</a>
      </div>
      <div class="cover-foot">Research notebook edition · 1 December 2026<span class="dot">·</span>Cover: folio 33v</div>''', 'dark'))

    # 2 Contents (filled in once every page has its number) -----------------
    out.append(g.add('contents', '', 'Contents', f'''
      {head('Contents', 'Inside this guide', 'Five chapters move from the object itself to the questions still open. A sixth sets out the hypothesis this notebook is testing. Every picture is a page of the manuscript unless its caption says otherwise.')}
      <div class="toc">@@TOC@@</div>'''))

    # 3 At a glance ---------------------------------------------------------
    out.append(g.add('glance', 'book', 'At a glance', f'''
      <div class="split">
        {figure(pics.scan(48, (.03, .01, .97, .99), 'glance', 1500), 'Folio 24v. Most pages pair a painted drawing with blocks of writing.', 'tall-figure')}
        <div class="split-text">
          {head('The book', 'An illustrated book in an unknown script', 'A small volume of calfskin leaves, painted with plants, star diagrams and bathing figures, and written throughout in a script that no one has read.')}
          <div class="stats">
            {stat('1404–1438', 'Radiocarbon range for the calfskin, from four leaves (95.4%). It dates the parchment, not the writing.')}
            {stat('22.5 × 16 cm', 'Page size. The closed book is about 5 cm thick.')}
            {stat('102', 'Leaves survive of 116 numbered, in 18 gatherings. Ten fold out.')}
            {stat('≈ 38,000', 'Words: 36,278 to 39,026, depending on how doubtful spaces are counted.')}
            {stat('≈ 8,000', 'Distinct word forms.')}
            {stat('0', 'Words with a demonstrated translation.')}
          </div>
          <p class="note">Text and drawings share one iron-gall ink. The paints include azurite blue, a copper green, red ochre and probably a white of glair and chalk. Yale’s examination found no modern inks or pigments.</p>
          {links(('Yale catalogue record', YALE), ('Physical description and sources', REPO + 'research/knowledge-base/01-physical.md'))}
        </div>
      </div>'''))

    # 4 Map of the book -----------------------------------------------------
    strip, step, srows = book_strip(rows)
    ticks = folio_ticks(srows, step)
    counts_by = Counter(r['kind'] for r in rows)
    order = [('herbal', 'herbal', 'f1v–f66v, f87–f96'),
             ('astronomical', 'astro', 'f67–f69'),
             ('zodiac', 'zodiac', 'f70v2–f73v'),
             ('biological', 'baths', 'f75–f84'),
             ('cosmological', 'rosettes', 'f57v, f67–f70, f85–f86'),
             ('pharmaceutical', 'pharma', 'f88–f102'),
             ('stars', 'stars', 'f58, f103–f116')]
    thumb_scan = {'herbal': 28, 'astronomical': 121, 'zodiac': 128, 'biological': 141,
                  'cosmological': 158, 'pharmaceutical': 161, 'stars': 187}
    section_cards = ''
    for kind, target, folios in order:
        name, color = SECTIONS[kind]
        n = counts_by[kind]
        im = pics.scan(thumb_scan[kind], (.06, .04, .94, .96), f'map-{kind}', 520)
        section_cards += f'''
        <a class="sec-card" href="#{target}">
          <div class="sec-img" style="background-image:url('{im}')"></div>
          <div class="sec-name"><i style="background:{color}"></i>{E(name)}</div>
          <div class="sec-meta">{E(folios)}</div>
          <div class="sec-meta">{n} scans</div>
        </a>'''
    out.append(g.add('map', 'book', 'Seven kinds of page', f'''
      {head('The book', 'Seven kinds of page', 'Readers name the sections after their pictures. The names are modern conveniences: the manuscript gives no titles, and fourteen numbered leaves are missing.')}
      <div class="map-label">All 209 images of the facsimile, cover to cover, coloured by what they show</div>
      <div class="map-strip">{strip}{ticks}</div>
      <div class="sec-grid">{section_cards}</div>
      {links(('All 209 scans with folio names', REPO + 'inputs/facsimile/scan-register.csv'), ('Illustrated folio atlas', REPO + 'publications/pdf/folio-atlas.pdf'))}'''))

    # 5 History -------------------------------------------------------------
    events = [
        ('1404–1438', 'The calf skins', 'Radiocarbon range for the parchment of four leaves.'),
        ('1608–1622', 'A name on f1r', 'The ex libris of Jakub Horčický of Tepenec, on the first page.'),
        ('1639', 'A letter from Prague', 'Georg Baresch asks the scholar Athanasius Kircher in Rome for help.'),
        ('1665', 'Sent to Rome', 'Johannes Marci, who inherited the book, sends it to Kircher.'),
        ('1911–12', 'Voynich buys it', 'The dealer Wilfrid Voynich acquires it from the Jesuits.'),
        ('1961', 'Sold for $24,500', 'The dealer H. P. Kraus buys it.'),
        ('1969', 'To Yale', 'Unable to sell it, Kraus gives it to the Beinecke Library.'),
    ]
    gaps = {0: '170 years, no record', 3: 'about 250 years in Jesuit hands'}
    steps = ''
    for i, (date, head_, text) in enumerate(events):
        gap = f'<div class="gap">{E(gaps[i])}</div>' if i in gaps else ''
        steps += (f'<div class="ev"><div class="ev-rail"><i></i>{gap}</div><div class="ev-date">{E(date)}</div>'
                  f'<div class="ev-head">{E(head_)}</div><div class="ev-text">{E(text)}</div></div>')
    out.append(g.add('history', 'book', 'From Prague to New Haven', f'''
      {head('The book', 'From Prague to New Haven', 'The calfskin dates from the early fifteenth century. The documented trail begins about two centuries later, in Prague. Nothing records where the book was before.')}
      <div class="timeline">{steps}</div>
      <div class="cols3 hist-notes">
        <div><h4>A story about an emperor</h4><p>Marci’s letter repeats a second-hand report that Emperor Rudolf II paid 600 ducats for the book. No imperial inventory lists it.</p></div>
        <div><h4>A story about Roger Bacon</h4><p>The same informant guessed that the English friar Roger Bacon wrote it. Bacon died in the thirteenth century, long before the parchment was made.</p></div>
        <div><h4>The modern name</h4><p>The book is named after Wilfrid Voynich, the dealer who bought it from the Jesuits. Recent work places the sale at Castel Gandolfo, not at Frascati as long reported.</p></div>
      </div>
      {links(('Marci’s letter at Yale', 'https://collections.library.yale.edu/catalog/2041454'), ('Ownership chain, link by link', REPO + 'research/knowledge-base/02-provenance-claims.md'))}'''))

    # 6–12 Inside the book (dark) -------------------------------------------
    def section_page(key, kind, title, lede, body, main, details, facts, link_items, layout='portrait'):
        color = S(kind)
        dets = ''.join(f'<figure class="det"><img src="{src}" alt=""><figcaption>{cap}</figcaption></figure>'
                       for src, cap in details)
        fact_html = ''.join(f'<div class="fact"><div class="fv">{v}</div><div class="fl">{E(l)}</div></div>' for v, l in facts)
        text = f'''{head('Inside the book · ' + SECTIONS[kind][0], title, lede, color)}
              <p class="body">{body}</p>
              <div class="facts">{fact_html}</div>
              <div class="dets">{dets}</div>
              {links(*link_items)}'''
        if layout in ('portrait', 'square'):
            inner = f'''<div class="sec-layout"><div class="sec-main"><img src="{main[0]}" alt="">
                       <div class="main-cap">{main[1]}</div></div><div class="sec-text">{text}</div></div>'''
        else:
            inner = f'''<div class="wide-main"><img src="{main[0]}" alt=""><div class="main-cap">{main[1]}</div></div>
                       <div class="wide-text">{text}</div>'''
        return g.add(key, 'inside', title, inner, 'dark ' + layout)

    out.append(section_page(
        'herbal', 'herbal', 'The herbal',
        'The largest section. Most pages show a single plant, from root to flower, with the writing set around it.',
        'Yale’s catalogue counts 113 unidentified species. No drawing copies a known herbal picture cycle, and every identification is tentative: f9v is often compared with a violet, f6v with the castor-oil plant.',
        (pics.scan(28, (.13, 0, .99, 1), 'herbal-main', 1500), 'Folio 14v'),
        [(pics.scan(20, (.42, .17, .96, .52), 'herbal-d1', 700), 'Blue flowers, f9v'),
         (pics.scan(14, (.22, .32, .84, .78), 'herbal-d2', 700), 'Star-shaped leaves, f6v'),
         (pics.scan(36, (.28, .7, .99, .96), 'herbal-d3', 700), 'A bristled root, f18v')],
        [(str(counts_by['herbal']), 'scans'), ('113', 'species, per Yale'), ('f1–f66', 'and f87–f96')],
        [('Every herbal page in the atlas', REPO + 'publications/pdf/folio-atlas.pdf')]))

    out.append(section_page(
        'astro', 'astronomical', 'Suns, moons and stars',
        'Circular diagrams divide the page into rings and sectors, with faces of the sun and moon and scattered stars.',
        'Many diagrams are on folding sheets. One group of seven stars is often read as the Pleiades or the seven planets, and f69r resembles a medieval wind diagram, but no page shows a recognisable constellation.',
        (pics.scan(121, (.0, .0, 1, 1), 'astro-main', 1700), 'Folios 67r1 and 67r2, opened'),
        [(pics.scan(123, (.42, .1, .66, .52), 'astro-d1', 700), 'Moon and stars, f68r'),
         (pics.scan(123, (.66, .12, .99, .86), 'astro-d2', 700), 'A sun in a field of stars, f68r'),
         (pics.scan(125, (.15, .3, .9, .9), 'astro-d3', 700), 'A wheel of sectors, f69r')],
        [('f67–f69', 'folios'), ('0', 'recognisable constellations')],
        [('Astronomical pages in the atlas', REPO + 'publications/pdf/folio-atlas.pdf')], 'landscape'))

    out.append(section_page(
        'zodiac', 'zodiac', 'The zodiac wheels',
        'Ten signs, beginning with Pisces. Each sits in rings of about thirty small figures holding stars — perhaps one for each degree of the sign.',
        'Capricorn and Aquarius were probably lost with a missing leaf. A later hand wrote month names beside the centres — <i>mars, aberil, may</i> — in a dialect still disputed between northern French and Occitan.',
        (pics.file(ROOT / 'publications/source/art/unfolded.jpg', None, 'zodiac-main', 2300), 'The zodiac foldout opened out: Taurus twice, Gemini and Cancer, f71v–f72r3. Yale image'),
        [(pics.file(ROOT / 'publications/source/art/unfolded-detail.jpg', None, 'zodiac-d1', 700), 'Two crustaceans for Cancer, f72r3'),
         (pics.file(VS / 'zodiac/voynich-sagittarius.jpg', None, 'zodiac-d2', 700), 'A crossbowman for Sagittarius, f73v'),
         (pics.file(VS / 'zodiac/voynich-gemini.jpg', None, 'zodiac-d3', 700), 'A clothed couple for Gemini, f72r2')],
        [('10', 'signs'), ('299', 'labels'), ('f70v2–f73v', 'folios')],
        [('The zodiac foldout plate', REPO + 'publications/pdf/foldout-supplement.pdf')], 'landscape'))

    out.append(section_page(
        'baths', 'biological', 'Pools, pipes and figures',
        'Small nude figures sit in green and blue pools joined by tubes and channels. Almost every page is crowded with writing.',
        'A watercourse on f78v runs on to f81r: the two leaves are halves of one sheet, now separated by another — evidence that the present binding order is not the original. The usual comparison, an Italian poem on the baths of Pozzuoli, is a general likeness.',
        (pics.scan(141, (.06, 0, .99, 1), 'baths-main', 1500), 'Folio 78r'),
        [(pics.scan(147, (.24, .01, .82, .15), 'baths-d1', 800), 'Figures in a basin, f81r'),
         (pics.scan(141, (.02, .0, .76, .16), 'baths-d2', 800), 'Branching pipes, f78r'),
         (pics.scan(135, (.55, .6, .85, .84), 'baths-d3', 700), 'Figures in a pool, f75r')],
        [(str(counts_by['biological']), 'scans'), ('1', 'gathering, quire 13'), ('f75–f84', 'folios')],
        [('The joined watercourse', REPO + 'publications/pdf/paired-readings.pdf')]))

    out.append(section_page(
        'rosettes', 'cosmological', 'The Rosettes foldout',
        'The largest sheet in the book, about 45 cm square when opened: nine linked circles in a three-by-three grid.',
        'Suns fill two corners and a T-O world diagram sits at top right. One rosette carries a castle with swallowtail battlements, sometimes taken as a northern Italian clue. Readers have seen a map, a world diagram, a vision of Revelation and an image of conception. None is established.',
        (pics.scan(158, (.02, .02, .99, .99), 'rosettes-main', 1700), 'Folios 85v and 86r, the Rosettes sheet'),
        [(pics.scan(158, (.41, .06, .67, .31), 'rosettes-d1', 700), 'Blue petals, top centre'),
         (pics.scan(158, (.39, .32, .71, .66), 'rosettes-d2', 800), 'The central rosette'),
         (pics.scan(158, (.43, .68, .69, .92), 'rosettes-d3', 700), 'Bottom centre')],
        [('9', 'rosettes'), ('≈ 45 cm', 'square'), ('f85–f86', 'folios')],
        [('Rosettes in the atlas', REPO + 'publications/pdf/folio-atlas.pdf')], 'square'))

    out.append(section_page(
        'pharma', 'pharmaceutical', 'Jars and plant parts',
        'Rows of roots and leaves stand beside tall jars painted in two or three sections. No known herbal is laid out this way.',
        'Most small drawings carry a short label: 234 in all, almost nine in ten of them found only once. Some fragments repeat plants from the herbal; the firmest pair joins f37v to a fragment on f102r.',
        (pics.scan(161, (.07, 0, .99, 1), 'pharma-main', 1500), 'Folio 88r'),
        [(pics.scan(176, (.23, .04, .39, .2), 'pharma-d1', 700), 'A painted jar, f99v'),
         (pics.scan(176, (.38, .0, .98, .3), 'pharma-d2', 800), 'Labelled roots, f99v'),
         (pics.scan(182, (.18, .05, .44, .3), 'pharma-d3', 700), 'A banded jar, f102v')],
        [(str(counts_by['pharmaceutical']), 'scans'), ('234', 'labels'), ('f88–f102', 'folios')],
        [('Paired captions and fragments', REPO + 'publications/pdf/paired-readings.pdf')]))

    out.append(section_page(
        'stars', 'stars', 'Starred paragraphs',
        'The last gathering is almost all writing: short paragraphs, each beside a small star in the margin.',
        'It is often called the recipes section, by analogy with medical collections; the name is only a convention. On f116r the stars stop while the writing continues. The final page carries four lines mixing pseudo-Latin, German and Voynich words.',
        (pics.scan(187, (.0, 0, .97, 1), 'stars-main', 1500), 'Folio 105r'),
        [(pics.scan(187, (.0, .17, .3, .33), 'stars-d1', 800), 'A red star, f105r'),
         (pics.scan(115, (.05, .27, .37, .52), 'stars-d2', 800), 'Stars on f58r, amid the herbal'),
         (pics.scan(203, (.04, .04, .5, .16), 'stars-d3', 800), 'Dark initials, f115r')],
        [(str(counts_by['stars']), 'scans'), ('1', 'gathering, quire 20'), ('f103–f116', 'and f58')],
        [('The starred pages in the atlas', REPO + 'publications/pdf/folio-atlas.pdf')]))

    # 13 A line of writing --------------------------------------------------
    box = (70, 72, 960, 262)  # native pixels on scan 65, f33r
    para = pics.save(pics.page(65).crop(box), 'line', 2000)
    bw, bh = box[2] - box[0], box[3] - box[1]
    ends = [115, 214.157, 292.791, 362.868, 451]
    wds = ['ytchedy', 'qokar', 'cheky', 'okaldy']
    marks, tags = '', ''
    for i, w in enumerate(wds):
        a = (ends[i] + 2 - box[0]) / bw * 100
        b = (ends[i + 1] - 2 - box[0]) / bw * 100
        top, bottom = (156 - box[1]) / bh * 100, (199 - box[1]) / bh * 100
        marks += f'<div class="wbox" style="left:{a:.2f}%;width:{b - a:.2f}%;top:{top:.2f}%;height:{bottom - top:.2f}%"></div>'
        tags += f'<div class="wtag" style="left:{(a + b) / 2:.2f}%"><span>{E(w)}</span></div>'
    out.append(g.add('line', 'writing', 'A script with no known key', f'''
      {head('The writing', 'A script with no known key', 'The opening lines of folio 33r. Under four of its words are their EVA names: a modern labelling of the pen strokes, not a reading.')}
      <div class="line-wrap"><img src="{para}" alt="">{marks}</div>
      <div class="wtags">{tags}</div>
      <div class="cols3 line-notes">
        <div><h4>Names for shapes</h4><p>Researchers transcribe the script with EVA, an alphabet of Latin letters chosen to resemble the strokes. It assigns no sounds: {eva('qokar')} is a label for a shape, not a pronunciation.</p></div>
        <div><h4>How many letters?</h4><p>There is no agreed count. One standard estimate gives 21 or 22 common signs and about as many rare ones. Tall looped signs, called gallows, open most paragraphs.</p></div>
        <div><h4>Two transcriptions</h4><p>This guide uses Takahashi’s transcription and that of Zandbergen and Landini. They agree on most strokes but often disagree about where one word ends and the next begins.</p></div>
      </div>
      {links(('Open f33r at Yale', rows[64]['yale_image_record']), ('Text statistics and sources', REPO + 'research/knowledge-base/04-text-statistics.md'))}'''))

    # 14 Words built to a pattern -------------------------------------------
    top = counts.most_common(10)
    total = len(words)
    q_share = sum(w.startswith('q') for w in words) / total
    qo_share = sum(w.startswith('qo') for w in words) / sum(w.startswith('q') for w in words)
    y_share = sum(w.endswith('y') for w in words) / total
    ent = svg(520, 120, ''.join([
        '<rect x="0" y="34" width="520" height="14" rx="7" fill="#f5f5f7"/>',
        f'<rect x="{(2.77 - 1.5) / 5 * 520:.1f}" y="34" width="{(6.14 - 2.77) / 5 * 520:.1f}" height="14" rx="7" fill="#c7c7cc"/>',
        f'<rect x="{(1.91 - 1.5) / 5 * 520:.1f}" y="34" width="{(2.56 - 1.91) / 5 * 520:.1f}" height="14" rx="7" fill="#0071e3"/>',
        f'<text x="{(1.91 - 1.5) / 5 * 520:.1f}" y="22" class="lab" fill="#0071e3">Voynich, 1.91–2.56</text>',
        f'<text x="{(4.4 - 1.5) / 5 * 520:.1f}" y="22" class="lab" text-anchor="middle">311 language samples, 2.77–6.14</text>',
        ''.join(f'<text x="{(v - 1.5) / 5 * 520:.1f}" y="74" class="tick" text-anchor="middle">{v}</text>' for v in (2, 3, 4, 5, 6)),
        '<text x="0" y="104" class="tick">Bits of uncertainty about the next character (lower is more predictable)</text>']))
    anatomy = ''.join(f'<div class="seg"><div class="seg-g">{E(s)}</div><div class="seg-l">{l}</div></div>' for s, l in
                      [('q', f'opens {q_share:.0%} of words'), ('o', f'follows q {qo_share:.0%} of the time'),
                       ('k', 'a gallows sign'), ('ee', 'a run of e'), ('dy', 'a common ending')])
    out.append(g.add('words', 'writing', 'Words built to a pattern', f'''
      {head('The writing', 'Words built to a pattern', 'Voynich words are short and strikingly regular. The same few beginnings, middles and endings recur in fixed order.')}
      <div class="two">
        <div>
          <h4 class="ch">The ten commonest words</h4>
          <div class="sub">Occurrences in the Zandbergen–Landini transcription, of {total:,} words</div>
          {hbar(top, 520, 33)}
        </div>
        <div>
          <h4 class="ch">Anatomy of a word</h4>
          <div class="sub">{eva('qokeedy')} occurs {counts['qokeedy']} times. Its parts recur across the text.</div>
          <div class="anatomy">{anatomy}</div>
          <p class="small">A word grammar published by Jorge Stolfi parses 96.5% of all words. {y_share:.0%} of words end in {eva('y')}.</p>
          <h4 class="ch" style="margin-top:30px">More predictable than any language sampled</h4>
          {ent}
        </div>
      </div>
      {links(('Word structure and entropy sources', REPO + 'research/knowledge-base/04-text-statistics.md'))}'''))

    # 15 Dialects and hands -------------------------------------------------
    lang_colors = {'A': '#0071e3', 'B': '#E09A2E'}
    hand_colors = {'1': '#1d1d1f', '2': '#5E5CE6', '3': '#30B0C7', '4': '#FF6482', '5': '#A2845E'}
    codex = [r for r in rows if 3 <= r['n'] <= 206]
    sec_strip, cstep, _ = book_strip(rows, 1136, 34, codex_only=True)
    lang_strip, _, _ = book_strip(rows, 1136, 34, value=lambda r: variables.get(r['n'], ('', ''))[0],
                                  colors=lang_colors, codex_only=True)
    hand_strip, _, _ = book_strip(rows, 1136, 34, value=lambda r: variables.get(r['n'], ('', ''))[1],
                                  colors=hand_colors, codex_only=True)
    cticks = folio_ticks(codex, cstep)
    hand_key = ''.join(f'<span class="key"><i style="background:{c}"></i>{h}</span>' for h, c in hand_colors.items())
    out.append(g.add('hands', 'writing', 'Two dialects, several hands', f'''
      {head('The writing', 'Two dialects, several hands', 'The text changes character through the book. Statisticians see two varieties; palaeographers see up to five scribes.')}
      <div class="strips">
        <div class="strip-row"><div class="strip-l">Section</div>{sec_strip}</div>
        <div class="strip-row"><div class="strip-l">Language <span class="key"><i style="background:#0071e3"></i>A</span><span class="key"><i style="background:#E09A2E"></i>B</span></div>{lang_strip}</div>
        <div class="strip-row"><div class="strip-l">Hand {hand_key}</div>{hand_strip}</div>
        <div class="strip-row"><div class="strip-l"></div>{cticks}</div>
      </div>
      <div class="cols3 hand-notes">
        <div><h4>Currier’s two “languages”</h4><p>In 1976 Prescott Currier divided the text into varieties A and B. The ending {eva('-edy')} is 86 times commoner in B. A folded sheet is always in a single variety, and the two grade into each other through the book.</p></div>
        <div><h4>Five scribes?</h4><p>Lisa Fagin Davis distinguished five hands in 2020 from the forms of three signs. In her analysis scribe 1 writes A, and scribes 2 to 5 write B. Hands change only between folded sheets.</p></div>
        <div><h4>Or one hand, changing</h4><p>A 2026 preprint by Torsten Timm argues instead for a single writer whose habits evolved. Neither side has yet answered the other in print. Gaps in the bars are unlabelled pages.</p></div>
      </div>
      {links(('Hands and languages in the knowledge base', REPO + 'research/knowledge-base/01-physical.md'))}'''))

    # 16 Claimed decipherments ----------------------------------------------
    claims = [('1921', 'William Newbold', 'Microscopic shorthand hiding Roger Bacon’s Latin', 'The “strokes” are cracks in the ink, and the method has no unique output.'),
              ('1943', 'Joseph Feely', 'Abbreviated Latin by letter substitution', 'The Latin produced is not acceptable medieval Latin.'),
              ('1945', 'Leonell Strong', 'An English cipher by Anthony Askham', 'The method makes no sense to cryptologists.'),
              ('1978', 'Robert Brumbaugh', 'A numerical cipher; a forgery for Rudolf II', 'Any text can be “deciphered” by the same rules.'),
              ('1987', 'Leo Levitov', 'A Flemish ritual language of the Cathars', 'No language lacks both b and p, as his reading requires.'),
              ('2014', 'Stephen Bax', 'Ten words read as proper names', 'Does not explain the text’s low entropy.'),
              ('2017', 'Nicholas Gibbs', 'Abbreviated Latin', 'The Latin is not grammatically correct.'),
              ('2019', 'Gerard Cheshire', 'A “proto-Romance” language', 'His university withdrew its press release.'),
              ('2026', 'Maranda', 'Latin pharmaceutical words', 'Withdrawn: no better than a random key.')]
    claim_rows = ''.join(f'<tr><td class="yr">{y}</td><td class="who">{E(w)}</td><td>{E(c)}</td><td class="obj">{E(o)}</td></tr>'
                         for y, w, c, o in claims)
    out.append(g.add('claims', 'reading', 'A century of solutions', f'''
      {head('Attempts at reading', 'A century of solutions', 'Dozens of decipherments have been announced. Each has a specific published objection, and none has predicted the text of an unseen page.')}
      <div class="claims-wrap">
        <table class="claims"><thead><tr><th>Year</th><th>Claimant</th><th>Claim</th><th>Published objection</th></tr></thead><tbody>{claim_rows}</tbody></table>
        <div class="families">
          <h4>Four kinds of explanation</h4>
          <div class="fam"><b>A natural language</b><span>in an unfamiliar script. Bowern and Lindemann find the words and lines language-like.</span></div>
          <div class="fam"><b>A cipher</b><span>Modern verbose ciphers can match some statistics. None is claimed as the method used.</span></div>
          <div class="fam"><b>An invented language</b><span>William Friedman’s conjecture. The nearest period example, Hildegard of Bingen’s Lingua Ignota, is a word list, not running text.</span></div>
          <div class="fam"><b>Meaningless text</b><span>made by a procedure such as copying and varying earlier words. Invented gibberish matches 41 of 42 measures in one study.</span></div>
          <p class="small">No model yet reproduces the whole statistical profile.</p>
        </div>
      </div>
      {links(('Every claim and its objection', REPO + 'research/knowledge-base/02-provenance-claims.md'), ('Decipherment study', REPO + 'publications/pdf/decipherment-study.pdf'))}'''))

    # 17 Readings put to the test -------------------------------------------
    tests = [
        (pics.file(VS / 'zodiac/voynich-sagittarius.jpg', None, 'test-zodiac', 600), '2 of 10',
         'Zodiac names', 'One letter-for-letter substitution fits at most two of ten Latin sign names on their own pages. 496 of 499 shuffled assignments fit at least as many.'),
        (pics.scan(176, (.38, .0, .98, .3), 'test-labels', 700), '13 vs 12',
         'Plant labels', 'Looking up 164 plant labels in the nearby writing finds 13, against 12 expected by chance. Labels are not simply repeated in the text.'),
        (pics.scan(114, (.1, .12, .9, .78), 'test-ring', 700), '4 of 34',
         'A copied ring?', 'The column on f66r matches the ring of text on f57v at no more than four of 34 entries, across all 136 ways of aligning them.'),
        (pics.scan(141, (.3, .17, .62, .32), 'test-q', 700), '24.5%',
         'Q as Latin “qua”', 'Words in the bathing section begin with qo a quarter of the time. In two period Latin texts, qua- begins 1–3% of words.'),
    ]
    test_cards = ''.join(f'''<div class="test"><div class="test-img" style="background-image:url('{src}')"></div>
        <div class="test-v">{E(v)}</div><div class="test-t">{E(t)}</div><p>{E(d)}</p></div>''' for src, v, t, d in tests)
    out.append(g.add('tested', 'reading', 'Readings put to the test', f'''
      {head('Attempts at reading', 'Readings put to the test', 'This project turned four tempting ideas into predictions that could fail, then checked them against the page and against chance. All four failed.')}
      <div class="tests">{test_cards}</div>
      {links(('Decipherment study', REPO + 'publications/pdf/decipherment-study.pdf'), ('Paired readings', REPO + 'publications/pdf/paired-readings.pdf'), ('Checks to run before proposing a reading', REPO + 'research/HANDOFF.md'))}'''))

    # 18 Dated parallels: plants and baths ----------------------------------
    def pair(a, b, a_cap, b_cap, title, text):
        return f'''<div class="pair"><div class="pair-imgs">
            {figure(a, a_cap)}{figure(b, b_cap)}</div>
            <h4>{title}</h4><p>{text}</p></div>'''
    out.append(g.add('parallels', 'reading', 'Plants and baths in dated books', f'''
      {head('Attempts at reading', 'Plants and baths in dated books', 'Books with dates, places and readable captions show which pictures have period parallels. A likeness is a lead, not a translation.')}
      <div class="pairs">
        {pair(pics.file(VS / 'herbal/voynich-ms408-f9v.jpg', None, 'par-f9v', 900), pics.file(VS / 'herbal/carrara-egerton-2020-f94r.jpg', None, 'par-carrara', 900),
              'Voynich f9v', 'Carrara Herbal, Padua, c. 1390–1404. British Library, CC0',
              'A violet, and a violet-like plant', 'Both lift blue-violet flowers on slender stalks above exposed roots. The Paduan entry is headed <i>De la viola</i>; the Voynich plant branches and its leaves differ.')}
        {pair(pics.scan(141, (.415, .325, .827, .535), 'par-f78r', 900), pics.file(VS / 'baths/angelica-1474-f4r.jpg', None, 'par-angelica', 900),
              'Voynich f78r', '<i>De balneis Puteolanis</i>, southern Italy, 13th century. Biblioteca Angelica',
              'Bathers, different waterworks', 'In both, water hides the bathers’ lower bodies. Rome shows a brick-walled pool and a bellows; the Voynich has rounded basins joined by a winding channel.')}
      </div>
      {links(('Image sources and credits', REPO + 'research/visual-sources/README.md'))}'''))

    # 19 Dated parallels: signs ---------------------------------------------
    glyphs = ''
    for key, head_, where in [('penn-1r', 'A numeral', 'Spain, early 1300s'), ('mantua-key', 'A cipher sign', 'Mantua, 1401'),
                              ('voynich-75r', 'Voynich “d”', 'MS 408, f75r')]:
        src_rows = {r['id']: r for r in read_csv('research/visual-sources/script/sources.csv')}
        r = src_rows[key]
        ctx = list(map(int, r['context_ltrb'].split()))
        gl = list(map(int, r['glyph_ltrb'].split()))
        with Image.open(VS / 'script' / f'{key}.png') as im:
            crop = im.convert('RGB').crop(tuple(v - ctx[j % 2] for j, v in enumerate(gl)))
        src = pics.save(crop, f'glyph-{key}', 400)
        glyphs += f'<div class="glyph"><div class="glyph-img"><img src="{src}" alt=""></div><b>{E(head_)}</b><span>{E(where)}</span></div>'
    out.append(g.add('signs', 'reading', 'Signs with known names', f'''
      {head('Attempts at reading', 'Signs with known names', 'A Bologna calendar names Gemini in Latin; the Voynich wheel shows a similar couple. The picture can be identified, but its labels are still unread.')}
      <div class="signs">
        <div class="pair"><div class="pair-imgs">
          {figure(pics.file(VS / 'zodiac/voynich-gemini.jpg', None, 'par-gemini', 900), 'Voynich f72r2')}
          {figure(pics.file(VS / 'zodiac/bologna-gemini.jpg', None, 'par-bologna', 900), '<i>Sol in geminis</i>. Getty Ms. 34, Bologna, c. 1389–1400, CC0')}</div>
          <h4>A clothed Gemini</h4><p>Green on the left, blue on the right in both. The Bologna pair embrace; the Voynich pair stand apart. A crossbowman Sagittarius on f73v has a labelled parallel from Lake Constance, 1425–1428.</p>
        </div>
        <div class="glyph-panel">
          <h4>One double loop, three jobs</h4>
          <div class="glyphs">{glyphs}</div>
          <p>The same looping shape is a numeral in one manuscript and a cipher sign in another. In the Voynich it is the letter transcribed {eva('d')}, which opens the common word {eva('daiin')}. Shape alone fixes no value.</p>
        </div>
      </div>
      {links(('Getty calendar', 'https://www.getty.edu/art/collection/object/105T1H'), ('St. Gallen, Cod. Sang. 827, p. 18', 'https://www.e-codices.ch/en/csg/0827/18'), ('Glyph sources and crops', REPO + 'research/visual-sources/script/README.md'))}'''))

    # 20 Where words meet ---------------------------------------------------
    edges = {(r['edition'], r['boundary']): float(r['mi_excess']) for r in read_csv('text-analysis/boundaries/published-generator-edges.csv')}
    groups = [('Zandbergen–Landini', 'ZL'), ('Takahashi', 'IT'), ('Modern imitation', 'Voynichizer v21 fixture')]
    bars = []
    for i, (label, key) in enumerate(groups):
        x0 = 30 + i * 175
        within = edges[key, 'all within line']
        across = edges[key, 'line within paragraph']
        for j, (v, c) in enumerate([(within, '#0071e3'), (across, '#86868b')]):
            h = max(abs(v), .0015) / .22 * 210
            x = x0 + j * 58
            bars.append(f'<rect x="{x}" y="{240 - h:.1f}" width="46" height="{h:.1f}" rx="5" fill="{c}"/>'
                        f'<text x="{x + 23}" y="{232 - h:.1f}" text-anchor="middle" class="val">{v:.3f}</text>')
        bars.append(f'<text x="{x0 + 52}" y="266" text-anchor="middle" class="lab">{E(label)}</text>')
    edge_chart = svg(560, 280, ''.join(bars))
    out.append(g.add('edges', 'between', 'Where words meet', f'''
      {head('Between the words', 'Where words meet', 'The last sign of one word predicts the first sign of the next — but only on the same line. Across a line break the link all but disappears.')}
      <div class="two">
        <div>
          <h4 class="ch">Association between neighbouring word edges</h4>
          <div class="sub">Bits of association beyond a page shuffle, between the last sign of a word and the first of the next.</div><div class="sub"><span class="key"><i style="background:#0071e3"></i>Within a line</span><span class="key"><i style="background:#86868b"></i>Across a line break</span></div>
          {edge_chart}
        </div>
        <div class="stack">
          <div class="pair-line"><img src="{pics.scan(65, (.06, .085, .45, .16), 'edge-yq', 1000)}" alt=""><div class="cap">On f33r, {eva('ytchedy')} ends in {eva('y')} and the next word, {eva('qokar')}, begins with {eva('q')}. Across the manuscript, nearly half of the association is this one pair.</div></div>
          <h4>A modern control</h4>
          <p>A recent program writes Voynich-like books that hide a real message. Its book shows the same contrast. Shuffling its words within each page erased the association — yet the hidden 608-byte message still decoded exactly.</p>
          <h4>What that means</h4>
          <p>The pattern can come from the way text is written down, with or without a message. It cannot by itself show what the manuscript says.</p>
        </div>
      </div>
      {links(('Mechanism study', REPO + 'publications/pdf/mechanism-study.pdf'), ('Line-break measurements', REPO + 'text-analysis/boundaries/published-generator-notes.md'))}'''))

    # 21 Measuring the spaces -----------------------------------------------
    ink = {r['group']: r for r in read_csv('text-analysis/boundaries/matched-pairs/ink-check.csv')}
    test = {r['scope']: r for r in read_csv('text-analysis/boundaries/matched-pairs/rectangle-test.csv')}
    stroke = {r['scope']: r for r in read_csv('text-analysis/boundaries/stroke-endpoints/coverage.csv')}
    allm = test['all measurable']
    dots = []
    scale = lambda v: 150 + v / 46 * 390  # noqa: E731
    for i, (key, label, color) in enumerate([('agreed join', 'Both join', '#86868b'), ('disputed', 'Editors disagree', '#E06D48'),
                                             ('agreed space', 'Both split', '#0071e3')]):
        r = ink[key]
        y = 24 + i * 44
        lo, hi, md = float(r['min_ink_px']), float(r['max_ink_px']), float(r['median_ink_px'])
        dots.append(f'<text x="0" y="{y + 1}" class="lab">{label}</text><text x="0" y="{y + 17}" class="tick">{r["clips"]} clips</text>'
                    f'<line x1="{scale(lo):.1f}" y1="{y}" x2="{scale(hi):.1f}" y2="{y}" stroke="{color}" stroke-opacity=".35" stroke-width="8" stroke-linecap="round"/>'
                    f'<circle cx="{scale(md):.1f}" cy="{y}" r="8" fill="{color}" stroke="#fff" stroke-width="2.5"/>'
                    f'<text x="{scale(md):.1f}" y="{y - 14}" text-anchor="middle" class="val">{md:.1f}</text>'
                    )
    dots.append(''.join(f'<text x="{scale(v):.1f}" y="152" text-anchor="middle" class="tick">{v}</text>' for v in (0, 10, 20, 30, 40)))
    dots.append(f'<text x="{scale(20):.1f}" y="170" text-anchor="middle" class="tick">ink gap between r and a, scan pixels</text>')
    dot_chart = svg(560, 176, ''.join(dots))
    surv = round(float(allm['share_surviving_exact_match']) * 100)
    face = {r['design']: r for r in read_csv('text-analysis/lexicon/spacing/historical-summary.csv')}['folio']
    cmp = []
    for i, (label, mean, lo, hi, color) in enumerate([
            ('Any agreed space', allm['mean_shape_blind_difference'], allm['blind_low'], allm['blind_high'], '#c7c7cc'),
            ('Same two letters', allm['mean_exact_difference'], allm['exact_low'], allm['exact_high'], '#E06D48')]):
        y = i * 34
        m, a, b = (abs(float(v)) for v in (mean, lo, hi))
        px = lambda v: 150 + v / 7 * 360  # noqa: E731
        cmp.append(f'<text x="0" y="{y + 19}" class="lab">{label}</text>'
                   f'<rect x="150" y="{y + 6}" width="{px(m) - 150:.1f}" height="20" rx="5" fill="{color}"/>'
                   f'<line x1="{px(b):.1f}" y1="{y + 16}" x2="{px(a):.1f}" y2="{y + 16}" stroke="#1d1d1f" stroke-width="1.5"/>'
                   f'<text x="{px(a) + 8:.1f}" y="{y + 20}" class="val">{m:.1f} px</text>')
    cmp_chart = svg(560, 64, ''.join(cmp))
    out.append(g.add('spaces', 'between', 'Measuring the spaces', f'''
      {head('Between the words', 'Measuring the spaces', 'Editors disagree about many spaces. Measured on the page, the disputed ones are narrower — even between exactly the same two letters.')}
      <div class="two">
        <div>
          <h4 class="ch">One pair of letters, measured by hand</h4>
          <div class="sub">Koen Gheuens measured the ink between {eva('r')} and {eva('a')} in 47 places for a 2026 survey of 1,697 readers. Dot: median. Bar: range. The ranges overlap.</div>
          {dot_chart}
          <h4 class="ch" style="margin-top:22px">Across the manuscript</h4>
          <div class="sub">How much narrower a disputed space is than agreed spaces on its page, measured on the editors’ word boxes. Line: 95% interval.</div>
          {cmp_chart}
        </div>
        <div class="space-right">
          <div class="new">New in this edition</div>
          <div class="big">{surv}%</div>
          <p class="big-l">of the difference between disputed and agreed spaces remains when each disputed space is compared only with agreed spaces between the <b>same two letters on the same page</b>.</p>
          <div class="stats2">
            {stat(f"{int(allm['disputes']):,}", f"disputed spaces compared, on {allm['pages']} pages")}
            {stat(f"{float(allm['share_narrower_than_exact']):.0%}", 'of disputed spaces are narrower than their matched agreed spaces')}
            {stat(f"{stroke['disputed']['accepted']} of {stroke['disputed']['presented']}", 'disputed gaps on six lines measured directly by two readers')}
          </div>
          <p class="small">The shapes of the neighbouring letters explain under a fifth of the difference. On the {spell(face['strata'])} pages where hand-measured ink allows the same test, the disputed gap was the narrower one in {spell(face['lower'])} of {spell(face['pairs'])} comparisons. None of this shows where the scribe meant a word to end.</p>
        </div>
      </div>
      {links(('The matched-letter analysis', REPO + 'text-analysis/boundaries/matched-pairs/README.md'), ('Same-page ink comparison', REPO + 'text-analysis/lexicon/spacing/README.md'), ('Stroke measurements', REPO + 'text-analysis/boundaries/stroke-endpoints/README.md'), ('Gheuens’s survey data', 'https://github.com/voynichtalk/spaces/tree/895307e3c8d5fbb5ccb3fe18e0bfc1f73174afbf/results'))}'''))

    # The hypothesis chapter ------------------------------------------------
    out += hypothesis(g, pics, rows, counts_by)

    # Closing: what is still open -------------------------------------------
    open_q = [('What is the text?', 'A language, a cipher or a procedure that produces no message. There is still no reading.'),
              ('Where was it made?', 'Italian and German clues point different ways; one specialist calls it Alpine.'),
              ('One scribe or five?', 'Davis and Timm read the same handwriting differently.'),
              ('In what order?', 'A watercourse across separated leaves shows that some sheets were rebound out of order. How many is debated.'),
              ('Before Prague?', 'No record places the book anywhere before the early seventeenth century.'),
              ('Which plants?', 'Few identifications command agreement.')]
    oq = ''.join(f'<div class="oq"><h4>{E(a)}</h4><p>{E(b)}</p></div>' for a, b in open_q)
    explore = [('Illustrated folio atlas', 'Every scan, described', REPO + 'publications/pdf/folio-atlas.pdf'),
               ('Word atlas', 'Every word, located on its folio', REPO + 'text-analysis/lexicon/README.md'),
               ('Yale’s digital facsimile', 'The original photographs', YALE),
               ('Knowledge base', 'Nearly 600 sourced claims', REPO + 'research/KNOWLEDGE-BASE.md'),
               ('Spacing study', 'Ink, readers and word order', REPO + 'publications/pdf/spacing-study.pdf'),
               ('Research handoff', 'The next experiments', REPO + 'research/VISUAL-GUIDE.md')]
    ex = ''.join(f'<a class="ex" href="{u}"><b>{E(a)}</b><span>{E(b)}</span></a>' for a, b, u in explore)
    out.append(g.add('open', '', 'What is still open', f'''
      {head('Open questions', 'What is still open', 'Six centuries on, the basic questions remain. These are the ones the evidence could still settle.')}
      <div class="open-grid"><div class="oqs">{oq}</div><div class="explore"><h4>Explore further</h4>{ex}</div></div>
      <div class="colophon">Manuscript images: Beinecke MS 408, Beinecke Rare Book and Manuscript Library, Yale University, from the Internet Archive facsimile; the unfolded zodiac sheet and the details in the hypothesis chapter are Yale’s own photographs. Comparison images are credited beside them. Set in Inter and JetBrains Mono. An AI-assisted research notebook; every figure traces to a table in the repository.</div>'''))

    thumbs = {
        'book': pics.file(ROOT / 'publications/source/art/unfolded.jpg', (.0, .02, .5, .98), 'toc-book', 700),
        'inside': pics.scan(20, (.38, .12, .98, .62), 'toc-inside', 700),
        'writing': pics.scan(65, (.06, .04, .47, .22), 'toc-writing', 900),
        'reading': pics.file(VS / 'zodiac/voynich-gemini.jpg', None, 'toc-reading', 700),
        'between': pics.scan(187, (.0, .17, .4, .34), 'toc-between', 900),
        'hypothesis': pics.file(VS / 'hypothesis/crowned.jpg', (.08, .0, .78, 1), 'toc-hypothesis', 700),
    }
    span = {}
    for n, (key, chapter, _) in enumerate(g.pages, 1):
        if chapter:
            first = span.setdefault(chapter, [n, n, key])
            first[1] = n
    cards = ''.join(f'''
      <a class="toc-card" href="#{span[k][2]}">
        <div class="toc-img" style="background-image:url('{thumbs[k]}')"></div>
        <div class="toc-n">{i + 1:02d}</div>
        <div class="toc-t">{E(t)}</div>
        <div class="toc-d">{E(d)}</div>
        <div class="toc-p">Pages {span[k][0]}–{span[k][1]}</div>
      </a>''' for i, (k, t, d) in enumerate(CHAPTERS))
    out[1] = out[1].replace('@@TOC@@', cards)
    pics.close()
    return g, out


# ---------------------------------------------------------------- styles

CSS = r'''
@font-face{font-family:Inter;src:url('{F}/Inter-Regular.ttf');font-weight:400}
@font-face{font-family:Inter;src:url('{F}/Inter-Italic.ttf');font-weight:400;font-style:italic}
@font-face{font-family:Inter;src:url('{F}/Inter-Medium.ttf');font-weight:500}
@font-face{font-family:Inter;src:url('{F}/Inter-SemiBold.ttf');font-weight:600}
@font-face{font-family:Display;src:url('{F}/InterDisplay-SemiBold.ttf');font-weight:600}
@font-face{font-family:Mono;src:url('{F}/JetBrainsMono-Regular.ttf');font-weight:400}
@page{size:1280px 800px;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{font-family:Inter;color:#1d1d1f;font-size:16px;line-height:1.5;font-feature-settings:'kern','calt','cv11'}
a{color:#0066cc;text-decoration:none}
i{font-style:italic}
.page{width:1280px;height:800px;position:relative;overflow:hidden;break-after:page;background:#fff;padding:60px 72px 0}
.page.dark{background:#000;color:#f5f5f7}
.dark a{color:#2997ff}
.eyebrow{font-weight:600;font-size:15px;letter-spacing:-.005em;color:#0071e3;margin-bottom:10px}
h1{font-family:Display;font-weight:600;font-size:104px;line-height:.98;letter-spacing:-.035em;color:#f5f5f7}
h2{font-family:Display;font-weight:600;font-size:50px;line-height:1.06;letter-spacing:-.028em}
h4{font-weight:600;font-size:17px;line-height:1.3;letter-spacing:-.012em;margin-bottom:6px}
.lede{font-size:21px;line-height:1.42;color:#6e6e73;letter-spacing:-.01em;margin-top:14px;max-width:800px}
.dark .lede{color:#a1a1a6}
p{color:#424245;font-size:15.5px;line-height:1.55;letter-spacing:-.005em}
.dark p{color:#a1a1a6}
.small{font-size:13.5px;color:#6e6e73;line-height:1.5;margin-top:10px}
.eva{font-family:Mono;font-size:.9em;letter-spacing:-.01em;color:#1d1d1f;background:#f5f5f7;border-radius:5px;padding:1px 5px}
.dark .eva{background:#1d1d1f;color:#f5f5f7}
.more::after{content:'\00a0›'}
.links{position:absolute;left:72px;bottom:62px;display:flex;gap:30px;font-size:14px;font-weight:500}
footer{position:absolute;left:72px;right:72px;bottom:24px;display:flex;justify-content:space-between;font-size:12px;color:#86868b;letter-spacing:-.003em}
footer a{color:#86868b}
.dark footer, .dark footer a{color:#6e6e73}
footer .dot{margin:0 8px}
footer .num{margin-left:20px;font-feature-settings:'tnum';color:#1d1d1f;font-weight:500}
.dark footer .num{color:#f5f5f7}
figure img{display:block;width:100%;height:100%;object-fit:cover;border-radius:14px}
figcaption{font-size:12.5px;line-height:1.4;color:#86868b;margin-top:8px}
svg text{font-family:Inter}
svg .tick{font-size:11.5px;fill:#86868b}
svg .lab{font-size:13.5px;fill:#1d1d1f;font-weight:500}
svg .val{font-size:12.5px;fill:#6e6e73;font-feature-settings:'tnum'}
svg .evatick{font-family:Mono;font-size:15px;fill:#1d1d1f}
.key{display:inline-flex;align-items:center;gap:6px;margin-right:14px;font-size:12.5px;color:#6e6e73;font-weight:400}
.key i{display:inline-block;width:10px;height:10px;border-radius:3px}

/* cover */
.cover-img{position:absolute;right:0;top:0;height:800px;width:auto}
.cover-text{position:absolute;left:80px;top:178px;width:560px}
.cover-text h1{margin-top:6px}
.cover-sub{font-size:26px;line-height:1.32;letter-spacing:-.018em;color:#a1a1a6;margin-top:30px;max-width:500px}
.cover-cta{display:inline-block;margin-top:40px;font-size:18px;font-weight:500}
.cover-foot{position:absolute;left:80px;bottom:46px;font-size:13px;color:#6e6e73}
.cover-foot .dot{margin:0 8px}

/* contents */
.toc{display:grid;grid-template-columns:repeat(6,1fr);gap:14px;margin-top:40px}
.toc-card{display:block;color:#1d1d1f;background:#f5f5f7;border-radius:18px;overflow:hidden;height:432px;position:relative}
.toc-img{height:190px;background-size:cover;background-position:center}
.toc-n{font-family:Display;font-weight:600;font-size:15px;color:#0071e3;padding:18px 18px 0}
.toc-t{font-family:Display;font-weight:600;font-size:21px;letter-spacing:-.02em;line-height:1.14;padding:6px 18px 0;min-height:54px}
.toc-d{font-size:13.5px;line-height:1.45;color:#6e6e73;padding:8px 18px 0}
.toc-p{position:absolute;left:18px;bottom:16px;font-size:12.5px;color:#86868b}

/* at a glance */
.split{display:flex;gap:56px;height:680px}
.tall-figure{width:452px;flex:none;height:640px}
.tall-figure img{height:600px;border-radius:16px}
.split-text{flex:1;padding-top:6px;position:relative}
.split-text .links{position:static;margin-top:26px}
.stats{display:grid;grid-template-columns:repeat(3,1fr);column-gap:28px;row-gap:26px;margin-top:34px}
.stat .v{font-family:Display;font-weight:600;font-size:34px;letter-spacing:-.025em;line-height:1.05;font-feature-settings:'tnum';white-space:nowrap}
.stat .l{font-size:13.5px;line-height:1.45;color:#6e6e73;margin-top:8px}
.note{margin-top:30px;font-size:14px;color:#6e6e73;padding-top:18px;border-top:1px solid #e8e8ed}

/* map */
.map-label{font-size:13px;color:#86868b;margin-top:34px;margin-bottom:10px}
.map-strip svg{display:block}
.sec-grid{display:grid;grid-template-columns:repeat(7,1fr);gap:14px;margin-top:30px}
.sec-card{display:block;color:#1d1d1f}
.sec-img{height:196px;border-radius:12px;background-size:cover;background-position:center;background-color:#000}
.sec-name{font-weight:600;font-size:14.5px;margin-top:12px;display:flex;align-items:center;gap:7px;letter-spacing:-.01em;white-space:nowrap}
.sec-name i{width:10px;height:10px;border-radius:3px;display:inline-block;flex:none}
.sec-meta{font-size:12.5px;color:#86868b;margin-top:2px}

/* history */
.timeline{display:grid;grid-template-columns:repeat(7,1fr);gap:0;margin-top:54px;height:250px}
.ev{padding-right:22px}
.ev-rail{position:relative;height:44px}
.ev-rail i{position:absolute;left:0;top:8px;width:14px;height:14px;border-radius:50%;background:#0071e3;box-shadow:0 0 0 4px #fff}
.ev-rail::before{content:'';position:absolute;left:0;right:-1px;top:14px;height:2px;background:#0071e3}
.ev:last-child .ev-rail::before{display:none}
.ev:nth-child(1) .ev-rail::before,.ev:nth-child(4) .ev-rail::before{background:repeating-linear-gradient(90deg,#c7c7cc 0 6px,transparent 6px 11px)}
.gap{position:absolute;left:26px;top:20px;font-size:11.5px;color:#86868b;white-space:nowrap;background:#fff;padding:0 6px}
.ev-date{font-family:Display;font-weight:600;font-size:26px;letter-spacing:-.02em;font-feature-settings:'tnum';white-space:nowrap}
.ev-head{font-weight:600;font-size:15px;letter-spacing:-.01em;margin-top:6px}
.ev-text{font-size:13px;line-height:1.45;color:#6e6e73;margin-top:4px}
.cols3{display:grid;grid-template-columns:repeat(3,1fr);gap:40px}
.hist-notes{margin-top:24px;padding-top:26px;border-top:1px solid #e8e8ed}

/* section pages */
.dark.portrait,.dark.square{padding:0}
.sec-layout{display:flex;height:800px}
.sec-main{width:600px;flex:none;height:800px;position:relative;display:flex;align-items:center;justify-content:center;background:#000}
.square .sec-main{width:700px}
.sec-main img{max-width:100%;max-height:800px;display:block}
.main-cap{position:absolute;left:24px;bottom:22px;font-size:12px;color:#86868b;background:rgba(0,0,0,.55);padding:4px 10px;border-radius:20px}
.sec-text{flex:1;padding:66px 72px 0 56px;position:relative}
.sec-text h2{color:#f5f5f7}
.sec-text .lede{font-size:20px}
.body{margin-top:18px}
.facts{display:flex;gap:34px;margin-top:26px;padding-top:20px;border-top:1px solid #2c2c2e}
.fv{font-family:Display;font-weight:600;font-size:26px;letter-spacing:-.02em;color:#f5f5f7;font-feature-settings:'tnum'}
.fl{font-size:12.5px;color:#86868b;margin-top:2px}
.dets{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-top:28px}
.det img{width:100%;height:168px;object-fit:cover;border-radius:12px;display:block}
.det figcaption{color:#86868b}
.sec-text .links{position:absolute;left:56px;bottom:62px}
.portrait footer{left:656px}
.square .det img{height:132px}
.square .sec-text .lede{font-size:19px}
.square footer{left:756px}
.landscape .wide-main{height:388px;margin:-60px -72px 0;position:relative;background:#000;display:flex;align-items:center;justify-content:center;overflow:hidden}
.landscape .wide-main img{width:100%;height:100%;object-fit:cover;object-position:50% 42%}
.landscape .wide-text{display:grid;grid-template-columns:520px 1fr;column-gap:56px;margin-top:30px}
.landscape .wide-text h2{color:#f5f5f7;font-size:44px}
.landscape .wide-text > .eyebrow,.landscape .wide-text > h2,.landscape .wide-text > .lede,.landscape .wide-text > .body{grid-column:1}
.landscape .wide-text .lede{font-size:18px}
.landscape .wide-text .body{font-size:14.5px;margin-top:12px}
.landscape .facts{grid-column:2;grid-row:1 / span 2;margin-top:0;border-top:none;padding-top:0}
.landscape .dets{grid-column:2;grid-row:3 / span 2;margin-top:0;align-self:start}
.landscape .det img{height:128px}
.landscape .wide-text .links{left:72px}

/* writing */
.line-wrap{position:relative;margin-top:34px}
.line-wrap img{width:100%;height:auto;border-radius:14px;display:block}
.wbox{position:absolute;border:2px solid #0071e3;border-radius:8px;background:rgba(0,113,227,.06)}
.wtags{position:relative;height:44px}
.wtag{position:absolute;top:12px;transform:translateX(-50%)}
.wtag span{font-family:Mono;font-size:16px;color:#0071e3;background:#e8f2fd;border-radius:7px;padding:3px 9px}
.line-notes{margin-top:22px}
.two{display:grid;grid-template-columns:1fr 1fr;gap:72px;margin-top:34px}
.ch{font-size:17px}
.sub{font-size:13px;color:#86868b;margin-bottom:16px;line-height:1.45}
.anatomy{display:flex;gap:8px;margin-top:4px}
.seg{flex:1}
.seg-g{font-family:Mono;font-size:26px;text-align:center;background:#f5f5f7;border-radius:10px;padding:10px 0}
.seg-l{font-size:12px;color:#6e6e73;text-align:center;margin-top:8px;line-height:1.35}
.strips{margin-top:40px}
.strip-row{display:flex;flex-direction:column;margin-bottom:14px}
.strip-l{font-weight:600;font-size:14px;margin-bottom:8px;display:flex;align-items:center;gap:16px}
.strip-l .key{margin-right:0}
.hand-notes{margin-top:22px}

/* reading */
.claims-wrap{display:grid;grid-template-columns:1fr 330px;gap:48px;margin-top:26px}
table.claims{border-collapse:collapse;width:100%;font-size:13.5px;line-height:1.4;align-self:start}
.claims th{text-align:left;font-weight:600;font-size:12px;color:#86868b;padding:0 12px 8px 0;border-bottom:1px solid #d2d2d7}
.claims td{padding:7px 12px 7px 0;border-bottom:1px solid #e8e8ed;vertical-align:top;color:#424245}
.claims .yr{font-weight:600;color:#1d1d1f;font-feature-settings:'tnum';width:48px}
.claims .who{font-weight:600;color:#1d1d1f;width:150px}
.claims .obj{color:#6e6e73;width:300px}
.families{background:#f5f5f7;border-radius:18px;padding:22px 24px 18px;align-self:start}
.fam{margin-top:14px;font-size:13.5px;line-height:1.45;color:#424245}
.fam b{font-weight:600;color:#1d1d1f;display:block}
.tests{display:grid;grid-template-columns:repeat(4,1fr);gap:18px;margin-top:34px}
.test{background:#f5f5f7;border-radius:18px;overflow:hidden;height:418px}
.test-img{height:170px;background-size:cover;background-position:center}
.test-v{font-family:Display;font-weight:600;font-size:38px;letter-spacing:-.03em;padding:20px 22px 0;font-feature-settings:'tnum'}
.test-t{font-weight:600;font-size:15px;padding:2px 22px 0}
.test p{font-size:13.5px;line-height:1.5;padding:8px 22px 0;color:#6e6e73}
.pairs{display:grid;grid-template-columns:1fr 1fr;gap:56px;margin-top:34px}
.pair-imgs{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.pair-imgs figure img{height:290px;background:#f5f5f7}
.pair h4{margin-top:18px}
.pair p{font-size:14.5px}
.signs{display:grid;grid-template-columns:1fr 1fr;gap:56px;margin-top:34px}
.signs .pair-imgs figure img{height:260px}
.glyph-panel{background:#f5f5f7;border-radius:18px;padding:26px 28px;align-self:start}
.glyphs{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin:16px 0 18px}
.glyph-img{background:#fff;border-radius:12px;height:150px;display:flex;align-items:center;justify-content:center;overflow:hidden}
.glyph-img img{height:96px;width:auto}
.glyph b{display:block;font-size:14px;margin-top:10px}
.glyph span{font-size:12.5px;color:#86868b}
.glyph-panel p{font-size:14.5px}

/* between */
.stack h4{margin-top:20px}
.pair-line img{width:100%;height:96px;object-fit:cover;border-radius:12px;display:block}
.pair-line .cap{font-size:13px;color:#6e6e73;margin-top:10px;line-height:1.5}
.space-right{position:relative}
.new{display:inline-block;font-size:12px;font-weight:600;color:#E06D48;letter-spacing:.01em}
.big{font-family:Display;font-weight:600;font-size:92px;letter-spacing:-.04em;line-height:1;margin-top:6px;color:#E06D48}
.big-l{font-size:17px;line-height:1.45;color:#1d1d1f;margin-top:10px;max-width:480px}
.big-l b{font-weight:600}
.stats2{display:grid;grid-template-columns:repeat(3,1fr);gap:22px;margin-top:26px;padding-top:20px;border-top:1px solid #e8e8ed}
.stats2 .v{font-size:26px}
.stats2 .l{font-size:12.5px}
.open-grid{display:grid;grid-template-columns:1fr 360px;gap:56px;margin-top:30px}
.oqs{display:grid;grid-template-columns:1fr 1fr;column-gap:40px;row-gap:26px;align-content:start}
.oq p{font-size:14.5px}
.explore{background:#f5f5f7;border-radius:18px;padding:20px 26px 12px;align-self:start}
.ex{display:block;padding:8px 0;border-bottom:1px solid #e1e1e6}
.ex:last-child{border-bottom:none}
.ex b{display:block;font-weight:600;font-size:14.5px;color:#0066cc}
.ex span{font-size:12.5px;color:#6e6e73}
.colophon{position:absolute;left:72px;right:72px;bottom:60px;font-size:11.5px;line-height:1.5;color:#86868b;border-top:1px solid #e8e8ed;padding-top:14px}

/* hypothesis chapter */
.chip{display:inline-block;font-size:11.5px;font-weight:600;line-height:1;padding:6px 10px;border-radius:20px;letter-spacing:0;white-space:nowrap}
.chip.seen{color:#1E7B36;background:#E4F5E9}
.chip.lead{color:#A85B00;background:#FDF1DD}
.chip.open{color:#5F6368;background:#EEEEF0}
.chip.fail{color:#C0362C;background:#FCE9E7}
.chip.ctx{color:#3A3A9C;background:#EAEAFB}
.dark .chip.seen{color:#6BE08F;background:rgba(52,199,89,.16)}
.dark .chip.lead{color:#FFC466;background:rgba(255,159,10,.16)}
.dark .chip.open{color:#C7C7CC;background:rgba(255,255,255,.12)}
.stands{position:absolute;left:72px;right:72px;bottom:98px;display:flex;gap:18px;align-items:baseline;border-top:1px solid #e8e8ed;padding-top:14px}
.stands b{font-size:12px;font-weight:600;color:#5E5CE6;white-space:nowrap;letter-spacing:.01em}
.stands span{font-size:13.5px;line-height:1.5;color:#424245}
.hy-two{margin-top:30px;gap:64px}
.hy-big{font-family:Display;font-weight:600;font-size:76px;letter-spacing:-.04em;line-height:1;margin-bottom:10px}
.hy-two h4.mt{margin-top:22px}
.tp-wrap{display:flex;gap:52px}
.tp{display:flex;flex:none;width:606px;height:520px}
.tp-col{flex:none}
.tp-h{font-size:12.5px;font-weight:600;color:#86868b;height:24px}
.tp-photo{position:relative;width:306px;height:496px}
.tp-photo img{width:306px;height:496px;object-fit:cover;border-radius:14px;display:block}
.tp-mid{position:relative;flex:1;margin-top:24px}
.tp-l{position:absolute;left:0;right:0;transform:translateY(-50%);text-align:center}
.tp-l::before,.tp-l::after{content:'';position:absolute;top:9px;width:11px;height:1.5px;background:#1d1d1f}
.tp-l::before{left:2px}.tp-l::after{right:2px}
.tp-l b{display:block;font-size:13px;font-weight:600}
.tp-l span{display:block;font-size:11.5px;color:#86868b}
.tp-text{flex:1;padding-top:0}
.tp-text h2{font-size:44px}
.tp-text .lede{font-size:17.5px;margin-top:12px}
.tp-ch{margin-top:22px;font-size:15px}
.tp-strip{display:grid;grid-template-columns:repeat(5,1fr);gap:8px;margin-top:8px}
.tp-t div{height:128px;border-radius:10px;background-size:cover;background-position:50% 30%}
.tp-t b{display:block;font-size:12px;font-weight:600;margin-top:6px}
.tp-t span{display:block;font-size:11.5px}
.tp-t .ok{color:#1E7B36}.tp-t .no{color:#86868b}
.tp-q{font-size:15px;line-height:1.5;margin-top:18px;padding-top:16px;border-top:1px solid #e8e8ed;color:#424245}
.gd-wrap{display:flex;gap:44px}
.gd{flex:none;width:500px;height:520px}
.gd-h{font-size:12.5px;font-weight:600;color:#86868b;height:24px}
.gd-row{display:flex;height:496px}
.gd-photo{position:relative;flex:none;width:313px;height:496px}
.gd-photo img{width:313px;height:496px;object-fit:cover;border-radius:14px;display:block}
.gd-mid{position:relative;flex:1}
.gd-l{position:absolute;left:0;right:0;transform:translateY(-50%);padding-left:34px}
.gd-l::before{content:'';position:absolute;left:6px;top:9px;width:20px;height:1.5px;background:#5E5CE6}
.gd-l b{display:block;font-size:14px;font-weight:600}
.gd-l span{display:block;font-size:12px;line-height:1.35;color:#6e6e73;margin-top:1px}
.gd-text{flex:1}
.gd-text h2{font-size:44px}
.gd-text .lede{font-size:17px;margin-top:12px}
.gd-ideas{display:grid;grid-template-columns:1fr 1fr;gap:18px 26px;margin-top:22px}
.gd-i{border-top:1px solid #e8e8ed;padding-top:12px}
.gd-i h4{font-size:14.5px;font-weight:600;letter-spacing:-.01em;color:#5E5CE6}
.gd-i p{font-size:14px;line-height:1.45;color:#1d1d1f;margin-top:5px}
.gd-i span{display:block;font-size:11.5px;color:#86868b;margin-top:6px}
.sf-tree{flex:none}
.sf{font-family:Inter;font-size:9.5px;font-weight:600;fill:#1d1d1f}
.sf-l{position:absolute;left:0;right:0;transform:translateY(-50%);padding-left:30px}
.sf-l i{position:absolute;left:10px;top:5px;width:10px;height:10px;border-radius:50%}
.sf-l b{display:block;font-size:14px;font-weight:600}
.sf-l span{display:block;font-size:12px;line-height:1.35;color:#6e6e73;margin-top:1px}
.sk-list{margin-top:6px}
.sk{display:flex;align-items:center;gap:14px;padding:7px 0;border-top:1px solid #e8e8ed}
.sk:first-child{border-top:0}
.sk-img{flex:none;width:44px;height:44px;border-radius:10px;background-size:cover;background-position:center}
.sk-img.none{background:repeating-linear-gradient(135deg,#f5f5f7 0 6px,#ececf0 6px 12px)}
.sk>div:nth-child(2){flex:1}
.sk b{display:block;font-size:14.5px;font-weight:600;letter-spacing:-.01em}
.sk span:not(.chip){display:block;font-size:12.5px;color:#6e6e73;margin-top:1px}
.rr{display:flex;justify-content:space-between;align-items:center;padding:9px 0;border-bottom:1px solid #e8e8ed;font-size:14px}
.rr > div{display:flex;gap:6px}
.rk{display:inline-block;min-width:44px;text-align:center;font-size:12.5px;font-weight:600;padding:5px 0;border-radius:8px;background:#f5f5f7;color:#424245;font-feature-settings:'tnum'}
.rk.top{background:#5E5CE6;color:#fff}
.rk-t{font-size:12.5px;font-weight:600;color:#424245}
.rr-h{font-size:12.5px;font-weight:600;color:#86868b;margin-top:18px;padding-bottom:6px;border-bottom:1px solid #e8e8ed}
.pt{display:flex;align-items:center;gap:16px;margin-top:22px}
.pt-word{display:flex;gap:6px}
.pt-l{font-family:Mono;font-size:24px;width:42px;height:50px;border-radius:10px;background:#f5f5f7;display:flex;align-items:center;justify-content:center}
.pt-l.r{background:#EAEAFB;color:#3A3A9C}
.pt-arrow{font-size:22px;color:#86868b}
.pt-out{font-family:Display;font-weight:600;font-size:30px;letter-spacing:-.01em}
.pt-note{margin-top:12px}
.pe-wrap{margin-top:30px}
.pe-band{height:30px;border-radius:10px 10px 0 0;background:#EAEAFB;display:flex;align-items:center;padding:0 16px}
.pe-band span{font-size:12.5px;font-weight:600;color:#3A3A9C}
.pe-row{display:grid;grid-template-columns:repeat(5,1fr)}
.pe{padding:16px 18px 18px 16px;border-top:2px solid #5E5CE6;background:linear-gradient(#F6F6FE,#fff)}
.pe-d{font-family:Display;font-weight:600;font-size:28px;letter-spacing:-.02em;white-space:nowrap}
.pe p{font-size:13.5px;line-height:1.45;margin-top:6px;color:#424245}
.hy-hero{height:420px;margin:-60px -72px 0;position:relative;overflow:hidden}
.hy-hero img{width:100%;height:100%;object-fit:cover;object-position:50% 40%;display:block}
.hy-open{display:grid;grid-template-columns:440px 1fr;gap:56px;margin-top:44px}
.hy-open h2{font-size:64px;color:#f5f5f7;line-height:1.02}
.hy-open .lede{margin-top:6px;font-size:21px;color:#d2d2d7}
.hy-note{margin-top:18px;font-size:14.5px;color:#86868b}
.rd-grid{display:grid;grid-template-columns:repeat(7,1fr);gap:14px;margin-top:34px}
.rd-img{height:150px;border-radius:12px;background-size:cover;background-position:center}
.rd-card p{font-size:13px;line-height:1.45;color:#424245;margin-top:6px}
.rd-foot{display:flex;gap:14px;align-items:center;margin-top:30px;font-size:13.5px;color:#6e6e73}
.five{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-top:30px}
.five-card{display:block;background:#f5f5f7;border-radius:18px;padding:18px 22px 18px;height:186px;color:#1d1d1f;position:relative}
.five-n{position:absolute;right:20px;top:18px;font-size:13px;font-weight:600;color:#5E5CE6}
.five-v{font-family:Display;font-weight:600;font-size:36px;letter-spacing:-.03em;line-height:1.05;margin-top:4px;white-space:nowrap}
.five-t{font-weight:600;font-size:15.5px;margin-top:6px;letter-spacing:-.01em}
.five-card p{font-size:13px;line-height:1.45;color:#6e6e73;margin-top:4px;max-width:300px}
.five-card .chip{position:absolute;right:20px;bottom:18px}
.five-story{display:flex;justify-content:space-between;align-items:center;margin-top:14px;background:#5E5CE6;color:#fff;border-radius:18px;padding:20px 26px}
.five-story b{font-weight:600;font-size:17px;letter-spacing:-.01em}
.five-story span{font-size:15px;opacity:.92}
.five-story span::after{content:'\00a0›'}
.hy-cols{margin-top:26px}
.hy-cols p{font-size:14.5px}
.hy-fig img{height:270px}
.zo-row{display:grid;grid-template-columns:repeat(12,1fr);gap:8px;margin-top:28px}
.zo{text-align:center}
.zo-img{width:80px;height:80px;border-radius:50%;margin:0 auto 10px;background-size:cover;background-position:center}
.zo-img.lost{border:1.5px dashed #c7c7cc;display:flex;align-items:center;justify-content:center}
.zo-img.lost span{font-size:11.5px;color:#86868b}
.zo b{display:block;font-size:12.5px;font-weight:600;letter-spacing:-.01em}
.zo span{display:block;font-size:12px;color:#6e6e73}
.zo-n{font-size:12px;font-weight:600;margin-top:4px;font-feature-settings:'tnum'}
.zo-n.match{color:#1E8E3E}.zo-n.miss{color:#C26A00}.zo-n.vary{color:#8e8e93}
.zo-f{font-size:11px;font-weight:600;color:#5E5CE6;height:16px;margin-top:2px}
.zo-key{margin-top:10px;text-align:center}
.zo-notes{margin-top:16px}
.sy{display:grid;grid-template-columns:360px 1fr;gap:48px;margin-top:26px}
.sy-rose{position:relative}
.sy-rose img{width:360px;height:348px;object-fit:cover;border-radius:16px;display:block}
.sy-n{position:absolute;left:16px;top:10px;font-family:Display;font-weight:600;font-size:64px;letter-spacing:-.04em;color:#fff;text-shadow:0 1px 12px rgba(0,0,0,.45)}
.sy-cap{font-size:12.5px;color:#86868b;margin-top:8px}
blockquote{font-family:Display;font-weight:600;font-size:23px;line-height:1.3;letter-spacing:-.018em;color:#1d1d1f}
blockquote cite{display:block;font-family:Inter;font-style:normal;font-weight:400;font-size:13px;color:#86868b;letter-spacing:0;margin-top:10px}
.sy-three{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;margin-top:22px}
.sy-mini{height:128px;border-radius:12px;background-size:cover;background-position:center;background-color:#f5f5f7}
.sy-mini.tree{display:flex;align-items:center;justify-content:center}
.sy-mini.tree svg{height:118px;width:auto}
.sy-three b{display:block;font-size:14px;font-weight:600;margin-top:10px}
.sy-three span{display:block;font-size:12.5px;line-height:1.45;color:#6e6e73;margin-top:2px}
.dark .lede{max-width:900px}
.beats{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin-top:30px}
.beat-img{height:240px;border-radius:14px;background-size:cover;background-position:center}
.beat h4{color:#f5f5f7;margin-top:16px}
.narrow .sec-main{width:400px}
.narrow footer{left:456px}
.scns{margin-top:26px;display:grid;grid-template-columns:1fr 1fr;column-gap:36px;border-top:1px solid #2c2c2e}
.scn{display:flex;gap:14px;padding:16px 0;border-bottom:1px solid #2c2c2e}
.scn-n{flex:none;width:26px;height:26px;border-radius:50%;background:#5E5CE6;color:#fff;font-weight:600;font-size:13px;display:flex;align-items:center;justify-content:center;margin-top:2px}
.scn h4{color:#f5f5f7;margin-bottom:2px}
.scn p{font-size:14px;line-height:1.45;color:#c7c7cc}
.scn span{font-size:12px;color:#86868b}
.themes{display:grid;grid-template-columns:1fr 1fr;column-gap:36px;margin-top:22px}
.themes h4{color:#9B99FF;font-size:14px}
.themes p{font-size:14px;color:#c7c7cc}
.scn-foot{display:flex;gap:8px;flex-wrap:wrap;margin-top:22px}
.beat p{font-size:13.5px;margin-bottom:12px}
.story-foot{position:absolute;left:72px;right:72px;bottom:96px;display:grid;grid-template-columns:1fr 1fr;gap:48px;border-top:1px solid #2c2c2e;padding-top:14px}
.story-foot b{display:block;font-size:12.5px;font-weight:600;color:#9B99FF;margin-bottom:3px}
.story-foot span{font-size:13.5px;line-height:1.5;color:#c7c7cc}
.sp-row{display:grid;grid-template-columns:repeat(4,1fr);gap:18px;margin-top:24px}
.sp{background:#f5f5f7;border-radius:18px;overflow:hidden;height:348px;padding-bottom:18px}
.sp-img{height:144px;background-size:cover;background-position:center}
.sp-img.none{display:flex;align-items:center;justify-content:center;background:repeating-linear-gradient(135deg,#f5f5f7 0 10px,#ececf0 10px 20px)}
.sp-img.none span{font-size:13px;color:#86868b}
.sp-h{font-family:Display;font-weight:600;font-size:24px;letter-spacing:-.02em;padding:16px 20px 0}
.sp-e{font-size:13px;color:#86868b;padding:0 20px}
.sp p{font-size:13.5px;line-height:1.45;padding:8px 20px 0;color:#424245}
.sp-s{font-size:12.5px;font-weight:600;color:#5E5CE6;padding:6px 20px 12px}
.sp .chip{margin-left:20px}
.sc{margin-top:6px}
.sc-row{display:flex;justify-content:space-between;align-items:center;padding:9px 0;border-bottom:1px solid #e8e8ed;font-size:14.5px}
.ts{display:flex;gap:14px;margin-top:14px}
.ts-n{flex:none;width:26px;height:26px;border-radius:50%;background:#5E5CE6;color:#fff;font-weight:600;font-size:13px;display:flex;align-items:center;justify-content:center;margin-top:1px}
.ts p{font-size:14px}
.rival{background:#f5f5f7;border-radius:14px;padding:14px 18px;margin-top:18px}
.rival b{display:block;font-size:13.5px;font-weight:600}
.rival span{font-size:13.5px;line-height:1.5;color:#424245}
'''


# ---------------------------------------------------------------- render

def chrome():
    candidates = [os.environ.get('VOYNICH_CHROME')]
    candidates += [shutil.which(n) for n in ('chromium', 'chromium-browser', 'google-chrome', 'google-chrome-stable', 'chrome')]
    candidates += sorted(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome'), reverse=True)
    candidates += sorted(glob.glob(os.path.expanduser('~/.cache/ms-playwright/chromium-*/chrome-linux*/chrome')), reverse=True)
    candidates += ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
                   '/Applications/Chromium.app/Contents/MacOS/Chromium']
    for c in candidates:
        if c and Path(c).is_file():
            return c
    raise SystemExit('Set VOYNICH_CHROME to a Chrome or Chromium executable.')


def render(pages, guide):
    css = CSS.replace('{F}', FONTS.as_uri())
    doc = ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
           '<title>The Voynich Manuscript: a visual guide</title>'
           f'<style>{css}</style></head><body>{"".join(pages)}</body></html>')
    index = OUT / 'guide.html'
    index.write_text(doc, encoding='utf-8')
    raw = OUT / 'guide-chrome.pdf'
    subprocess.run([chrome(), '--headless', '--no-sandbox', '--disable-gpu', '--no-pdf-header-footer',
                    '--allow-file-access-from-files', '--run-all-compositor-stages-before-draw',
                    '--virtual-time-budget=10000', f'--print-to-pdf={raw}', index.as_uri()],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    with pymupdf.open(raw) as pdf:
        if len(pdf) != len(guide.pages):
            raise ValueError(f'Expected {len(guide.pages)} pages, Chromium produced {len(pdf)}: a page overflowed.')
        pdf.set_metadata({'title': 'The Voynich Manuscript: a visual guide', 'author': 'Voynich Manuscript research notebook',
                          'subject': 'An illustrated guide to Beinecke MS 408', 'creator': 'publications/source/visual_guide.py',
                          'producer': 'Chromium and PyMuPDF', 'creationDate': '', 'modDate': ''})
        toc, current = [], None
        names = dict((c[0], c[1]) for c in CHAPTERS)
        for i, (key, chapter, title) in enumerate(guide.pages, 1):
            if chapter and chapter != current:
                toc.append([1, names[chapter], i])
                current = chapter
            toc.append([2 if chapter else 1, title, i])
        pdf.set_toc(toc)
        pdf.save(BUILD / 'visual-guide.pdf', garbage=3, deflate=True)
        # Diagram plates also saved as pictures: page key, file name, width in CSS pixels.
        for key, name, width in (('ev-pools', 'two-pools', 606), ('garden', 'garden', 500)):
            plate = next(i for i, page in enumerate(guide.pages) if page[0] == key)
            clip = pymupdf.Rect(52 * .75, 50 * .75, (72 + width + 20) * .75, (64 + 520 + 16) * .75)
            pix = pdf[plate].get_pixmap(matrix=pymupdf.Matrix(3.2, 3.2), clip=clip, alpha=False)
            Image.frombytes('RGB', (pix.width, pix.height), pix.samples).save(
                BUILD / f'visual-guide-{name}.jpg', quality=88, optimize=True)
        pix = pdf[3].get_pixmap(matrix=pymupdf.Matrix(4 / 3, 4 / 3), alpha=False)
        Image.frombytes('RGB', (pix.width, pix.height), pix.samples).save(
            BUILD / 'visual-guide-preview.jpg', quality=88, optimize=True)
    raw.unlink()


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    guide, pages = build()
    render(pages, guide)
    print(f'visual-guide.pdf: {len(guide.pages)} pages')


if __name__ == '__main__':
    main()
