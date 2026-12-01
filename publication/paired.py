from pathlib import Path
from io import BytesIO
from xml.sax.saxutils import escape
from PIL import Image
import pymupdf as fitz
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
import csv
from paths import ART, BUILD, FONT_DIR, ROOT, SCAN
R = ART
V = ROOT
P = ROOT / 'patterns'
W,H=A4; X=43; CW=W-X*2
for name,f in [('S','DejaVuSans'),('B','DejaVuSans-Bold'),('T','DejaVuSerif'),('M','DejaVuSansMono')]:
 pdfmetrics.registerFont(TTFont(name,str(FONT_DIR / (f + '.ttf'))))
ink='#232F32';green='#245D53';light='#D6DFD9';soft='#566663'
c=canvas.Canvas(str(BUILD/'paired-body.pdf'),pagesize=A4,pageCompression=1)
c.setTitle('Paired readings of the Voynich Manuscript')
folio=fitz.open(SCAN)
register=list(csv.DictReader((V/'scan-register.csv').open())); y=0;pg=0
def rule(yy):
 c.setStrokeColor(HexColor(light));c.setLineWidth(.7);c.line(X,yy,W-X,yy)
def p(txt,xx,top,w=CW,fs=10.2,lead=15.1,font='S',color=ink):
 a=Paragraph(txt,ParagraphStyle('p',fontName=font,fontSize=fs,leading=lead,textColor=HexColor(color),splitLongWords=False))
 _,h=a.wrap(w,900);a.drawOn(c,xx,top-h);return top-h
def body(s):
 global y;y=p(s,X,y)-9
def section(s):
 global y;y=p(escape(s),X,y,fs=12.5,lead=17,font='B',color=green)-4
def links(*pairs):
 global y
 line='  ·  '.join('<a href="'+escape(u, {'"':'&quot;'})+'" color="'+green+'"><u>'+escape(n)+'</u></a>' for n,u in pairs)
 y=p(line,X,y,fs=8.5,lead=12,color=soft)-12
def yale(i):return register[i-1]['yale_image_record']
def mark(title,section):
 global y,pg
 if pg:finish();c.showPage()
 pg+=1;c.bookmarkPage('a'+str(pg));c.addOutlineEntry(title,'a'+str(pg),0)
 p('BEINECKE MS 408   /   '+escape(section.upper()),X,H-34,fs=8.5,lead=12,font='B',color=green)
 y=p(escape(title),X,H-56,fs=23,lead=29,font='T')-11;rule(y);y-=15
def finish():
 assert y>44,(pg,y)
 rule(37);p('Paired readings of the Voynich Manuscript   /   November 30, 2026',X,30,fs=8,lead=10,color=soft)
 c.setFont('S',8);c.drawRightString(W-X,21,str(pg))
def excerpt(s):
 global y
 y=p(s,X+10,y,CW-20,10.0,15,'M',green)-8
def getpic(item,box=None):
 if isinstance(item,int):
  entry=folio[item-1].get_images()[0]
  im=Image.open(BytesIO(folio.extract_image(entry[0])['image']))
 else:im=Image.open(R/item)
 if box:im=im.crop(tuple(int(a*(im.width if i%2==0 else im.height)) for i,a in enumerate(box)))
 im.thumbnail((1300,1100))
 return im
def pics(imgs,height):
 global y
 gap=13;col=(CW-gap*(len(imgs)-1))/len(imgs);cap_h=0
 for j,(item,box,cap) in enumerate(imgs):
  im=getpic(item,box);buf=BytesIO();im.convert('RGB').save(buf,'JPEG',quality=88);buf.seek(0)
  a=min(col/im.width,height/im.height); w=im.width*a;h=im.height*a;xx=X+j*(col+gap)
  c.setFillColor(HexColor('#F1F2EC'));c.rect(xx,y-height,col,height,fill=1,stroke=0)
  c.drawImage(ImageReader(buf),xx+(col-w)/2,y-height+(height-h)/2,width=w,height=h)
  b=p(escape(cap),xx,y-height-4,col,8.1,11,color=soft);cap_h=max(cap_h,y-height-b)
 y-=height+cap_h+13
