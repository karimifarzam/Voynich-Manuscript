"""Build the visual field guide from registered scans, historical images and research tables."""
import csv
import io
import math
from xml.sax.saxutils import escape

import pymupdf
from PIL import Image
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph

from paths import BUILD, FONT_DIR, ROOT, SCAN

W, H = 900, 620
M = 41
INK, GREEN, PALE = '#19382F', '#245644', '#E7EFE3'
PAPER, SAND, RULE = '#FAF8F1', '#EEE9DA', '#C6CFC1'
MUTED, RUST, WHITE = '#42584D', '#964421', '#FFFFFF'
REPO = 'https://github.com/karimifarzam/Voynich-Manuscript/blob/main/'
Y = 'https://collections.library.yale.edu/catalog/2002046'
VS = ROOT/'research/visual-sources'

for name, file in [('Body','DejaVuSans'),('Bold','DejaVuSans-Bold'),
                   ('Serif','DejaVuSerif'),('Mono','DejaVuSansMono')]:
    pdfmetrics.registerFont(TTFont(name,str(FONT_DIR/(file+'.ttf'))))


def data(file):
    with (ROOT/file).open(newline='',encoding='utf-8') as stream:
        return list(csv.DictReader(stream))


def read_image(path):
    with Image.open(path) as im:
        return im.convert('RGB')


class FieldGuide:
    def __init__(self):
        self.c=Canvas(str(BUILD/'visual-guide.pdf'),pagesize=(W,H),pageCompression=1,invariant=True)
        self.c.setTitle('The Voynich Manuscript | A visual field guide')
        self.c.setAuthor('Voynich Manuscript research notebook')
        self.doc=pymupdf.open(SCAN)
        self.number=0
        self.position_map={int(r['pdf_page']):r for r in data('scan-register.csv')}

    def rect(self,x,y,w,h,color):
        self.c.setFillColor(colors.HexColor(color))
        self.c.rect(x,H-y-h,w,h,fill=1,stroke=0)

    def rule(self,x1,y1,x2,y2,color=RULE,width=1):
        self.c.setLineWidth(width)
        self.c.setStrokeColor(colors.HexColor(color))
        self.c.line(x1,H-y1,x2,H-y2)

    def text(self,x,y,value,size=12,font='Body',color=INK):
        self.c.setFillColor(colors.HexColor(color))
        self.c.setFont(font,size)
        self.c.drawString(x,H-y-size,value)

    def body(self,x,y,w,value,size=13,leading=None,color=INK,font='Body',limit=None):
        style=ParagraphStyle('p',fontName=font,fontSize=size,leading=leading or size*1.45,
                             textColor=colors.HexColor(color),splitLongWords=False)
        p=Paragraph(escape(value),style)
        _,h=p.wrap(w,1000)
        if limit and h>limit: raise ValueError(f'Page {self.number}: {value[:30]} {h} > {limit}')
        p.drawOn(self.c,x,H-y-h)
        return y+h

    def link(self,x,y,label,target,internal=False,color=GREEN,size=10):
        self.text(x,y,label,size,'Bold',color)
        w=pdfmetrics.stringWidth(label,'Bold',size)
        self.rule(x,y+size+2,x+w,y+size+2,color,.5)
        box=(x,H-y-size-5,x+w,H-y+2)
        if internal:self.c.linkRect('',target,box,relative=0,thickness=0)
        else:self.c.linkURL(target,box,relative=0,thickness=0)
        return x+w

    def image(self,im,x,y,w,h,mode='fit',back=SAND):
        self.rect(x,y,w,h,back)
        if not isinstance(im,Image.Image):im=read_image(im)
        if mode=='fill':
            if im.width/im.height>w/h:
                iw=im.height*w/h; off=(im.width-iw)/2;im=im.crop((off,0,off+iw,im.height))
            else:
                ih=im.width*h/w;off=(im.height-ih)/2;im=im.crop((0,off,im.width,off+ih))
        factor=min(w/im.width,h/im.height)
        dw,dh=im.width*factor,im.height*factor
        im=im.copy()
        im.thumbnail((max(2,round(dw*2.4)),max(2,round(dh*2.4))),Image.Resampling.LANCZOS)
        bb=io.BytesIO();im.convert('RGB').save(bb,'JPEG',quality=91)
        self.c.drawImage(ImageReader(io.BytesIO(bb.getvalue())),x+(w-dw)/2,H-y-(h+dh)/2,dw,dh)

    def scan(self,n,crop=None):
        page=self.doc[n-1]
        im=Image.open(io.BytesIO(self.doc.extract_image(page.get_images()[0][0])['image'])).convert('RGB')
        if crop: im=im.crop(tuple(round(v*(im.width if i%2==0 else im.height)) for i,v in enumerate(crop)))
        return im

    def start(self,key,section,title,sub=None):
        if self.number:self.c.showPage()
        self.number+=1
        self.c.bookmarkPage(key)
        self.c.addOutlineEntry(title,key,0,False)
        self.rect(0,0,W,H,PAPER)
        if key=='cover':return
        self.text(M,24,section.upper(),9,'Bold',GREEN)
        self.text(M,44,title,31,'Serif')
        if sub:self.body(M,90,816,sub,12.1,16.4,MUTED,limit=34)

    def footer(self,refs=()):
        self.rule(M,569,859,569)
        x=M
        for name,url in refs:
            x=self.link(x,582,name,url,size=9)+17
        self.link(728,582,'Guide map','route',True,size=9)
        self.text(827,580,f'{self.number:02d}',12,'Mono',MUTED)

    def specimen(self,x,y,w,h,im,caption,mode='fit'):
        self.image(im,x,y,w,h,mode)
        self.body(x,y+h+7,w,caption,10.4,14,MUTED,limit=42)

    def two_notes(self,top,left,right):
        for x,(head,body) in [(M,left),(463,right)]:
            self.rule(x,top,x+395,top,GREEN,1.25)
            self.text(x,top+9,head,15,'Serif',GREEN)
            self.body(x,top+35,390,body,12.5,17.7,limit=90)

    def finish(self):
        self.c.showPage()
        self.c.save()
        self.doc.close()


