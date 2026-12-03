"""Typeset the follow-up on writing mechanisms from the checked research tables."""
import csv
from PIL import Image
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph

from paths import BUILD, FONT_DIR, ROOT

for name in ['DejaVuSans', 'DejaVuSerif', 'DejaVuSans-Bold']:
    pdfmetrics.registerFont(TTFont(name, str(FONT_DIR/(name+'.ttf'))))
W, H = A4
X, CW = 43, W-86
INK, TEAL, MUTED, RULE = '#182F33', '#12645C', '#526564', '#D2DEDA'
c = Canvas(str(BUILD/'mechanism-study.pdf'), pagesize=A4)
c.setTitle('Testing writing mechanisms in the Voynich Manuscript')
c.setAuthor('Voynich Manuscript research notebook')
page_no = 0
y = 0


def line(s, size=10.8, leading=16.2, font='DejaVuSans', color=INK, gap=9, left=X, width=CW):
    global y
    p = Paragraph(s, ParagraphStyle('text', fontName=font, fontSize=size, leading=leading,
                                    textColor=colors.HexColor(color)))
    _, ht = p.wrap(width, H)
    p.drawOn(c, left, y-ht)
    y -= ht+gap


def title(name, section):
    global y, page_no
    if page_no:
        finish()
        c.showPage()
    page_no += 1
    y = H-34
    c.bookmarkPage(str(page_no))
    c.addOutlineEntry(name, str(page_no))
    line('BEINECKE MS 408   /   '+section.upper(), 8.3, 12, 'DejaVuSans-Bold', TEAL)
    line(name, 25, 30, 'DejaVuSerif', gap=14)


def heading(s):
    line(s, 13, 18, 'DejaVuSans-Bold', TEAL, gap=4)


def finish():
    if y < 43:
        raise ValueError(f'Content overflows page {page_no}: {y}')
    c.setStrokeColor(colors.HexColor(RULE))
    c.line(X, 38, W-X, 38)
    c.setFont('DejaVuSans', 8)
    c.setFillColor(colors.HexColor(MUTED))
    c.drawString(X, 24, 'Testing writing mechanisms   /   1 December 2026')
    c.drawRightString(W-X, 24, str(page_no))


def rows(file):
    with (ROOT/file).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def table(headers, values, widths):
    global y
    for i,row in enumerate([headers,*values]):
        xx = X
        if i == 0:
            c.setFillColor(colors.HexColor('#E6F0EA'))
            c.rect(X, y-23, CW, 23, fill=1, stroke=0)
        for text,width in zip(row,widths):
            c.setFillColor(colors.HexColor(TEAL if not i else INK))
            c.setFont('DejaVuSans-Bold' if not i else 'DejaVuSans', 9.5)
            c.drawString(xx+6,y-15,str(text))
            xx += width
        y -= 23
        c.setStrokeColor(colors.HexColor(RULE))
        c.line(X,y,W-X,y)
    y -= 13


def link(label, url):
    line(f'<a href="{escape(url)}" color="{TEAL}"><u>{escape(label)}</u></a>',9,13,color=TEAL)


def width_plot(values):
    global y
    x_axis, span = X+118, 310
    for i in range(5):
        x = x_axis + span*i/4
        c.setStrokeColor(colors.HexColor(RULE)); c.line(x,y-78,x,y)
        c.setFont('DejaVuSans',8); c.setFillColor(colors.HexColor(MUTED))
        c.drawCentredString(x,y-92,f'{i/10:.1f}')
    for k,(label,actual,sim) in enumerate(values):
        yy=y-14-24*k
        c.setFont('DejaVuSans',10);c.setFillColor(colors.HexColor(INK))
        c.drawString(X+1,yy-3,label)
        left=x_axis+span*actual/.4
        right=x_axis+span*sim/.4
        c.setStrokeColor(colors.HexColor('#809992'));c.line(left,yy,right,yy)
        c.setFillColor(colors.HexColor(TEAL));c.circle(left,yy,4,fill=1,stroke=0)
        c.setStrokeColor(colors.HexColor('#AE5527'));c.setLineWidth(1.6)
        c.rect(right-4,yy-4,8,8,stroke=1,fill=0)
        c.setLineWidth(.7)
    y -= 101
    line('Filled circle = manuscript. Open square = model mean. Horizontal scale in bits per pair.',
         8.5,12,color=MUTED)