def record(s,txt):
 section(s);body(txt)
def uq(k):return 'https://voynich.nu/q'+k+'/index.html'
FLORENCE='https://sammlungen.ulb.uni-muenster.de/hd/content/pageview/3076056'
MILAN='https://sammlungen.ulb.uni-muenster.de/hd/content/pageview/3076041'
FONT1='https://codicon.digitale-sammlungen.de/Blatt_bsb00013084,00006.html'
FONT9='https://codicon.digitale-sammlungen.de/Blatt_bsb00013084,00023.html'

mark('What repeats across the manuscript','Findings')
body('Two herbal passages begin with the same three written units. Two plant-fragment pages share the same two captions in reversed order. A seventeen-position sign sequence returns four times within a single ring. These are places where the manuscript itself constrains a reading. Each supports a different claim about what a reader might have been meant to do.')
section('A pair you can read side by side')
excerpt('f15v.12   daiin cthor chol   chor<br/>f19r.10   daiin cthor chol   ykchor chordy')
body('The first line ends its paragraph. The second continues differently. Both pages depict plants, belong to different gatherings, and are assigned to the same hand and Currier A variety. Both transcriptions give this opening even when doubtful word spaces are closed. A reusable descriptive expression fits the two passages. “This plant has …” would be an invented translation. A scribe working from familiar word-forms could produce the same effect.')
pics([(30,None,'f15v, scan 30. The phrase opens the last line of the paragraph.'),(37,None,'f19r, scan 37. The shared opening has a different continuation.')],144)
links(('f15v at Yale',yale(30)),('f19r at Yale',yale(37)),('Transcription catalogue','https://www.voynich.nu/transcr.html'))
section('How to read the evidence')
body('I searched the two published EVA transcriptions separately and compared them with the manuscript scans. EVA is a way to type the shapes. Letters such as o or q in this report carry no presumed sound. A reference such as f19r.10 identifies the tenth transcribed text location on that panel. “Reading” below can mean the role of a passage, a relationship in a picture, or an identification supported by outside evidence. I specify which one each case earns.')
body('Pages 2–5 follow the internal pairs. Pages 6–8 compare the glyphs and pictures against dated regional sources found with Exa. Four final plates locate the plant captions and watercourse joins in the scans. The companion archive contains the exact loci, comparison tables and analysis scripts.')

mark('From one repeated passage to another','Order and reuse')
section('An expression moves from baths to stars')
excerpt('f81v.25  ·  f82r.21  ·  f104v.4  ·  f111v.32<br/>chey qol chedy')
body('These three units recur on four different sheets. The first two pages show figures and pools. The other two contain star-marked entries. Three occurrences, still spanning both sections, survive when doubtful spaces in the first transcription are closed. A reusable expression, grammatical construction or scribal formula is more plausible here than the unique name of a particular bather. A generator favoring certain transitions would also produce reuse.')
section('The longest common passage stays on one sheet')
excerpt('f75v.47   … dar  ol shedy qokedy qokeedy  qotar …<br/>f84r.22   … qokal  ol shedy qokedy qokeedy  qokeedy …')
body('The two leaves are opposite halves of the same sheet in Quire 13. The contexts change and the second passage repeats its last token once more. A shared four-token run is compatible with local reuse during production. In shuffles that kept line vocabularies and endpoints, one or more four-token repeats were common enough that this example alone carries little statistical weight.')
section('The signal is in many short sequences')
body('The search covered all 227 panels, requiring an uninterrupted sequence inside one text location. Both editions agree on 83 distinct three-token sequences recurring at the same corresponding locations on different leaves. Of these, 45 cross gathering boundaries and 43 cross illustration classes. The categories overlap. Neither edition yields a cross-leaf five-token repeat under these rules. Uncertain signs, drawing breaks and line breaks can hide genuine matches.')
body('In the first edition alone, 131 different triples repeat across leaves. Shuffling interior tokens while preserving each line’s vocabulary and end words gave 49.4 on average in 199 runs, with a maximum of 70. The second edition yielded 110 against 46.3 on average, maximum 62. Short ordered reuse exceeds this local baseline. Human language, a cipher of human language, and a consistent text-generating procedure can all constrain order.')
section('A possible opening to follow')
body('The looser template daiin […] chol occurs at line starts on six leaves with five fillings. A control that accounted for selecting the best-looking template reached six leaves in 21 of 199 runs. I would retain the exact herbal pairing on page 1 as evidence and keep the supposed grammatical slot provisional.')
links(('Baths, f81v',yale(148)),('Star entries, f111v',yale(196)),('Longer repeat, f75v',yale(136)),('Longer repeat, f84r',yale(153)))