g=FieldGuide()
g.start('cover','Beinecke MS 408','The Voynich Manuscript')
g.rect(0,0,495,H,GREEN)
g.image(g.scan(66,(.12,.015,.99,.965)),495,0,405,H,'fill')
g.text(39,40,'BEINECKE MS 408    /    RESEARCH NOTEBOOK',10,'Bold','#DCE8D5')
g.text(35,130,'The Voynich',47,'Serif',WHITE)
g.text(35,190,'Manuscript',47,'Serif',WHITE)
g.text(40,274,'A visual field guide',23,'Body','#E7EBCF')
g.body(41,332,382,'Follow a mark from the scan to a test. See where the writing behaves predictably, where a proposed reading fails, and which other medieval images make useful comparisons.',15,23,WHITE,limit=119)
g.link(41,487,'Explore the investigation','route',True,'#EFF1CE',13)
g.link(41,522,'View the historical plate index','ledger',True,'#EFF1CE',10)
g.text(41,568,'1 DECEMBER 2026',9,'Bold','#DCE8D5')
g.text(41,587,'At right   •   Yale, MS 408, f33v, detail',9,'Body','#DCE8D5')

g.start('atlas','The object','Six ways the pages are organized',
        'These section names describe what can be seen. They are editorial aids to navigation. The writing supplies no verified titles.')
atlas=[
 (28,(.31,.708,.968,.984),'Herbal  ·  f14v','The lower stem ends in a red, cross-shaped root.'),
 (134,(.47,.375,.76,.520),'Zodiac  ·  f73v','A human crossbowman stands at the centre of the wheel.'),
 (141,(.40,.33,.82,.53),'Bathing  ·  f78r','Figures cluster inside green enclosures.'),
 (124,(.060,.08,.424,.92),'Cosmological  ·  f68v3','Writing and stars wind around a divided centre.'),
 (161,(.045,.265,.79,.545),'Pharmaceutical  ·  f88r','Containers and plant parts appear in rows.'),
 (183,(.023,.18,.78,.44),'Starred paragraphs  ·  f103r','Marks in the margin pick out blocks of text.')]
