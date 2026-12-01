"""Typeset the boundary study from the result tables in boundaries/."""
import csv
import math
from io import BytesIO
from xml.sax.saxutils import escape

import pymupdf as fitz
from PIL import Image
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

from paths import BUILD, FONT_DIR, ROOT, SCAN

DATA = ROOT / 'boundaries'
W, H = A4
X = 43
CW = W - X * 2
for name, f in [('S', 'DejaVuSans'), ('B', 'DejaVuSans-Bold'), ('T', 'DejaVuSerif'), ('M', 'DejaVuSansMono')]:
    pdfmetrics.registerFont(TTFont(name, str(FONT_DIR / (f + '.ttf'))))
ink = '#232F32'; green = '#245D53'; light = '#D6DFD9'; soft = '#566663'; grid = '#E3E8E5'
ZL = '#257de0'      # Zandbergen–Landini edition in every chart
IT = '#f47230'      # Takahashi edition in every chart
c = canvas.Canvas(str(BUILD / 'boundary-study.pdf'), pagesize=A4, pageCompression=1)
c.setTitle('Where neighbouring words depend on each other in the Voynich Manuscript')
c.setAuthor('Codex research analysis')
folio = fitz.open(SCAN)
register = list(csv.DictReader((ROOT / 'scan-register.csv').open()))
y = 0
pg = 0


def rows(name, **where):
    with (DATA / name).open(encoding='utf-8') as stream:
        return [r for r in csv.DictReader(stream) if all(r[k] == v for k, v in where.items())]


def rule(yy):
    c.setStrokeColor(HexColor(light)); c.setLineWidth(.7); c.line(X, yy, W - X, yy)


def p(txt, xx, top, w=CW, fs=10.2, lead=15.1, font='S', color=ink):
    a = Paragraph(txt, ParagraphStyle('p', fontName=font, fontSize=fs, leading=lead,
                                      textColor=HexColor(color), splitLongWords=False))
    _, h = a.wrap(w, 900); a.drawOn(c, xx, top - h); return top - h


def body(s):
    global y; y = p(s, X, y) - 9


def section(s):
    global y; y = p(escape(s), X, y, fs=12.5, lead=17, font='B', color=green) - 4


def links(*pairs):
    global y
    line = '  ·  '.join('<a href="' + escape(u, {'"': '&quot;'}) + '" color="' + green + '"><u>' + escape(n) + '</u></a>'
                        for n, u in pairs)
    y = p(line, X, y, fs=8.5, lead=12, color=soft) - 12


def yale(i):
    return register[i - 1]['yale_image_record']


def mark(title, sect):
    global y, pg
    if pg:
        finish(); c.showPage()
    pg += 1; c.bookmarkPage('b' + str(pg)); c.addOutlineEntry(title, 'b' + str(pg), 0)
    p('BEINECKE MS 408   /   ' + escape(sect.upper()), X, H - 34, fs=8.5, lead=12, font='B', color=green)
    y = p(escape(title), X, H - 56, fs=23, lead=29, font='T') - 11; rule(y); y -= 15


def finish():
    assert y > 44, (pg, y)
    rule(37); p('Boundaries in the Voynich Manuscript   /   December 1, 2026', X, 30, fs=8, lead=10, color=soft)
    c.setFont('S', 8); c.drawRightString(W - X, 21, str(pg))


def picture(scan, box, height, caption):
    global y
    entry = folio[scan - 1].get_images()[0]
    im = Image.open(BytesIO(folio.extract_image(entry[0])['image']))
    im = im.crop(tuple(int(a * (im.width if i % 2 == 0 else im.height)) for i, a in enumerate(box)))
    buf = BytesIO(); im.convert('RGB').save(buf, 'JPEG', quality=90); buf.seek(0)
    a = min(CW / im.width, height / im.height); w = im.width * a; h = im.height * a
    c.setFillColor(HexColor('#F1F2EC')); c.rect(X, y - height, CW, height, fill=1, stroke=0)
    c.drawImage(ImageReader(buf), X + (CW - w) / 2, y - height + (height - h) / 2, width=w, height=h)
    y = p(escape(caption), X, y - height - 4, CW, 8.1, 11, color=soft) - 13