mark('A small vocabulary beside the roots','Plants and captions')
section('Follow two labels to the next leaf')
excerpt('f88r top row   …  otoky [#4]  otaly [#5]<br/>f99v top row   …  otaly [#99]  …  otoky [#102]')
body('The four captions agree in both editions. Their reversed, nonadjacent arrangement on f99v rules out a simple copying of the first row in order. Under otaly, one drawing shows pale looping roots under a leaf, the other dark roots fanning out from a crown. Under otoky, one form is a broad spindle with short rootlets, the other a faint narrow spindle with cross-bands. A recurring plant part, property or preparation is possible. Shape alone gives no reliable species identification.')
body('Of 129 unambiguous fragment-caption occurrences agreed by both editors, these were the only two panels on different leaves sharing two distinct forms. When the same caption inventory was redistributed while keeping panel sizes fixed, at least one pair shared two forms in 17% of runs. The observed pair is worth studying because the labels and objects can be located. Its uniqueness in this sample would be weak evidence of an intentional cross-reference.')
links(('f88r at Yale',yale(161)),('f99v at Yale',yale(176)),('Quire 15 catalogue',uq('15')),('Quire 19 catalogue',uq('19')))
section('Follow a drawing in the opposite direction')
body('The hooked root on f18v recurs as fragment 212 on f102r2. Its short label koldarod does not recur in the herbal passage. Searching for shared prose instead finds qokol daiin at f18v.7 and f102r2.18 in both editions. The phrase also appears elsewhere, including f104v among the starred entries. Reading it as the specific root’s name would require an explanation for those other locations.')
body('Across nine published drawing matches, the actual paired herbal and pharmaceutical passages had no greater overall vocabulary similarity than matched alternatives. For the seven matches on f102 alone, the average score was 0.0446 against 0.0517 across all 105 matched assignments, with a similar result in the second edition. A paragraph can refer to several drawings, so page-level vocabulary is a coarse test.')
section('A different route to the same caution')
body('One short label, otolor, occurs in two different settings. At f67r2.62 it belongs to a wheel of face-like motifs. At f77v.4 it sits by a channel among figures. A second, okolo, appears on f80r near a figure and on f99r beside fragment 77. Both editions agree on those rare strings. Similar labels may travel between image types. In a controlled scan over all eligible rare label pairs, the number of cross-section repeats fell within the range seen by chance.')
links(('Stolfi’s plant matches','https://www.ic.unicamp.br/~stolfi/EXPORT/projects/voynich/work/projects/voynich/Notes/091/report/report_091.html'),('Wheel, f67r',yale(121)),('Channel, f77v',yale(140)))

