"""Build the illustrated follow-up on spacing, reader judgments and recoverable text."""
import csv
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.graphics.shapes import Drawing, Circle, Line, String
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from paths import BUILD, FONT_DIR, ROOT

REPO = 'https://github.com/karimifarzam/Voynich-Manuscript/blob/main/'
GREEN, INK, MUTED, RULE = [colors.HexColor(c) for c in ('#08615c','#182e32','#4e6263','#d6e2df')]
W,H=A4
WIDTH=W-88
for font in ('DejaVuSans','DejaVuSans-Bold','DejaVuSerif'):
    pdfmetrics.registerFont(TTFont(font,str(FONT_DIR/(font+'.ttf'))))

styles={}
for name,font,size,leading,gap,col in [
    ('eyebrow','DejaVuSans-Bold',8.5,11,9,GREEN),('title','DejaVuSerif',25,31,13,INK),
    ('h','DejaVuSans-Bold',13,17,5,GREEN),('p','DejaVuSans',10.2,15.4,9,INK),
    ('note','DejaVuSans',8.7,12.4,8,MUTED),('link','DejaVuSans',8.6,12,6,GREEN)]:
    styles[name]=ParagraphStyle(name,fontName=font,fontSize=size,leading=leading,spaceAfter=gap,textColor=col)
story=[]


def paragraph(text,style='p'):
    story.append(Paragraph(text,styles[style]))


def heading(section,title):
    if story: story.append(PageBreak())
    paragraph('BEINECKE MS 408   /   '+section.upper(),'eyebrow')
    paragraph(title,'title')


def links(entries):
    paragraph('   ·   '.join(f'<link href="{escape(url)}" color="#08615c"><u>{escape(name)}</u></link>'
                              for name,url in entries),'link')


def rows(path):
    with (ROOT/path).open(newline='') as stream:
        return list(csv.DictReader(stream))