def table(heads, data, widths):
    global y
    assert abs(sum(widths) - CW) < 0.01
    for i, row in enumerate([heads, *data]):
        yy = y; xx = X
        if i == 0:
            c.setFillColor(HexColor('#E1EBE4')); c.rect(X, y - 20, CW, 20, fill=1, stroke=0)
        for t, w in zip(row, widths):
            bottom = p(escape(t), xx + 5, y - 4, w - 10, 8.8, 12.5, 'B' if i == 0 else 'S', green if i == 0 else ink)
            yy = min(yy, bottom - 4); xx += w
        y = yy; rule(y)
    y -= 12


def text(xx, yy, s, size=7.8, color=soft, align='left', font='S'):
    c.setFillColor(HexColor(color)); c.setFont(font, size)
    {'left': c.drawString, 'right': c.drawRightString, 'center': c.drawCentredString}[align](xx, yy, s)


def title(s):
    """Chart title in the text ink; reserves its height."""
    global y
    y = p(escape(s), X, y, fs=8.8, lead=12.5, font='B') - 6


def dot(xx, yy, color, r=4):
    c.setFillColor(HexColor('#FFFFFF')); c.circle(xx, yy, r + 2, fill=1, stroke=0)
    c.setFillColor(HexColor(color)); c.circle(xx, yy, r, fill=1, stroke=0)


def whisker(x1, y1, x2, y2):
    c.setStrokeColor(HexColor(ink)); c.setLineWidth(.8); c.line(x1, y1, x2, y2)


def gridline(x1, y1, x2, y2, strong=False):
    c.setStrokeColor(HexColor(light if strong else grid)); c.setLineWidth(.6); c.line(x1, y1, x2, y2)


def bars():
    """Horizontal bars: shared information by kind of boundary, one edition."""
    global y
    title('Information shared by the last sign of a word and the first sign of the next, in bits. '
          'Zandbergen–Landini edition. Whiskers are 95% intervals from resampling pages.')
    names = {'narrow': 'Doubtful space', 'clear': 'Clear space', 'gap': 'Drawing between the words',
             'line': 'Line break', 'para': 'Paragraph break'}
    data = rows('junction-by-boundary.csv', edition='ZL', language='all')
    left = X + 150; right = W - X - 34; top = y; step = 23
    scale = (right - left) / 0.6
    zero = left + 0.05 * scale
    bottom = top - step * len(data)
    for tick in (0, 0.1, 0.2, 0.3, 0.4, 0.5):
        xx = zero + tick * scale
        gridline(xx, top, xx, bottom, strong=tick == 0)
        text(xx, bottom - 10, f'{tick:.1f}', align='center')
    for i, r in enumerate(data):
        mid = top - step * i - step / 2
        value = float(r['excess_bits'])
        text(left - 8, mid - 3, names[r['boundary']], size=8.6, color=ink, align='right')
        width = value * scale
        c.setFillColor(HexColor(ZL))
        if width > 6:
            c.roundRect(zero, mid - 6, width, 12, 4, fill=1, stroke=0)
            c.rect(zero, mid - 6, 6, 12, fill=1, stroke=0)
        else:
            c.rect(min(zero, zero + width), mid - 6, max(abs(width), 1.2), 12, fill=1, stroke=0)
        lo, hi = float(r['excess_low']), float(r['excess_high'])
        whisker(zero + lo * scale, mid, zero + hi * scale, mid)
        text(zero + max(hi, value) * scale + 6, mid - 3, f'{value:.2f}'.replace('-0.00', '0.00'), size=8.6, color=ink)
    y = bottom - 24