title('A message can survive the Voynich line pattern', 'A comparison with known plaintext')
line('A publicly released modern book that imitates Voynich writing shows a marked dependence between neighbouring word edges inside a line and almost none across a line break. Its 608-byte test message can be read back exactly. This makes it possible to ask what the same observation can establish about the historical manuscript.')
heading('An independent read-back')
line('We pinned Davide Caniatti’s Voynichizer v21 to its 4 October 2026 release, used the public test key to decode the bundled specimen, and compared the recovered file with the published plaintext. All 594 Unicode characters matched, including the opening sentence “This is the test text of the Voynichizer.” The count-based encoding and the later arrangement of the words have distinct jobs in this modern program.')
external = rows('text-analysis/boundaries/published-generator-edges.csv')
def edge(text, context):
    return next(r for r in external if r['edition']==text and r['boundary']==context)
series=['Voynichizer v21 fixture','ZL','IT']
table(['Boundary','Modern fixture','Historical ZL','Historical IT'],
      [[label,*[edge(e,kind)['mi_excess'] for e in series]]
       for label,kind in [('Within a line','all within line'),('Across a line break','line within paragraph')]],
      [169,116,110, CW-395])
line('Values are bits of mutual information between the last written unit of one word and the first of the next, after subtracting a within-page shuffle baseline. A small negative value is possible after subtraction. ZL and IT are two transcriptions of the same manuscript. All three series are restricted to 204 shared panel names.')
heading('What this establishes')
line('A procedure that deliberately arranges words by their neighbours can reproduce the size of this contrast while carrying a verifiable message. The historical writing remains undeciphered. The modern generator used the Voynich vocabulary during development, and its file format cannot represent drawings or doubtful spaces.')
link('Source, test file and release commit', 'https://github.com/AndreottiVIII/voynichizzatore/tree/4b1383c4320e7448e98f0d106bce4163374c4d7f')
link('Creator’s description of the writing procedure','https://voynichizer.com/how.html')
repo = 'https://github.com/karimifarzam/Voynich-Manuscript/blob/main/'
link('Full comparison table and methods', repo + 'text-analysis/boundaries/published-generator-notes.md')

title('Where an explicit writing rule breaks down', 'Training and held-out quires')
line('A separate model learned its inventory from even-numbered quires. On 134 odd-quire panels per edition, it wrote one training word at a time using the ending of its own previous word. We supplied the blank page structure and the gap-width categories where rectangles could be aligned. Test spellings, lengths and subjects were withheld from generation.')
heading('Distance between successive words')
g=rows('text-analysis/boundaries/generator-metrics.csv')
vals=[]
for k,label in [('up to 3 px','Up to 3 pixels'),('6–9 px','6–9 pixels'),('12–30 px','12–30 pixels')]:
    row=next(r for r in g if r['edition']=='ZL' and r['model']=='edge and width' and r['statistic']=='edge information: '+k)
    vals.append((label,float(row['real']),float(row['generated_mean'])))
width_plot(vals)
line('In the ZL experiment the gap-conditioned simulation reproduced the closest group almost exactly (0.361 versus 0.359 bits). At 12–30 pixels it produced 0.128 bits against 0.055 observed. IT also retained too much dependence in this last bin. The widths come from word rectangles on a three-pixel grid. The results test writing on supplied layouts, rather than a procedure that constructs the layout.')
heading('Failures that suggest the next model')
line('Successive ZL lines in the historical sample repeated their opening 0.467 times as often as shuffled openings. The model gave 0.820. In held-out running text, 66.3% of distinct real forms appeared only once, compared with 40.3% of generated forms. The model can reorder its training vocabulary, but it cannot invent a new spelling.')
heading('A separate test of copying')
line('On the earlier unseen-stem comparison, a fitted copier explained approximately 0.001 bits of the forward ending effect, against 0.043 observed in ZL and 0.035 in IT. This result uses the actual preceding contexts. Fully generated passages reach fewer eligible forms and give a broader range. Reversing the quire split leaves too few matched cases for a clear result.')
link('Page-generation results, controls and worked examples', repo + 'text-analysis/boundaries/generator-notes.md')
link('Copying test and checks', repo + 'text-analysis/boundaries/copying-notes.md')