def table(data,widths):
    obj=Table(data,colWidths=widths,hAlign='LEFT')
    obj.setStyle(TableStyle([
        ('FONTNAME',(0,0),(-1,-1),'DejaVuSans'),('FONTNAME',(0,0),(-1,0),'DejaVuSans-Bold'),
        ('FONTSIZE',(0,0),(-1,-1),9),('TEXTCOLOR',(0,0),(-1,-1),INK),('TEXTCOLOR',(0,0),(-1,0),GREEN),
        ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e7f1ee')),('LINEBELOW',(0,0),(-1,-1),.5,RULE),
        ('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]))
    story.extend([obj,Spacer(1,10)])


def gap_plot(observations):
    points=[(int(r['box_gap']),float(r['ink_px'])) for r in observations if r['box_gap']!='']
    chart=Drawing(WIDTH-15,150)
    values=[-3,0,3,6,9]
    def x(v):return 55+values.index(v)*87
    def y(v):return 30+v*2.4
    for tic in [0,10,20,30,40]:
        chart.add(Line(40,y(tic),447,y(tic),strokeColor=RULE))
        chart.add(String(29,y(tic)-3,str(tic),fontName='DejaVuSans',fontSize=8,textAnchor='end',fillColor=MUTED))
    for v in values:
        chart.add(String(x(v),15,str(v),fontName='DejaVuSans',fontSize=8,textAnchor='middle',fillColor=MUTED))
    positions={}
    for gap,ink in sorted(points):
        # Stack close observations horizontally within the same x category.
        column=positions.setdefault(gap,[])
        offset=next(d for d in [0,1,-1,2,-2,3,-3,4,-4,5,-5] if
                    all(abs(ink-other)>2.4 or d!=taken for other,taken in column))
        column.append((ink,offset))
        chart.add(Circle(x(gap)+6*offset,y(ink),2.8,strokeColor=GREEN,fillColor=GREEN))
    chart.add(String(220,1,'Gap between editorial rectangles (inventory pixels)',fontName='DejaVuSans',
                     fontSize=8.7,fillColor=MUTED,textAnchor='middle'))
    story.append(chart)


def footer(canvas,doc):
    canvas.saveState()
    canvas.setTitle('Spacing and word order in the Voynich Manuscript')
    canvas.setAuthor('Voynich Manuscript research notebook')
    canvas.setStrokeColor(RULE)
    canvas.line(44,36,W-44,36)
    canvas.setFont('DejaVuSans',8)
    canvas.setFillColor(MUTED)
    canvas.drawString(44,23,'Spacing and word order   /   1 December 2026')
    canvas.drawRightString(W-44,23,str(doc.page))
    canvas.restoreState()


heading('Independent measurements','What a word box tells us about the ink')
paragraph('In a reader study released on 28 November 2026, Koen Gheuens marked the distance between the last ink of EVA r and the first ink of a at 47 places. Keeping the two letter shapes constant lets us test how closely the manuscript’s editorial rectangles track the visible spaces.')
paragraph('Human ink gap in the source scan, pixels','h')
gap_plot(rows('text-analysis/boundaries/reader-spaces/crosswalk.csv'))
paragraph('Each dot is one site with two consecutive word boxes. Dots within the same grid category are spread horizontally to show overlaps. The two pixel scales come from different image systems.','note')
paragraph('Across 31 sites on 20 leaves, the rank correlation was 0.62 (95% leaf-bootstrap interval 0.28–0.84). Seventeen editorial boxes met exactly. At those sites the person measuring the scan found gaps of 11.15 to 20.72 pixels. The crosswalk also located 14 sites joined by the Takahashi transcription and two split sites without an aligned pair of boxes. Joined sites have no interword box distance.')
paragraph('Two examples with the same overlapping boxes','h')
table([['Locus','Box gap','Ink gap','Readers choosing “two”'],
       ['f31v.5','−3','8.87 px','31.75%'],['f112v.18','−3','21.29 px','95.24%']],[105,98,105,WIDTH-308])
paragraph('Both preserve the r–a junction. At f31v.5 the two editors differ on the preceding vowel. These modern reader judgments give no direct access to how a 15th-century scribe divided the text.','note')
links([('Primary dataset','https://github.com/voynichtalk/spaces/tree/895307e3c8d5fbb5ccb3fe18e0bfc1f73174afbf/results'),
       ('Matched locations and original picture links',REPO+'text-analysis/boundaries/reader-spaces/README.md')])

heading('Direct measurement on six odd-quire faces','What the ink permits us to test')
paragraph('Two AI visual readers independently traced all visible spaces along 12 complete manuscript lines. The anonymous strips showed no proposed positions or word counts. The first reviewer had seen page metadata and counts during setup. The second reviewer worked without them. Each reader estimated the flanking ink. We then checked the word ordinal from a line margin and measured the blank interval in the native scan’s writing band.')
plate=ROOT/'text-analysis/boundaries/ink-width/line-audit.png'
iw,ih=ImageReader(str(plate)).getSize()
scale=min((WIDTH-10)/iw,205/ih)
story.extend([Image(str(plate),width=iw*scale,height=ih*scale),Spacer(1,4)])
paragraph('Direct scan audit. Full masked line strips, both readers’ original judgments, thresholds and exclusions can be reviewed in the accompanying evidence.','note')
paragraph('The sample covered six faces, three attributed scribal hands and four illustration sections. Of 103 prospective boundaries, 101 were ordinary clean junctions. Fifty-four survived visual and pixel review, on eight lines. Both readers sometimes saw a different word count from the transcription. Forty-six accepted sites were on the four faces reserved for validation.')
paragraph('Measuring in units of local line spacing','h')
paragraph('All six images were 1,536 pixels high. We divided each blank width by the local distance between writing rows. The median was 0.529 line pitches. Across 54 accepted slots, none was a quarter pitch or narrower, 23 measured between a quarter and half a pitch, and 31 were wider than half a pitch. The direct data do not meet the prespecified minimum of 100 pairs in any size group for estimating the full word-edge association.')
paragraph('A follow-up using all 54 widths together gave a within-line slope of −0.277 bits of pair score per line pitch in the manuscript and −0.288 in the generator. The difference was +0.010, with a six-face interval of −0.567 to +0.900. This exploratory result accommodates a substantial difference in either direction.')
paragraph('The new ink sample therefore leaves the generator’s wide-gap error unresolved on direct measurements. The rectangle study is much larger. The human survey holds letter shapes constant but includes no case in the original wide rectangle bin. These constraints point to the next collection: score ordinary spaces on many more complete lines, including small gaps where readers initially disagree.','note')
links([('Scan audit and reproduction',REPO+'text-analysis/boundaries/ink-width/README.md'),
       ('Slot-by-slot model comparison',REPO+'text-analysis/boundaries/width-model/README.md'),
       ('Research handoff',REPO+'research/SPACING.md')])

heading('Within one writing line','What survives when the line is held fixed?')
paragraph('We chose the two most differently spaced ordinary junctions on each eligible odd-quire line, requiring that they share no word. We then asked whether endings and openings that go together disproportionately often in the even quires occur at the tighter position. The sign-pair score was learned without any gap-width information.')
table([['Selection','Lines','Tight minus wide, bits','95% quire interval'],
       ['Takahashi, whole line','1,892','+0.193','+0.110 to +0.243'],
       ['Zandbergen–Landini','1,650','+0.174','+0.059 to +0.236'],
       ['IT, same half and internal','1,047','+0.226','+0.154 to +0.266'],
       ['ZL, same half and internal','825','+0.193','+0.099 to +0.227']],[156,53,147,WIDTH-356])
paragraph('The same-half test also omits the two outer junctions. The tight position had the higher average learned score in all nine represented quires in both editions under this restriction. Both editions use the same handwriting and the same editorial rectangles.')
paragraph('Why one favourite pair can mislead','h')
paragraph('In Takahashi, y followed by q was actually less frequent at the tightest position (7.40%) than the widest (10.62%). Both constituent signs were individually scarcer at the tight position. Relative to those marginal counts, their tight-position association was stronger. Testing all signs and reporting the marginal frequencies changes the interpretation of a single example.')
paragraph('The simulation’s excess at wide gaps','h')
paragraph('The original generator produced 0.128–0.131 bits of dependence across the widest rectangle gaps, compared with 0.050–0.055 observed in the historical odd quires. The historical even quires used for training were similarly weak. A control that scrambled only the wide training pairs still produced about 0.072–0.075 bits, compatible with effects from the sample and the model’s use of other widths when local evidence is sparse.')
paragraph('Giving the model a chance to ignore the preceding sign, with weights fitted only on the even quires, reduced the wide prediction to about 0.032–0.035 bits. It also weakened the prediction at close spaces too much. The models share a known page layout. Their width inputs come from editorial boxes.','note')
links([('Matched lines and controls',REPO+'text-analysis/boundaries/line-width/README.md'),('Model comparison',REPO+'text-analysis/boundaries/width-model/README.md')])

heading('Specifically testing for a message','Word order and the modern message')
paragraph('The modern Voynichizer test manuscript gave us an unusually strong control. Its creator released the book, its intended plaintext and the decoder. We changed the order of its words and attempted to recover exactly the same message with the published key.')
table([['Intervention on the modern book','Exact 608-byte read-backs'],['Original file','1 / 1'],
       ['Shuffle words within each page','3 / 3'],['Exchange two words between pages','3 / 3'],
       ['Shuffle words across the entire book','0 / 3']],[310,WIDTH-310])
paragraph('Within-page shuffling moved over 34,500 of the 34,974 word positions in each run. The ending-to-opening association fell from 0.1891 bits to within 0.0007 bits of zero. Every within-page shuffle recovered all 608 original bytes. The whole-book shuffles preserved the overall vocabulary, word counts and original line lengths, but changed every page’s inventory. The decoder rejected each one.')
paragraph('This locates a distinction inside a known system. In this modern example the pattern of immediate neighbours can disappear while the message survives. It does not identify an encoding method for the historical manuscript.')
paragraph('Predicting a possible spelling','h')
paragraph('A separate test learned to recombine training spellings at a shared written sign. Per 500 proposals, 57–60 distinct spellings appeared among the genuinely unseen forms on odd quires, compared with 37–39 under a control that relaxed the shared-sign rule. Among proposed novel forms, exact matches to the historical slot averaged under one tenth of a match per simulated manuscript. Recognizing which words could exist is a much easier task than predicting which word a particular passage should contain.')
paragraph('An illustration test provided a counterexample. The spelling otaldy occurs beside a plant part on f101v.2 and beside a vessel on f88r.12 in both editions. A dictionary learned from captions in quire 19 made only six predictions on 70 quire 15 captions in ZL and got four right. Both vessel captions it classified were assigned to the plant-part group.','note')
links([('Decoder interventions',REPO+'text-analysis/boundaries/message-controls/README.md'),('Spelling predictions',REPO+'text-analysis/boundaries/productivity/README.md'),
       ('Caption cross-check',REPO+'text-analysis/corpus/mixed-quire/README.md')])

doc=SimpleDocTemplate(str(BUILD/'spacing-study.pdf'),pagesize=A4,rightMargin=44,leftMargin=44,
                      topMargin=31,bottomMargin=48,title='Spacing and word order in the Voynich Manuscript')
doc.build(story,onFirstPage=footer,onLaterPages=footer)