def distance_chart():
    """Lines: shared information against the measured gap, both editions."""
    global y
    title('Shared information against the measured gap between two words, in bits. '
          'One EVA character is about 9 pixels wide.')
    order = ['0', '3', '6', '9', '12', '15 to 18']
    left = X + 30; right = W - X - 8; top = y - 6; height = 150; bottom = top - height
    slots = len(order) + 2
    xs = [left + (i + 0.5) * (right - left) / slots for i in range(slots)]
    scale = height / 0.55
    base = bottom + 0.05 * scale
    for tick in (0, 0.1, 0.2, 0.3, 0.4, 0.5):
        yy = base + tick * scale
        gridline(left, yy, right, yy, strong=tick == 0)
        text(left - 6, yy - 3, f'{tick:.1f}', align='right')
    divider = (xs[5] + xs[6]) / 2
    gridline(divider, bottom, divider, top)
    for i, name in enumerate(order):
        text(xs[i], bottom - 11, name, align='center')
    text(xs[6], bottom - 11, 'under 45', align='center'); text(xs[7], bottom - 11, '45 or more', align='center')
    text((xs[0] + xs[5]) / 2, bottom - 23, 'space, pixels', align='center', color=ink)
    text((xs[6] + xs[7]) / 2, bottom - 23, 'drawing, pixels', align='center', color=ink)
    ends = {}
    for edition, color, shift in (('ZL', ZL, -3.5), ('IT', IT, 3.5)):
        data = {r['gap_pixels']: float(r['excess_bits'])
                for r in rows('junction-by-distance.csv', edition=edition, language='all')}
        points = [(xs[i] + shift, base + data[name] * scale) for i, name in enumerate(order)]
        c.setStrokeColor(HexColor(color)); c.setLineWidth(2); c.setLineJoin(1); c.setLineCap(1)
        path = c.beginPath(); path.moveTo(*points[0])
        for point in points[1:]:
            path.lineTo(*point)
        c.drawPath(path, stroke=1, fill=0)
        drawing = [v for k, v in data.items() if k.startswith('under') or k.endswith('or more')]
        points += [(xs[6 + j] + shift, base + v * scale) for j, v in enumerate(drawing)]
        for point in points:
            dot(point[0], point[1], color)
        ends[edition] = (points[0], data['0'])
    text(ends['IT'][0][0] + 9, ends['IT'][0][1] + 6, f"{ends['ZL'][1]:.2f}", size=8.4, color=ink)
    lx = right - 190; ly = top - 6
    for label, color in (('Zandbergen–Landini', ZL), ('Takahashi', IT)):
        dot(lx, ly + 3, color); text(lx + 9, ly, label, size=8.4, color=ink)
        lx += 9 + pdfmetrics.stringWidth(label, 'S', 8.4) + 18
    y = bottom - 36


def scatter():
    """Dots: how much closer or wider a pair is written than its shapes predict."""
    global y
    title('Each dot is a pair of signs meeting at a clear space, Takahashi edition. Horizontal: how much more '
          'often than chance the pair occurs, as a power of two. Vertical: pixels of space beyond what the two '
          'shapes predict.')
    data = rows('pair-gaps.csv', edition='IT')
    left = X + 30; right = W - X - 8; top = y - 4; height = 150; bottom = top - height
    xmin, xmax, ymin, ymax = -3.2, 2.6, -2.0, 4.0
    fx = lambda v: left + (v - xmin) / (xmax - xmin) * (right - left)
    fy = lambda v: bottom + (v - ymin) / (ymax - ymin) * height
    for tick in (-2, 0, 2, 4):
        gridline(left, fy(tick), right, fy(tick), strong=tick == 0)
        text(left - 6, fy(tick) - 3, f'{tick:+d}' if tick else '0', align='right')
    for tick in (-3, -2, -1, 0, 1, 2):
        gridline(fx(tick), bottom, fx(tick), top, strong=tick == 0)
        label = {-3: 'an eighth', -2: 'a quarter', -1: 'half', 0: 'chance', 1: 'twice', 2: 'four times'}[tick]
        text(fx(tick), bottom - 11, label, align='center')
    pts = [(float(r['log2_observed_over_expected']), float(r['gap_beyond_shapes_pixels']), int(r['count']),
            r['ending'], r['opening']) for r in data]
    sw = sum(n for _, _, n, _, _ in pts)
    mx = sum(a * n for a, _, n, _, _ in pts) / sw; my = sum(b * n for _, b, n, _, _ in pts) / sw
    slope = (sum(n * (a - mx) * (b - my) for a, b, n, _, _ in pts) / sum(n * (a - mx) ** 2 for a, _, n, _, _ in pts))
    c.setStrokeColor(HexColor(ink)); c.setLineWidth(.8)
    c.line(fx(-3), fy(my + slope * (-3 - mx)), fx(2), fy(my + slope * (2 - mx)))
    for a, b, n, _, _ in sorted(pts, key=lambda t: -t[2]):
        dot(fx(a), fy(min(b, ymax)), IT, r=max(4, min(8, math.sqrt(n) / 4.5)))
    for ending, opening, dx, dy in (('y', 'a', 8, -3), ('r', 'q', 8, 2)):
        for a, b, n, e, o in pts:
            if (e, o) == (ending, opening):
                text(fx(a) + dx, fy(b) + dy, f'{e} then {o}', size=8.2, color=ink)
    y = bottom - 24