mark('Pictures that join, entries that alternate','Pools and stars')
section('On f78v and f81r the picture supplies the verb')
body('Across the fold, two watercourses connect three groups of figures in basins. A minimal English reading is “these basins communicate.” No arrow establishes the direction. Among 90 cross-leaf verso-to-recto comparisons in this gathering, these pages have the closest raw paragraph vocabulary in both editions. Remove the three most frequent words and they drop to 31st and 33rd. Their lines share no complete three-token sequence. The drawing is the stronger link.')
section('A second scene has a more specific textual connection')
excerpt('f76v.35   lchedy qoky saiin<br/>f83r.6    lchedy qoky   …       f83r.20   qoky saiin')
body('A spray spans the tops of f76v and f83r when reunited on their sheet. The two halves of the three-token string appear at separate locations on f83r. In both editions the two shorter pairs occur only on these two pages within Quire 13. This pair also stays near the top for vocabulary similarity after the three most frequent words are removed. Related descriptions of one scene are plausible. The page break still yields no demonstrable continuous sentence.')
links(('f76v',yale(138)),('f83r',yale(151)),('f78v',yale(142)),('f81r',yale(147)),('Published work on folded sheets','https://journals.openedition.org/digitalmedievalist/2331'))
section('The stars behave like a reader’s guide')
pics([(189,(.025,.052,.51,.305),'f106r, detail of the left margin. Compare the colored centers with the unfilled stars.')],66)
body('Of 263 consecutive pairs of clearly classified light-coloured margin stars in Quire 20, 250 switch between a central dot and no dot. Randomizing within each page while keeping its counts gives about 135 expected switches. On f106r, all 14 comparable transitions alternate. A model trained on other sheets to recognize dotted versus plain entries by their internal vocabulary got 158 of 325 within-page comparisons right, close to chance. Alternation could help a reader keep their place or mark successive parts of a pair. A stable division into two vocabulary-defined topics received little support.')
body('Two entries on different sheets start polor sheedy and then take different third words. They are f112v.30 (okeedey) and f115v.29 (qoteedy). It was the only repeated pair in 269 readable two-token paragraph openings in the main edition. A repeated heading is possible in these two instances. Most openings are different and some stars fall inside paragraphs.')
links(('Alternating stars, f106r',yale(189)),('First opening, f112v',yale(198)),('Second opening, f115v',yale(204)))

mark('The signs that return to the same place','Cycles and lists')
pics([(114,(.13,.04,.99,.74),'f57v. Four central figures and concentric bands.'),(98,(.205,.084,.67,.745),'f49v. Detached signs form a column to the left of the prose.')],155)
section('Four groups of seventeen on f57v')
body('The second ring from the outside carries a known fourfold repetition. I aligned its four quarters from the marked starting point. The Zandbergen–Landini edition gives 68 slots. Of 17 positions, 14 have the same printed form in all four passes, even treating an alternative reading as different. One striking alteration lies in slot nine, where both editors record f, f, p, p around the wheel. Takahashi leaves several glyphs unidentified and segments the last differently, but preserves the returning opening and the f-to-p change. This is a period with variation. The page could coordinate a reader’s place or supply an ordered series. It gives no unit for what the seventeen count.')
section('Can that sequence be carried into the margins?')
body('On f49v there is one detached sign for each of 26 lines. In the first edition the six consecutive signs of rows 9–14 recur in rows 16–21. Takahashi gives p, o, unknown, y, e, unknown in both places. The neighboring prose openings differ. I compared this column, the short-sign column on f66r, the markers on f76r and the repeated band on f57v. No pair of lists shares more than two consecutive exact units in the recorded order in either edition. Reusing a method of marking position is plausible. There is no shared three-sign run here from which to read off one alphabet or number series.')
section('The zodiac supplies a different kind of repetition')
body('On f72r2 (Gemini) four adjacent labels run okalar, okal, okaly, okal. Of its 29 labels with two readable initial characters, 24 start ok or ot. On the adjoining Cancer panel only 3 of 30 do so, identically in both editions. Rates in the two panels’ running circular text are more similar. The choice is specific to the short labels. Treating okal as the unique name of a fixed day or clock position would require extra context to explain why it returns.')
links(('f57v',yale(114)),('f49v',yale(98)),('f66r',yale(119)),('f76r',yale(137)),('Gemini and Cancer',yale(130)),('Folio descriptions',uq('08')+'#f57v'))