for i,(pg,box,title,cap) in enumerate(atlas):
    x=M+i%3*277;y=132+i//3*211
    g.image(g.scan(pg,box),x,y,263,128,'fill')
    g.text(x,y+136,title,13,'Bold')
    g.body(x,y+158,262,cap,11.4,15,MUTED,limit=33)
g.footer([('All 209 scans and their folio names',REPO+'scan-register.csv'),('Illustrated folio atlas',REPO+'folio-atlas.pdf'),('Yale catalogue',Y)])

g.start('history','Material and custody','What can be dated, and what can be traced',
        'The parchment provides an early date. Names and letters begin the documented trail around two centuries later.')
g.image(g.scan(3,(.06,.09,.88,.85)),M,136,242,297,'fill')
g.body(M,445,245,'The opening leaf, f1r. Multispectral imaging also reveals an early ownership inscription on this page.',11.4,16,MUTED,limit=72)
events=[
 ('1404–1438','The tested parchment','Four sampled leaves combined give a 95.4% calibrated interval. Ink application and place of writing remain undated by this test.'),
 ('1608–1622','A name on the manuscript','The ownership mark of Jacobus de Tepenec ties the book to his Prague circle. The bounds come from his title and death.'),
 ('1639','A dated letter from Prague','Georg Baresch described a book with unknown writing to Athanasius Kircher. This is firmer evidence than the later account of Rudolf II buying it.'),
 ('1665 or 1666','Marci sends the book to Kircher','The covering letter survives; the final year digit is disputed. The Rudolf purchase and Roger Bacon attribution were reported to Marci.'),
 ('1912 → 1969','The modern custody trail','Wilfrid Voynich acquired the book from the Jesuits. H. P. Kraus later donated it to Yale’s Beinecke Library in 1969.')]
for i,(date,head,body) in enumerate(events):
    y=132+i*85
    g.rule(309,y,859,y)
    g.text(309,y+8,date,12,'Bold',RUST)
    g.text(431,y+6,head,15,'Serif')
    g.body(431,y+29,428,body,11.4,15,limit=48)
g.footer([('Radiocarbon laboratory letter','https://voynich.net/files/Voynich%20Radiocarbon%20Report/Voynich%20Results%20Letter.pdf'),('Marci’s letter at Yale','https://collections.library.yale.edu/catalog/2041454'),('Ownership inscription','https://www.voynich.nu/extra/sinapius_books.html')])

g.start('route','Research progress','How the investigation moved from images to tests',
        'Click a stage to see its evidence. A “hand” is a proposed scribe; a quire is a gathering of folded sheets.')
stages=[
 ('01','Index the object','209 scan images were crosswalked to folios and panels. Foldouts can put several panels on a single scan.','atlas','Object atlas'),
 ('02','Read marks consistently','Two EVA transcriptions record alternative editorial judgments. Davis distinguishes five scribal hands on palaeographic grounds.','line','Read a line'),
 ('03','Challenge a reading','Plant labels, rings and calendar names were tested against other labels or shuffled assignments. Some enticing resemblances failed.','mechanisms','Text and tests'),
 ('04','Withhold manuscript pages','Models fit on even-numbered quires generate or score odd-quire text. Artificial books with known messages provide a control.','transfer','Held-out predictions'),
 ('05','Return to the strokes','An earlier study lost the closest gap group. Readers now mark stroke endpoints even when they disagree about a word break.','strokes','New ink study'),
 ('06','Check dated analogues','Compare named motifs and glyphs with original folios, catalogue dates and controls. Require a transferable rule before assigning a meaning.','plants','Historical plates')]