def quires():
    """Dots with whiskers: gain in each held-out quire."""
    global y
    title('Gain from layout when a whole quire is held out, in bits per word. Zandbergen–Landini edition. '
          'Whiskers are 95% intervals from resampling pages.')
    data = rows('q-held-out-by-quire.csv', edition='ZL', model='+line above')
    left = X + 34; right = W - X - 8; top = y - 4; height = 104; bottom = top - height
    lo, hi = -0.12, 0.22
    fy = lambda v: bottom + (v - lo) / (hi - lo) * height
    for tick in (-0.1, 0, 0.1, 0.2):
        gridline(left, fy(tick), right, fy(tick), strong=tick == 0)
        text(left - 6, fy(tick) - 3, f'{tick:.1f}', align='right')
    step = (right - left) / len(data)
    for i, r in enumerate(data):
        xx = left + (i + 0.5) * step
        whisker(xx, fy(max(float(r['gain_low']), lo)), xx, fy(min(float(r['gain_high']), hi)))
        dot(xx, fy(float(r['gain_over_spelling'])), ZL)
        text(xx, bottom - 11, r['quire_number'], align='center')
        if r['quire_number'] == '13':
            text(xx + 8, fy(float(r['gain_over_spelling'])) + 5, f"{float(r['gain_over_spelling']):.2f}", size=8.4, color=ink)
    text((left + right) / 2, bottom - 23, 'held-out quire', align='center', color=ink)
    y = bottom - 36


def cell(name, **where):
    return rows(name, **where)[0]


# ---------------------------------------------------------------- page 1
mark('Where neighbouring words depend on each other', 'Overview')
body('In the Voynich text the last sign of a word helps predict the first sign of the next. A word beginning qo follows a '
     'word ending in y far more often than chance. This has been known since the 1970s. This study asks where the '
     'dependence holds. It holds between two words written close together on the same line, and nowhere else.')
picture(66, (0.20, 0.165, 0.97, 0.405), 186,
        'f33v. Every line of writing passes two flower stems. Words on either side of a stem are neighbours in reading '
        'order and stand apart on the page.')
section('The link needs the two words to be side by side')
bars()
clear = cell('junction-by-boundary.csv', edition='ZL', language='all', boundary='clear')
body(f"Across {int(clear['pairs']):,} clear spaces a word opens with q {float(clear['q_after_y']):.1%} of the time after a "
     f"word ending in y and {float(clear['q_after_other']):.1%} of the time otherwise. Across a drawing the two figures "
     'are 4.1% and 2.5%, and across a line break 16.2% and 14.4%. The Takahashi edition agrees. Each measure subtracts '
     'the value found after shuffling the second words among the pairs of one page.')
body('Three 2026 preprints reported the stop at line breaks and drawings first. Their authors could not check it against '
     'the page, and the fullest of them has no public code. This study repeats the measurements on two published '
     'editions, adds distances measured on the page images, and tests the result on quires held out of fitting.')