mark('Testing a period cipher against the text','Milan, Florence and word structure')
body('In the supplied scan of f49v, the second prose line begins with two groups transcribed qokchy and qokchod. Each starts with a pointed, 4-like shape followed by a small circle. EVA writes the pair qo. Fifteenth-century Italian cipher tables contain a remarkably close graphic idea with recoverable assignments.')
pics([(98,(.312,.133,.515,.174),'f49v, line 2. The two word openings are visible after the detached margin sign.'),('1435.jpg',(.173,.677,.479,.729),'Meister, p. 35. The row below Q, Qua and Que gives 4, 4o and the following code.')],72)
section('The same shape already had different values')
body('A key dated June 23, 1435 in Milan, prepared for Uguccione de Abbatia of the Este chancery, gives 4 for Q and 4o for Qua. I checked the table in Aloys Meister’s 1902 edition, p. 35. A separate Ricasoli cipher from Florence, dated 1424, has a 4 with a circle on its right arm as one of two signs for Q. Yale’s microfilm shows the table and the date of the reconstruction, October 1863, made from four cipher letters. These are documentary comparanda. The nineteenth-century reconstruction and Meister’s printed edition are the witnesses inspected.')
links(('1435 table, p. 35',MILAN),('1424 table, p. 50',FLORENCE),('Ricasoli reconstruction, Yale film','https://doi.org/10.60600/YU/XKVOWE/G3YN9O'))
section('How the two recorded values fare in a test')
body('Among 33,941 clear paragraph tokens in Zandbergen–Landini, 5,093 begin qo (15.01%). Takahashi gives 5,189 of 34,411 (15.08%). If qo were the single fixed code for qua and a Voynich space separated ordinary Latin words, its frequency alone would require at least this many qua-initial words. If it stood for q, the analogous requirement applies to all q-initial words.')
body('Leon Battista Alberti’s Latin De pictura (c. 1435) has 14,763 words. Of these, 482 begin qua- (3.26%) and 1,121 begin q- (7.59%, including qua-). An earlier, subject-matched control, Peter of Eboli’s southern Italian bathing poem De balneis Puteolanis, has 32 of 2,551 beginning qua- (1.25%) and 135 beginning q- (5.29%). Voynich’s pool section alone has 1,507 of 6,140 clean tokens beginning qo (24.54%) in the first edition. These two texts make a direct word-preserving transfer a poor fit. They do not give a frequency bound for all possible Latin texts.')
section('What follows for decipherment')
body('The regional tables establish that a scribe in the proposed period could have encountered a 4-plus-circle sign in a real cipher. Their documented values differ even between those two keys. The comparison makes qo worth testing as a unit and weakens the assumption that modern EVA q and o always encode separate sounds. A loan of letter shape cannot recover a key. Alternative segmentation, word padding or a source with an unusually concentrated vocabulary could change the frequency test.')
links(('Manuscript’s opening groups, f49v',yale(98)),('Historical cipher systems in context','https://ojs.ppke.hu/verbum/en/article/download/405/410/609'),('Alberti, Latin text','https://la.wikisource.org/wiki/De_pictura'),('Peter of Eboli, edition','https://doi.org/10.1017/S0362152900013428'))

mark('Which regional parallels earn their place?','Historical comparanda located with Exa')
pics([('sforza.jpg',None,'Sforza Hours, f14v, detail. The raised mark supplies the end of PRIMUS.'),('font9v.jpg',(.095,.075,.930,.25),'Fontana, Cod.icon. 242, f9v. Geometric signs stand above a labyrinth.')],62)
record('An abbreviation with a readable expansion','On f14v of the Sforza Hours, made in Milan around 1490–1494, a scribe placed a raised 9-like curve after PRIM. In the Latin heading it expands to PRIMUS, “first.” More generally, medieval scribes used 9-like signs for initial con-/com- and final -us. Compare the similarly shaped Voynich EVA y. In the main transcription, 13,551 of 15,362 instances of y in words longer than one character are at the end, 1,427 at the beginning and 384 in the interior. A convention favoring endings fits this distribution. The Milanese example is superscript and several decades later, and the same shape had multiple uses. Assigning -us throughout the manuscript would go beyond the evidence.')
links(('Sforza Hours f14v with transcription','https://hmmlschool.org/folio/4/'),('Gottfried and colleagues on scribal signs','https://www.csmc.uni-hamburg.de/publications/mc/files/articles/mc07-gottfried-wegner-spano-lawo.pdf'))
record('A contemporary example of a designed alphabet','Giovanni Fontana’s illustrated book, Munich Cod.icon. 242, is catalogued as Venetian, 1420–1430. On f9v, writing in geometrical signs stands above a drawn labyrinth. The library catalogues a secret alphabet on f1r. This is a period example of an invented writing system alongside technical diagrams. Its circle-and-stroke letters are readable by known correspondences. I found no sequence in these samples licensing direct transfer of those values to Voynichese.')
links(('Fontana’s f9v, the labyrinth',FONT9),('Fontana’s f1r',FONT1))
record('A picture with an independent medieval identification','On p. 18 of St. Gallen, Cod. Sang. 827, made in the Lake Constance region in 1425–1428, a standing human figure aims a crossbow. The Latin beside it begins Sagittarius est signum nonum, “Sagittarius is the ninth sign.” A second example, a Nuremberg medical-astrological handbook dated 1429, places a human crossbowman and two fish in separate roundels beneath Jupiter. Both give a strong regional parallel for the human archer on Voynich f73v. The image identification is better supported than the language, route of transmission or place of manufacture.')
links(('Lake Constance, p. 18','https://e-codices.ch/en/csg/0827/18'),('Nuremberg, f22r','https://dl.atla.com/concern/works/z603r390c?locale=en'),('Nuremberg date and workshop','https://kdih.badw.de/datenbank/handschrift/87/1/13'),('Voynich f73v',yale(134)))
record('Books crossed the very regions being compared','The Historia plantarum, Casanatense MS 459, was made at the Visconti court in Milan around 1395–1400 for Wenceslas IV of Bohemia. It combines plants, other substances and their medical properties in an illustrated reference work. An astronomical anthology, Munich Clm 826, was made in Prague for the same ruler after 1400 and cross-references words and diagrams. These establish regional models for using a book of pictures, and a real route for books and patrons. No person in that chain is thereby linked to MS 408.')
links(('Historia plantarum catalogue','https://www.loc.gov/item/2021667882/'),('Prague astronomical anthology','https://doi.org/10.1086/675418'),('Yale’s MS 408 catalogue','https://collections.library.yale.edu/catalog/2002046'))