for i,(n,head,body,key,go) in enumerate(stages):
    x=M+(i%2)*420;y=138+(i//2)*137
    g.rule(x,y,x+396,y,GREEN,1.15)
    g.text(x,y+9,n,13,'Mono',RUST)
    g.text(x+36,y+6,head,17,'Serif')
    g.body(x+36,y+34,355,body,12,16.6,limit=65)
    g.link(x+36,y+100,go,key,True,size=10)
g.footer([('Full research handoff',REPO+'research/HANDOFF.md'),('Davis on scribal hands','https://repository.upenn.edu/items/5db6a3b2-e18d-4cf7-bfd4-ba8c0c347597')])

g.start('line','Internal evidence  /  scribal marks','How to read one line without guessing its language',
        'Yale f33r, second paragraph line, first four words in Takahashi’s transcription. The marks above the labels are the original ink.')
im=g.scan(65); crop=(115,160,451,195)
g.image(im.crop(crop),M,162,818,85,'fill')
ends=[115,214.157,292.791,362.868,451]
for ix,word in enumerate(['ytchedy','qokar','cheky','okaldy']):
    x=M+(ends[ix]-115)/336*818
    x2=M+(ends[ix+1]-115)/336*818
    g.rule(x+2,253,x2-2,253,GREEN,1.4)
    g.text((x+x2)/2-pdfmetrics.stringWidth(word,'Mono',16)/2,261,word,16,'Mono')
g.text(M,308,'At the first break',17,'Serif',GREEN)
g.body(M,339,389,'The first group ends with the mark written y in EVA; the next begins with q. Here the measured blank interval was 12 native scan pixels. EVA letters are working names for written shapes. Their sound values are unknown.',13,19,limit=115)
g.text(465,308,'Across the manuscript',17,'Serif',GREEN)
g.body(465,339,377,'The distribution of a following opening changes with the previous ending across ordinary spaces. Across line breaks the measured association falls near zero. Two editors can read the same physical gap differently.',13,19,limit=115)
g.rect(M,488,818,57,PALE)
g.body(55,501,789,'Check the spacing as well as the letters. At the next two breaks on this same line the measured gaps are 8 and 21 pixels.',12,17,limit=36)
g.footer([('Open f33r at Yale',g.position_map[65]['yale_image_record']),('Exact line measurements',REPO+'boundaries/ink-width/widths.csv'),('Across-line comparison',REPO+'boundaries/published-generator-notes.md')])

g.start('mechanisms','Internal evidence  /  meaning and order','What survives a deliberate change of word order?',
        'A modern Voynich-like book provides something the historical manuscript cannot yet supply: a known message, a key and a decoder.')
for i,(a,b,c) in enumerate([('Original modern book','0.1891 bits','608 bytes recovered'),('Within each page','≈ 0 bits','608 bytes each time'),('Across all pages','Page counts changed','0 of 3 recovered')]):
    x=M+i*275
    g.rect(x,139,261,116,PALE if i<2 else SAND);g.text(x+14,153,a,14,'Bold')
    g.text(x+14,184,b,18,'Serif',GREEN);g.text(x+14,220,c,11.5,'Body')
g.body(M,273,815,'Within-page shuffles changed more than 34,500 positions per run. The measured association between adjacent word edges vanished, while all three files still decoded exactly. This establishes a property of the modern system. The historical message, if any, remains unread.',13,18.5,limit=65)
g.two_notes(365,('Spelling can transfer','Joining two training spellings at a shared sign predicted 57–60 real unseen forms per 500 proposals, versus 37–39 for a matched control. One success, qoly, appears seven times in held-out paragraphs. Exact placement remained near chance.'),('A caption can change company','Both transcriptions put otaldy beside a plant fragment on f101v.2 and a vessel on f88r.12. A dictionary trained on quire 19 called all six familiar captions in quire 15 “fragment” and got four right. The pictures alone cannot supply that word’s meaning.'))
g.footer([('Known-message intervention',REPO+'boundaries/message-controls/README.md'),('New word forms',REPO+'boundaries/productivity/README.md'),('Caption counterexample',REPO+'corpus/mixed-quire/README.md')])

g.start('strokes','Handoff result  /  direct measurement','Where readers disagree, measure the strokes',
        'Six lines on six leaves held the same sequence of glyphs in both editions even where the editors divided the sequence differently.')
g.specimen(M,137,420,243,ROOT/'boundaries/stroke-endpoints/examples.png',
           'Selected masked crops from the new experiment. Marks indicate the interval under inspection. See the plate link for larger examples.')
g.text(488,133,'Median width at the target cut',16,'Serif',GREEN)
g.body(488,159,356,'In units of the distance between nearby writing rows. Counts show how many targets met the two-reader rule.',11.4,16,MUTED)
groups={row['scope']:row for row in data('boundaries/stroke-endpoints/coverage.csv')}
for i,(name,key) in enumerate([('Inside a word in both editions','internal_control'),('Editions disagree','disputed'),('Ordinary space in both editions','agreed_space')]):
    row=groups[key]; val=float(row['median_pitches']); y=213+i*56
    g.text(488,y,name,11,'Bold')
    g.rect(488,y+23,222,8,SAND);g.rect(488,y+23,222*val/.65,8,GREEN if i!=1 else RUST)
    g.text(724,y+14,f"{val:.3f}   ({row['accepted']}/{row['presented']})",11,'Mono')
g.two_notes(427,('What changed','Two AI readers could place endpoints at 49 of 58 presented sites, including 12 of 14 disputed cuts. Five of those 12 measured at most a quarter line pitch. The earlier audit had retained no gaps this small.'),('What is still open','Each measurable disputed cut was narrower than its nearest agreed space on that line. Some controls were reused and their edge shapes differed. Visible white space alone cannot determine the historical word division.'))
g.footer([('Examples at full resolution',REPO+'boundaries/stroke-endpoints/examples.png'),('Every candidate and exclusion',REPO+'boundaries/stroke-endpoints/README.md')])

g.start('transfer','Handoff results  /  held-out writing','Two predictions that the odd quires could challenge',
        'Training on even-numbered gatherings fixed the model and the candidate spelling before scoring the odd gatherings. Earlier work had already examined the corpus.')
g.image(ROOT/'boundaries/shape-transfer/f1r-example.png',M,140,413,190)
g.body(M,345,410,'On f1r.1 both right-hand words start with EVA sh. The later gap is 3 rectangle pixels smaller. A model using separate ending and opening effects predicted −3.02. The model with a distinct term for each pair predicted −2.33.',12.5,18,limit=100)
g.text(477,140,'Can a whole spelling predict placement?',16,'Serif',GREEN)
g.text(477,179,'dain',37,'Mono',RUST)
g.body(477,238,369,'The training rule selected dain as a candidate paragraph opener. On the test pages all 20 line-initial examples in IT and all 23 in ZL began continuation lines. One is f1r.14.',13,19,limit=118)
g.body(477,361,369,'Other d-initial words did begin paragraphs, but on different panels. No panel supplied the comparison needed to measure a preference beyond the opening glyph.',12.5,18,limit=94)
g.rect(M,475,818,70,PALE)
g.body(56,487,785,'Across 1,705 IT and 1,430 ZL lines, adding pair-specific spacing improved average prediction error by only about 0.05 rectangle pixels. Seven of nine quires improved in both editions; intervals across quires include zero.',12.7,18,limit=53)
g.footer([('Shape model and held-out lines',REPO+'boundaries/shape-transfer/README.md'),('All dain occurrences and controls',REPO+'boundaries/placement-transfer/README.md')])

g.start('plants','Historical comparison  /  illustrated herbals','A violet in Padua and a violet-like Voynich plant',
        'The Carrara Herbal gives an independently readable plant heading and a dated northern Italian example of depicting a whole plant.')
vplant=read_image(VS/'herbal/voynich-ms408-f9v.jpg')
g.image(vplant,M,132,133,243)
g.image(vplant.crop((5,5,450,390)),M+138,132,258,243,'fill')
g.body(M,382,396,'Voynich f9v. Whole plant at left; flower heads and branched upper stem enlarged at right.',10.4,14,MUTED)
g.specimen(463,132,396,243,VS/'herbal/carrara-egerton-2020-f94r.jpg','Carrara Herbal, British Library, Egerton MS 2020, f94r. Padua, c. 1390–1404. BL image, CC0.')
g.two_notes(429,('Look at the stalks','Both plants lift blue-violet flower heads on slender stalks and expose the roots. The Padua plant has four flowers, broad heart-shaped leaves and stalks that rise from a basal crown.'),('What the name can establish','The Carrara rubric reads De la viola. The Voynich plant branches and its leaves have a different outline. Its species, the words on f9v and a connection to a Paduan workshop remain unresolved.'))
g.footer([('British Library catalogue','https://searcharchives.bl.uk/catalog/032-001982947'),('Yale f9v',Y+'?child_oid=1006093'),('Images, bounds and credits',REPO+'research/visual-sources/herbal/README.md')])

g.start('baths','Historical comparison  /  bathing scenes','Similar bathers, different waterworks',
        'Peter of Eboli’s Latin poem describes named baths around Pozzuoli and Baia. A southern Italian copy preserves a striking earlier visual comparison.')
g.image(g.scan(141,(.405,.10,.82,.93)),M,132,134,246)
g.image(g.scan(141,(.415,.325,.827,.535)),M+139,132,257,246)
g.body(M,386,396,'Voynich f78r. The full chain at left; bathers in the upper enclosure enlarged at right.',10.4,14,MUTED)
g.specimen(463,132,396,246,VS/'baths/angelica-1474-f4r.jpg','De balneis Puteolanis, Biblioteca Angelica, MS 1474, f4r. Southern Italy, 13th century. Faithful reproduction, PD-Art.')
g.two_notes(432,('Compare the enclosures','In both scenes the water obscures the bathers’ lower bodies. Rome has a polygonal, brick-patterned wall below three peaks and a figure with bellows. The Voynich has rounded basins linked by a winding line.'),('A warning supplied by the original book','The Roman illustration is identified as the Sulphatara, yet the facing Latin rubric reads Foris Cripte, another bath. The copy has disturbed leaf order. Even a readable neighboring title can mislead.'))
g.footer([('Biblioteca Angelica','https://bibliotecaangelica.cultura.gov.it/en/de-balneis-puteolanis/'),('Codex 4D study','https://doi.org/10.3390/heritage7060131'),('Original opening and credits',REPO+'research/visual-sources/baths/README.md')])

g.start('zodiac','Historical comparison  /  calendar art','Recognizing Gemini in a ring of unread labels',
        'Look first at the paired bodies and garments. The Getty calendar independently identifies the motif with a Latin caption.')
g.specimen(M,132,396,236,VS/'zodiac/voynich-gemini.jpg','Voynich f72r2, detail of the central pair. Their outstretched hands meet across a gap.')
g.specimen(463,132,396,236,VS/'zodiac/bologna-gemini.jpg','Getty Ms. 34, f3r, Bologna, about 1389–1400. Sol in geminis means “the Sun in Gemini.” Getty Open Content, CC0.')
g.two_notes(427,('The match and the difference','A short pale-green garment occupies the left in both scenes, a longer bluish garment the right. In the Bologna missal the two figures embrace cheek to cheek. The Voynich pair stands apart.'),('A second sign has a dated parallel','On f73v the human archer carries a crossbow pointing left. In St. Gallen, Cod. Sang. 827, p. 18 (Lake Constance, 1425–1428), the labeled Sagittarius aims right. The pictures help identify the signs; their captions do not give a Voynich alphabet.'))
g.footer([('Getty calendar','https://www.getty.edu/art/collection/object/105T1H'),('St. Gallen p. 18','https://www.e-codices.ch/en/csg/0827/18'),('Both Voynich details and credits',REPO+'research/visual-sources/zodiac/README.md')])

g.start('glyphs','Historical comparison  /  scribal signs','One double loop, three different contexts',
        'A visual similarity is a starting point for comparing how a sign functions. Here the two readable sources already give it different jobs.')
script_rows=[
 ('penn-1r','Arithmetic','Spain, first half of the 1300s.','LJS 462, f1r. The mark occupies the position of 8 in a descending numeral sequence.'),
 ('mantua-key','Diplomatic cipher','Mantua, 1401.','A sign listed under o is a cipher alternative. Shown here in Meister’s 1902 edition; the original has a flatter upper lobe.'),
 ('voynich-75r','Undeciphered writing','Beinecke MS 408, f75r.2.','Both editions call the first group dain. The sign conventionally called EVA d is its opening mark. Its sound and value remain unknown.')]
sr={r['id']:r for r in data('research/visual-sources/script/sources.csv')}
for i,(key,head,where,description) in enumerate(script_rows):
    y=137+i*125
    src=read_image(VS/'script'/f'{key}.png')
    g.rule(M,y-4,859,y-4)
    g.text(M,y+6,head,15,'Serif',GREEN)
    g.body(M,y+32,202,where,11.5,15.6,MUTED)
    row=sr[key]
    def coords(s):return list(map(int,s.split()))
    ctx=coords(row['context_ltrb']); glyph=coords(row['glyph_ltrb'])
    # The context PNGs preserve the unscaled source crop.
    glyph_box=tuple(v-ctx[j%2] for j,v in enumerate(glyph))
    g.image(src.crop(glyph_box),251,y+4,74,74)
    g.image(src,336,y+4,181,74)
    g.body(538,y+8,315,description,12.5,18,limit=98)
g.body(M,518,815,'Left image in each row: enlarged mark. To its right: surrounding notation. The source notes link the Mantuan archival photograph, which distinguishes the handwritten cipher sign from the later printed rendering.',11.3,15.8,MUTED,limit=40)
g.footer([('Penn arithmetic manuscript','https://openn.library.upenn.edu/Data/0001/html/ljs462.html'),('Archive photo of the 1401 key','https://doi.org/10.36158/97912566910677'),('Source images and crop coordinates',REPO+'research/visual-sources/script/README.md')])

g.start('cosmos','Historical comparison  /  cosmological diagrams','A divided centre, a field of stars and a cloud border',
        'The comparison survives checking the original images. The folio number in an influential account does not.')
g.specimen(M,131,396,239,g.scan(124,(.068,.100,.438,.84)),'Voynich f68v3, left panel of the foldout. Curving arms carry text away from the central star band.')
g.rect(463,131,396,239,'#E8EFEA')
cx,cy=610,250
def disc(x,y,r,fill,stroke=None):
    g.c.setFillColor(colors.HexColor(fill));g.c.setStrokeColor(colors.HexColor(stroke or fill))
    g.c.circle(x,H-y,r,stroke=bool(stroke),fill=1)
disc(cx,cy,107,'#D3DDE0')
disc(cx,cy,94,'#38576B')
for j in range(44):
    a=2*math.pi*j/44
    px,py=cx+100*math.cos(a),cy+100*math.sin(a)
    disc(px,py,7.2,'#E8EFEA','#607E8A')
for n in range(17):
    a=2*math.pi*n/17;px=cx+77*math.cos(a);py=cy+77*math.sin(a)
    for off in (0,math.pi/3,2*math.pi/3):
        g.rule(px-4*math.cos(off),py-4*math.sin(off),px+4*math.cos(off),py+4*math.sin(off),'#F5E8AB',.9)
disc(cx,cy,46,'#C4C398','#E8EFEA')
g.rule(cx-45,cy+1,cx+45,cy+1,'#466655',2);g.rule(cx,cy+1,cx,cy-45,'#466655',2)
for yy in (14,22,30):
    side=math.sqrt(45**2-yy**2)-3
    g.rule(cx-side,cy+yy,cx+side,cy+yy,'#668CA0',2)
for ty,tx,lab in [(174,cx+76,'Cloud border'),(228,cx+65,'Stars'),(295,cx+39,'Partition')]:
    g.rule(tx,ty,742,ty,'#647977',.8);g.text(746,ty-8,lab,9,'Bold',GREEN)
g.body(463,378,396,'Analytical diagram of BnF Français 565, f23r, Paris, c. 1410. The BnF link opens the painting.',10.4,14,MUTED,limit=43)
g.two_notes(430,('How the comparison works','In the Paris miniature, water and land occupy a three-part globe. Stars and a painted cloud band surround it. The Voynich shares the organization but fills its centre and outer region differently. A shared diagram convention is plausible.'),('Why the source had to be checked','A 2017 discussion credits Ellie Velinska’s comparison but points to f1r. That page shows a writer with an armillary sphere. The BnF locates the globe beside the book-presentation scene on f23r. The historical image gives no reading of the Voynich text.'))
g.footer([('Open the original Paris miniature','https://essentiels.bnf.fr/fr/image/9776770d-13e0-48e3-acf4-ab79e4841932-monde-aristote'),('Check the incorrect 1r reference','https://gallica.bnf.fr/ark:/12148/btv1b8451098g/f9.item'),('Full source audit',REPO+'research/visual-sources/cosmos/README.md')])

g.start('ledger','Evidence and next checks','What another reader can now pick up',
        'The research has narrowed where to look for structure and has produced independently checkable image comparisons. Word meanings remain open.')
ledger=[
 ('Directly observed','Twelve disputed cuts could be measured on six lines.','strokes'),
 ('Transferred with a limit','Previously associated sign pairs prefer tighter positions in a large rectangle study. The follow-up using shared glyphs gave only a small prediction gain.','transfer'),
 ('Prediction failed','The candidate dain began no paragraph in the held-out test. A separate caption dictionary failed to distinguish plant fragments from vessels.','transfer'),
 ('Historical context','Dated counterparts clarify which images can be recognized, and one comparison revealed a wrong folio reference. None establishes a workshop or key.','cosmos')]
for i,(status,summary,target) in enumerate(ledger):
    x=M;y=139+i*86
    g.rule(x,y,539,y)
    g.link(x,y+9,status,target,True,size=12)
    g.body(x,y+33,494,summary,11.8,16.2,limit=50)
g.rect(563,138,296,346,PALE)
g.text(581,154,'Historical plates',19,'Serif',GREEN)
for i,(label,target) in enumerate([('09   Herbal portraits','plants'),('10   Bathing and enclosures','baths'),('11   Calendar figures','zodiac'),('12   Numerals and cipher signs','glyphs'),('13   Cosmological diagrams','cosmos')]):
    g.link(582,204+36*i,label,target,True,size=11.3)
g.body(581,405,254,'Each plate links to the witness, catalogue or full provenance record. The PDF bookmarks follow the same order.',11.5,16.5,MUTED,limit=63)
g.rule(M,493,859,493,GREEN,1.2)
g.body(M,506,815,'Next test: repeat the disputed-cut measurements on newly selected leaves with the same flanking glyphs, including difficult and unlocatable cases. To claim a meaning, specify a reading and its next location before consulting the comparison text.',12.5,18,limit=51)
g.footer([('Protocols and current handoff',REPO+'research/VISUAL-GUIDE.md'),('Reproduce the tables',REPO+'research/REPRODUCING.md'),('All comparison images and credits',REPO+'research/visual-sources/README.md')])
g.finish()

with pymupdf.open(BUILD/'visual-guide.pdf') as built:
    if len(built)!=14 or len(built.get_toc())!=14:
        raise ValueError('The field guide needs one bookmark for each of its 14 pages.')
    plate=built[6].get_pixmap(matrix=pymupdf.Matrix(1.36,1.36),alpha=False)
    Image.frombytes('RGB',(plate.width,plate.height),plate.samples).save(
        BUILD/'visual-guide-preview.jpg',quality=88,optimize=True)