links(('f33v at Yale', yale(66)), ('Rozanova and Temerev', 'https://arxiv.org/abs/2608.17096'),
      ('Schwartz', 'https://bootloops.ai/voynich.pdf'),
      ('Caniatti and Claude', 'https://voynichizer.com/research/Caniatti_Claude_2026_Voynich_writing_system_v1.pdf'),
      ('Smith and Ponzi, 2019', 'https://doi.org/10.1080/01611194.2019.1596998'))

# ---------------------------------------------------------------- page 2
mark('The link fades with distance on the page', 'Measured gaps')
cover = cell('distance-coverage.csv', edition='IT')
body('A transliteration records that a space or a drawing separates two words. It does not record how wide the space is. '
     'The voynichese.com project attached every transcribed word to a rectangle on the page image. Aligning those '
     f"rectangles with the Takahashi edition locates {float(cover['share_located']):.1%} of its words and gives a "
     f"measured gap for {int(cover['measured_pairs']):,} pairs.")
distance_chart()
body('Words that touch share 0.45 bits. At a gap of two characters the dependence is gone, with no drawing involved. '
     'A drawing ends the dependence because it puts distance between the words.')
section('Favoured pairs are written closer together')
scatter()
summary = cell('pair-gap-summary.csv', edition='IT', language='all')
body('The width of a space depends on the shapes beside it, so the comparison first gives every ending and every opening '
     f"its own shift. Across {summary['pair_types']} pair types, pairs that occur more often than chance are written "
     f"tighter than their shapes predict (correlation {float(summary['weighted_correlation']):.2f}, "
     f"p = {float(summary['permutation_p']):.3f}). Avoided pairs such as y then a are written wider. The rectangles are "
     'a third reading of the page and sit on a 3-pixel grid. They are not measurements of ink.')
links(('Word rectangles and their licence', 'https://github.com/voynichese/voynichese/blob/wiki/DataSets.md'),
      ('Archive used', 'https://github.com/lrozanova/voynich-units'))

# ---------------------------------------------------------------- page 3
mark('Starting without a neighbour', 'Line starts, drawings and labels')
body('A word can lack a close neighbour on its left in several ways, and each behaves differently. The table counts '
     'words that open with o and a gallows sign (ok, ot, op, of) and gives the share that carry an initial q.')
share = {r['context']: r for r in rows('q-share-by-context.csv', edition='ZL', language='all')}
wanted = [('after a clear space, previous ends in y', 'After a clear space, previous word ends in y'),
          ('after a clear space, previous ends otherwise', 'After a clear space, previous word ends otherwise'),
          ('line start', 'At the start of a line'), ('after a drawing', 'Directly after a drawing'),
          ('label: zodiac figure', 'Label beside a zodiac figure'),
          ('label: plant fragment', 'Label beside a plant fragment')]
table(['Where the word stands', 'With q', 'Share', '95% interval'],
      [[label, f"{int(share[k]['with_q']):,} of {int(share[k]['o_gallows_openings']):,}",
        f"{float(share[k]['share_with_q']):.0%}",
        f"{float(share[k]['share_low']):.0%} to {float(share[k]['share_high']):.0%}"] for k, label in wanted],
      [250, 100, 60, CW - 410])
starts = {r['opening']: r for r in rows('line-start-repeats.csv', edition='ZL')}
body('Line starts are rich in q, and successive lines avoid opening alike. The same opening follows itself '
     f"{starts['any']['same_opening_on_next_line']} times, against {float(starts['any']['shuffled_mean']):.0f} when the "
     f"lines of each paragraph are shuffled. For q the figures are {starts['q']['same_opening_on_next_line']} and "
     f"{float(starts['q']['shuffled_mean']):.0f}. A word after a drawing shares the y, d and s openings of a line start "
     'but almost never opens with q or a gallows. Labels, which stand alone, are barer still.')
before = {r['context']: r for r in rows('closings-by-context.csv', edition='ZL', language='all')}
body(f"Words before a drawing are short ({float(before['before a drawing']['mean_units']):.1f} signs against "
     f"{float(before['before a clear space']['mean_units']):.1f} in mid-line) and often end in d or s, as line ends do. "
     f"They lack the final m of line ends ({float(before['before a drawing']['m']):.0%} against "
     f"{float(before['line end']['m']):.0%}), which belongs to the right margin alone.")