mark('A working reading of the book','Interpretation and remaining tests')
section('What messages can be recovered?')
body('There are three scales of answer. The archer can be identified as Sagittarius. The pool diagrams show that separate enclosures are connected, and the repeated stars and ring signs organize a reader’s movement around a page. At the level of the prose, daiin cthor chol and chey qol chedy are reproducible constructions. They show recurrence in a particular order. Their English meanings remain unknown.')
body('My working interpretation is that different parts ask a reader to do different things. They can identify or distinguish entries in an illustrated inventory, track successive positions in ordered series, and connect the elements of a scene across a fold. A medical-astrological reference work could use all three conventions, as contemporary examples show. The tests cannot determine whether the prose contains remedies, literary material, enciphered instructions or generated text.')
section('Which connections are strongest?')
body('A dated picture with an identifying caption makes the Sagittarius parallel unusually secure. A drawn line crossing a physical fold also requires very few assumptions. Two agreed captions attached to individually identifiable fragments make a good starting point for a vocabulary study. An isolated shared word between two visually distant pages is a weaker lead, particularly when whole-manuscript shuffles yield similar coincidences.')
section('The next constraint on each proposed reading')
body('A plant-name key must account for the four objects marked otoky or otaly, the missing verbatim label on the drawn herbal matches, and the use of some apparent names beside different objects. A day-number key must distinguish the two occurrences of okal within the same Gemini ring. A prose key must read both herbal openings and their different continuations using the same rules. A cipher model that borrows the Milanese appearance must also explain the much higher initial qo rate. These four requirements are simultaneous, independent of whether a proposed translation sounds plausible in English.')
section('Scope and source use')
body('The 209-scan facsimile is the primary object. The sequence search spans the full 227-panel transcription. Smaller tests use the pages named for each question. The two transcriptions reflect independent editorial choices about one object. Exa located catalogues, named medieval witnesses, printed cipher tables and published comparisons. Inferences about geography are comparisons with candidate regions. Prague ownership is documented centuries after the parchment was made, and the workshop remains unknown. Sources and specific limitations are linked at the point of use.')
links(('Supplied facsimile','https://dn721207.ca.archive.org/0/items/TheVoynichManuscript/Voynich_Manuscript.pdf'),('Yale catalogue','https://collections.library.yale.edu/catalog/2002046'),('IVTFF transcription definitions','https://www.voynich.nu/software/ivtt/IVTFF_format.pdf'))
finish();c.save()