title('Three apparent clues tested against controls', 'Spatial position, spelling and subject')
heading('Directly above a word')
line('On 358 matched Takahashi comparisons, 5.87% of directly aligned word pairs differed by at most one EVA unit, compared with 5.59% of flanking pairs on the same preceding line. The difference is +0.28 percentage points, with a 95% interval of −2.10 to +2.58 after resampling quires. A stricter test matching exact reading-order distance had only 162 aligned cases. Looking elsewhere on the preceding line remains a possible copying practice.')
heading('Repeating a spelling choice')
variant=rows('text-analysis/boundaries/variant-tests.csv')
table(['Adjacent choice','ZL excess agreement','IT excess agreement'],[
    [family,*[f"{float(next(r for r in variant if r['edition']==e and r['lag']=='1' and r['test']=='clear' and r['family']==family)['excess_pp']):+.2f} points" for e in ('ZL','IT')]]
    for family in sorted({r['family'] for r in variant})],[160,175,CW-335])
line('The ordinary-space tests compare with the preferences of the base spelling, panel and part of the line. Directly across drawings, only 22–38 ZL pairs qualify for each variant. The drawing evidence cannot tell whether these effects persist there.')
heading('A single feature that predicts the wrong distinction')
line('The sequence eo occurs in 4.93% of tokens on 43 early herbal leaves, 25.06% on the four late herbal leaves and 25.18% on six pharmaceutical leaves, using ZL split spaces. Used by itself, that spelling predicts the illustration group with 96.8% balanced accuracy across held-out quires. Yet it calls all four leaves in the one mixed quire pharmaceutical, including its two herbal leaves.')
line('Removing every eo-bearing word left 78.0% balanced accuracy in ZL split spacing, against 79.1% using the whole vocabulary. Other spelling or production differences remain plausible. The high overall score cannot identify the topic of an individual passage.')
link('Vertically aligned pairs and flanking controls', repo + 'text-analysis/boundaries/vertical-notes.md')
link('Spelling variants across spaces and drawings', repo + 'text-analysis/boundaries/variant-notes.md')
link('Herbal and pharmaceutical results by leaf', repo + 'text-analysis/corpus/section-spelling.md')

title('Measuring the space between ink strokes', 'Image pilot on three physical leaves')
line('Word rectangles helped locate candidate spaces. The distance measurement used the scan itself: blank columns between strokes in a horizontal band through the bodies of two neighbouring words. A single AI reviewer examined the crops with the pair labels hidden. Glyph shapes remained visible to the reviewer.')
plate = ROOT / 'text-analysis/boundaries' / 'ink' / 'review-examples.png'
with Image.open(plate) as im:
    scale = min(CW / im.width, 242 / im.height)
    w, h = im.width * scale, im.height * scale
c.drawImage(str(plate), X + (CW-w)/2, y-h, width=w, height=h)
y -= h+8
line('Examples from the reviewed scan. The complete inventory retains exclusions and the reader’s blind judgment for every candidate.',8.5,12,color=MUTED)
heading('What survived the location check')
line('The sample contained 37 favoured, 37 avoided and 37 near-neutral candidates across six faces in quire 20. Of 111 reviewed junctions, 72 passed image review. At the principal threshold the median space was 13.5 normalized pixels for favoured pairs, 16 for avoided pairs and 16 for neutral ones. The scale is equivalent to a 1,536-pixel page height. Pooling raw pixels across the two scan sizes reverses the order (11, 10, 10).')
line('A separate line-and-word registration check was the limiting step. Only f103r and f104v passed both high-confidence checks. They supplied 16 retained cases: 7 favoured, 5 avoided and 4 neutral, with median widths of 13, 15 and 15.5. The direction is compatible with tighter spacing at favoured pairs. The sample is too small and too local to validate the manuscript-wide rectangle result.')
line('Of 13 candidates where the rectangles met or overlapped, eight showed separated word bodies at the examined band and five were unscorable. None established ink contact. Body-band gaps, full-stroke distances and word rectangles measure different things.')
link('Review decisions, measurements and instructions for checking the scans', repo + 'text-analysis/boundaries/ink/README.md')

finish()
c.showPage()
c.save()