section('The words were chosen with the layout in view')
body('A text that exists before it is written out cannot know where lines will break or where a plant will intrude. '
     'A displacement test keeps each page’s words in order and slides its sequence of boundaries along them by a random '
     'offset, so each drawing and line break lands on a different pair of neighbours.')
moved = {r['boundary']: r for r in rows('layout-displacement.csv', edition='ZL')}
table(['Boundary', 'Real layout', '400 displaced layouts', 'Displaced at or below real'],
      [[label, f"{float(moved[k]['real_layout_bits']):.2f} bits",
        f"{float(moved[k]['displaced_mean_bits']):.2f} ({float(moved[k]['displaced_low']):.2f} to "
        f"{float(moved[k]['displaced_high']):.2f})", moved[k]['displaced_at_or_below_real']]
       for k, label in (('gap', 'Drawing'), ('line', 'Line break'), ('para', 'Paragraph break'))],
      [130, 100, 150, CW - 380])
body('These values are uncorrected, and a small sample inflates them equally in every arrangement. The real drawings and '
     'line breaks fall where neighbouring words are unrelated. No displaced layout comes close. Whoever chose the '
     'word forms did so while placing them on this page, or on a draft with the same lines and drawings.')

# ---------------------------------------------------------------- page 4
mark('Predicting q on quires never seen', 'A held-out test and what follows')
body('A word is eligible when it begins with o or qo and both spellings occur in the training quires, as okeedy and '
     'qokeedy do. Each quire is held out in turn. The baseline knows how often that spelling takes q. The later models '
     'add where the word stands, the last sign of the word to its left, and how the line above opened.')
held = {r['model']: r for r in rows('q-held-out.csv', edition='ZL', sample='all eligible tokens')}
table(['Model', 'Bits per word', 'Gain over the baseline', '95% interval'],
      [[label, f"{float(held[k]['bits_per_token']):.3f}",
        '' if k == 'spelling' else f"{float(held[k]['gain_over_spelling']):.3f}",
        '' if k == 'spelling' else f"{float(held[k]['gain_low']):.3f} to {float(held[k]['gain_high']):.3f}"]
       for k, label in (('spelling', 'The spelling’s own q rate'), ('+position', '+ position on the page'),
                        ('+neighbour', '+ last sign of the left neighbour'),
                        ('+line above', '+ opening of the line above'))],
      [210, 90, 120, CW - 420])
quires()
body(f"The test covers {int(held['spelling']['tokens']):,} words on {held['spelling']['pages']} pages. The gain is positive in "
     '14 of 15 held-out quires and in each of four hands. Removing words whose left neighbour has the same or a '
     'one-edit spelling does not reduce it. Layout explains about a tenth of the choice. The sign is conditioned by '
     'its surroundings without being determined by them.')
section('What this supports')
body('The initial q, and the pairing of endings and openings generally, were decided while writing, with the nearest '
     'ink in view. A reading that gives q a fixed plaintext value has to explain why that value appears after a '
     'neighbouring y and at line starts, and almost never beside a drawing or on a label. A fixed text copied out with '
     'arbitrary line breaks is ruled out for these features. The text may still be meaningless, or carry a message in '
     'an encoding with free choices, or have been composed for this layout. These tests cannot separate the three.')
section('Limits')
body('Drawing gaps are few, and three quarters lie in the herbal pages of Currier language A. The rectangles are quantised and '
     'undocumented. Two editions of one manuscript test sensitivity to transcription. They are not independent witnesses. '
     'The analysis was designed after seeing the data. The held-out quires and the displacement test are the parts least '
     'exposed to that.')
links(('Methods, tables and limits', 'https://github.com/karimifarzam/Voynich-Manuscript/blob/main/boundaries/README.md'),
      ('Knowledge base', 'https://github.com/karimifarzam/Voynich-Manuscript/blob/main/research/KNOWLEDGE-BASE.md'))
finish(); c.showPage(); c.save()
