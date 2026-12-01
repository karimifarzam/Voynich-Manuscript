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
P = ROOT / 'decipherment'
W,H=A4; X=43; CW=W-X*2
for name,f in [('S','DejaVuSans'),('B','DejaVuSans-Bold'),('T','DejaVuSerif'),('M','DejaVuSansMono')]:
 pdfmetrics.registerFont(TTFont(name,str(FONT_DIR / (f + '.ttf'))))
ink='#232F32';green='#245D53';light='#D6DFD9';soft='#566663'
c=canvas.Canvas(str(BUILD/'decipherment-study.pdf'),pagesize=A4,pageCompression=1)
c.setTitle('Testing readings of the Voynich Manuscript')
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
 rule(37);p('Testing readings of the Voynich Manuscript   /   November 30, 2026',X,30,fs=8,lead=10,color=soft)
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
def table(heads,rows,widths):
 global y
 assert abs(sum(widths)-CW)<0.01
 for i,row in enumerate([heads,*rows]):
  yy=y;xx=X
  if i==0:
   c.setFillColor(HexColor('#E1EBE4'));c.rect(X,y-20,CW,20,fill=1,stroke=0)
  for t,w in zip(row,widths):
   bottom=p(escape(t),xx+5,y-4,w-10,8.8,12.5,'B' if i==0 else 'S', green if i==0 else ink)
   yy=min(yy,bottom-4);xx+=w
  y=yy;rule(y)
 y-=12

mark('How far can the Voynich text predict its own reading?', 'Overview')
body('A decipherment earns confidence when a choice made on one page works on another. I used four historical decipherments to design tests of the Voynich zodiac, botanical captions, repeated signs and prose. They give a partial reading of how the book is organized. A word whose sound or meaning can be recovered across unrelated passages remains elusive.')
pics([(114,None,'f57v. Four runs of seventeen signs encircle the central figures.'),(119,None,'f66r. A narrow column contains thirty-four isolated entries. These pages are on opposite halves of the same sheet.')],210)
section('A physical connection that survives inspection')
body('The ring and the column share two rare-looking marks. The numbers also invite a reading: 34 is twice 17. A direct test of the sequence gets only four of the 34 places right, even after picking the most favorable starting point and direction. The drawings and writing on this sheet may share a local repertoire of signs. Their order gives us no lookup key.')
section('A rule that travels, and where it stops')
body('Two otherwise identical spellings can differ by an initial sign transcribed q. Among closely comparable cases, 77.5% of prefixed spellings follow a word ending in y, compared with 41.9% of unprefixed spellings. The effect is long known. It holds only between words written side by side. Across a line break or a drawing it vanishes.')
links(('Original ring, Yale',yale(114)),('Original column, Yale',yale(119)),('EVA transcription conventions','https://www.voynich.nu/transcr.html'))
body('The companion atlas covers all 209 scans. EVA is a modern notation for written shapes. Read oky and daiin as spellings in that notation. Both transcriptions describe the same manuscript.')

body('Three 2026 preprints, by Rozanova and Temerev, Schwartz, and Caniatti and Claude, measure this dependence and find it in no published generator or cipher. The companion boundary study replicates them and adds distances measured on the page.')
links(('Rozanova and Temerev','https://arxiv.org/abs/2608.17096'),('Schwartz','https://bootloops.ai/voynich.pdf'),('Caniatti and Claude','https://voynichizer.com/research/Caniatti_Claude_2026_Voynich_writing_system_v1.pdf'))

mark('What convinced earlier decipherers?', 'Four precedents')
section('Linear B  /  A vessel, a grammatical number and a numeral')
body('Alice Kober collected words into families by their changing endings before she knew their sounds. Michael Ventris later used Cretan place names to test values. The strongest check came after his 1952 announcement. Carl Blegen applied the proposed readings to a newly studied Pylos tablet, Ta 641. The signs ti-ri-po-de yielded Greek “two tripods.” Beside them stand a tripod drawing and the numeral 2. One reading satisfied the picture, the quantity and the grammar. I applied the same idea by withholding stems and drawings from the Voynich tests.')
links(('Cambridge illustrated tablet','https://www.classics.cam.ac.uk/sites/default/files/process.pdf'),('Letter of 20 May 1953','https://repositories.lib.utexas.edu/items/60963aa1-82ca-4d7b-a810-5ba8fad51619'))
section('Egyptian hieroglyphs  /  The same signs change position')
body('Ptolemy and Cleopatra gave investigators two independently plausible royal names. The sign for p is first in Ptolemy and fifth in Cleopatra. The lion used for l moves from fourth to second. The sign values therefore had to survive a change of position and of name. Champollion later extended phonetic readings to older Egyptian royal names. The Voynich animal emblems give us a comparable opportunity to test several constrained names under one alphabet.')
links(('British Museum account','https://www.britishmuseum.org/blog/eureka-finding-key-ancient-egypt'),('Philae obelisk','https://www.nationaltrustcollections.org.uk/object/1257614'),('Champollion’s 1822 letter','https://gallica.bnf.fr/ark:/12148/bpt6k1040333p'))
section('The Copiale manuscript  /  A sign can operate on its neighbour')
body('In this 105-page manuscript, the ordinary Roman letters served as word dividers. A colon-like mark gave the investigators an anomalous German ABSCHNITL. Treating the mark as an instruction to double the preceding consonant yielded ABSCHNITT, “section,” and explained doubled consonants elsewhere. This prompted a test of the Voynich q at the boundary between two words.')
links(('Knight, Megyesi and Schaefer, original paper','https://aclanthology.org/W11-1202.pdf'))
section('Mary Stuart’s letters  /  A fact outside the cipher')
body('One encrypted letter referred to the anniversary of Mary’s escape from Lochleven. The escape is dated 2 May 1568, supplying a test for an unfamiliar month sign. Seven letters with surviving contemporary plaintext copies provided a larger independent check. A similarly anchored Voynich example would need a specific event, quantity or referent recoverable independently of the speculative reading.')
links(('Lasry, Biermann and Tomokiyo, original paper','https://doi.org/10.1080/01611194.2022.2160677'))
section('A comparison near the manuscript’s own period')
body('Giovanni Fontana’s illustrated technical manuscript, catalogued to Venice around 1420–1430, uses an invented alphabet and has readable Latin inscriptions. His own name recurs on several folios, including the fountain on f62v. It is an existence proof for that writing practice in the region. Borrowing a shape or its Latin value into Voynich would require an independent match.')
links(('Bavarian State Library manuscript record','https://codicon.digitale-sammlungen.de/inventiconCod.icon.%20242.html'),('Fountain folio','https://codicon.digitale-sammlungen.de/Blatt_bsb00013084,62v.html'))

mark('Can the zodiac pictures supply an alphabet?', 'Names and numbers')
section('First try the bull')
body('The Latin TAURUS repeats U in positions three and five. On a bull panel, f72r1.5, the label okalam repeats a in exactly these positions. With only that word in view the mapping looks promising. But every one of its letter assignments must then work on the archer, the scales and the other emblems.')
excerpt('T A U R U S<br/>o k a l a m')
body('I allowed each name to occur anywhere in its own diagram, including either drawing for each split sign. The ten surviving emblems cover twelve panels. I tried both common Latin forms and a late-medieval list with Scorpius and Architenens. I also tried counting common composite EVA signs as one unit. The search checked every compatible combination.')
table(['Test','Observed result'],[
 ['One fixed substitution across all ten signs','At most 2 names fit, in both transcriptions, both lists and both ways of counting signs.'],
 ['Shuffle the ten names among the emblems','496 of 499 assignments scored at least 2 in the primary Zandbergen–Landini test.'],
 ['Insert all ten names under one invented key','The search identified all 10 correspondences.']
],[205,CW-205])
body('The simple key has failed an unusually forgiving test. Latin abbreviation, inflection, a different script system or the absence of a written sign name on its own wheel would each break the assumptions.')
links(('Latin sign list in Sacrobosco, Venice edition', 'https://www.ghtc.usp.br/server/pdf/Sacrobosco-1478-trad.pdf'),('Bull panel, Yale',yale(130)))
section('Then try degrees or days')
body('Across nine eligible wheel panels, labels at the same numbered position on different signs and different parchment sheets resembled one another at the 50.7th percentile in Zandbergen–Landini and the 51.3rd in Takahashi. Chance is 50. A reusable two-place numerical marker inserted as a control raised that measure to the 97th percentile. Allowing a different starting position also failed to recover a sequence.')
excerpt('Leo      oky at 20       okary at 25       5 slots apart<br/>Scorpio  oky at 24       okary at 21       3 slots apart')
body('Those distances cannot both be fixed ordinal values on the same 30-place cycle, even if its origin or direction changes. This uses the transcribed traversal of the rings. The labels could name something associated with a particular degree or figure. The visible series of thirty remains a good reason to consider degrees.')
links(('Leo, Yale','https://collections.library.yale.edu/catalog/2002046?child_oid=1006204'),('Scorpio, Yale','https://collections.library.yale.edu/catalog/2002046?child_oid=1006206'),('Medieval zodiac divisions','https://chaucer.fas.harvard.edu/pages/astronomyastrology'))

mark('Read across the spaces', 'Word boundaries and endings')
section('The left neighbour helps predict q')
body('Currier and later Smith and Ponzi documented dependencies across written spaces. To isolate this particular one, I paired words that differ only in their initial q, such as qokeedy and okeedy. Each comparison holds constant the folio panel, the unprefixed spelling, the word’s position on its physical line, and whether the line opens a paragraph. The result is a pronounced association at the preceding word boundary.')
table(['Transcription','Prefixed form follows y','Bare form follows y'],[
 ['Zandbergen–Landini','354 of 457  (77.5%)','181 of 432  (41.9%)'],
 ['Takahashi','377 of 491  (76.8%)','183 of 446  (41.0%)']
],[166,170,CW-336])
body('In 9,999 shuffles preserving these matched sets, none matched the observed association when the final characters of preceding words were tested together. A single counterexample tells us something equally important about its meaning. On f108v the sixth word of two lines follows exactly the same spelling, yet one takes q and the other does not.')
excerpt('f108v.50     okeedy  [qokeedy]  checkhy<br/>f108v.8      okeedy  [okeedy]   chedal')
body('A rigid rule that inserts q after y fails here. The boundary study shows that the dependence fades as the two words stand further apart and is gone at two character widths. It predicts q on unseen quires, and it is absent after a drawing and on labels. The choice was made while writing, with the neighbouring ink in view.')
links(('Compare the lines on f108v, Yale',yale(194)),('Smith and Ponzi, 2019','https://doi.org/10.1080/01611194.2019.1596998'),('Reddy and Knight, 2011','https://aclanthology.org/W11-1511.pdf'))
section('Endings give a smaller clue to the next word')
body('Using only even-numbered quires, the most productive trio selected by the analysis was -dy, -ey and -ol. In the odd-numbered quires the same alternatives occur on 27 stems held out of the discovery stage in Zandbergen–Landini. Selected counts appear below.')
table(['Reserved stem','Ending -dy','Ending -ey','Ending -ol'],[
 ['oke','okedy × 51','okeey × 52','okeol × 41'],['qote','qotedy × 47','qoteey × 13','qoteol × 6'],['tch','tchdy × 6','tchey × 9','tchol × 8']
],[112,130,130,CW-372])
body('In the reserved sample, daiin followed an -ol form in 18 of 202 opportunities and a -dy form in 4 of 431. A stricter comparison that also matched stems, hand, quire and other factors found a small gain over shuffled endings, 0.043 bits per occurrence in one edition and 0.035 in the other. Reversing the quire split produced a different trio without a reliable effect. Across a line break the three endings tell nothing about the next word, so this is the same neighbour effect seen from the left. Assigning the endings tense, case or sound would outrun the evidence.')
links(('Transcription catalogue and editions','https://www.voynich.nu/transcr.html'))

mark('A wheel and a list on one sheet', 'f57v and f66r')
body('The bound pages are separated by other leaves, but f57v and f66r occupy the same face of the outer bifolium of quire 8. On f57v a ring repeats four groups of seventeen. In the margin of f66r are thirty-four isolated entries. The Zandbergen–Landini transcription uses four rare codes in the ring. Of 21 instances of those codes across the whole text, 19 are on f57v and both remaining instances are in the f66r list. Jorge Stolfi’s Note 034 already compared the leaves and pointed out the 34-to-17 ratio. The transcription also flags a resemblance at f66r.')
pics([(str(BUILD/'rare-signs.png'),(.02,.196,.985,.839),'Paired details from the linked PDF. Brackets indicate each proposed match. The rotated detail changes the viewing direction only. The Takahashi transcription leaves one margin entry uncertain and renders the other as r.')],265)
section('Two tests of order')
body('Within the wheel, hide the first group’s third sign. Each of the three other groups predicts d. It is one of the two readings offered at this point in Zandbergen–Landini and the one selected by Takahashi. In slot nine the groups divide f, f, p, p. The copy-to-copy changes are part of the evidence.')
body('Across the sheet, align the column against any of the four ring groups repeated twice. Allow any of 17 starting points and either direction. Even the best of these 136 choices matches just 4 of 34 entries in either edition. At least 96% of 20,000 shuffled columns do as well in the primary controls. Fitting the Zandbergen–Landini alignment on the first 17 predicts zero exact matches on the second 17.')
section('What the signs may be doing')
body('The writer appears to reuse unusual graphic forms within this sheet. A repertoire of symbols, column markers or a scribal habit could account for that. Counting them and examining the photographs supports a comparison of forms. The figures provide no secure reading of either sign.')
links(('f57v, Yale',yale(114)),('f66r, Yale',yale(119)),('Quire 8 collation','https://voynich.nu/q08/index.html'),('Stolfi, Note 034','https://ic.unicamp.br/~stolfi/EXPORT/voynich/Notes/034/Note-034.html'))
mark('Can the pictures identify a word?', 'Labels tested against masked drawings')
body('On f88r and f99v the same two words sit beside plant parts. The two otoky drawings suggested a spindle and the two otaly drawings suggested a root bundle. I searched all 194 plant-fragment caption loci in each transcription. For each word those were its only two clear occurrences. Without a third instance, the original guess could not be tested directly on a fresh object.')
section('An exact repeat provides a control')
pics([(str(BUILD/'roots.png'),None,'All three are on f99r. The first two captions agree in both transcriptions. The third drawing shares the splayed strands of the second.')],125)
body('Two AI raters independently scored 21 shuffled image crops before seeing which captions they carried or one another’s scores. The features were three long strands from one root-like body, a spindle and a broad leaf. Among the five examples of two other repeated captions, the true pairings scored 0.722 for feature agreement on a 0–1 scale. The mean over 243 same-row assignments was 0.750. Those five examples span only two physical leaves. Neither rater found a definite spindle anywhere in the masked set.')
section('A change of one written character')
pics([(str(BUILD/'leaves.png'),None,'Three neighbouring fragments on f102v2. The middle caption otory differs from otoky by one EVA character. All three drawings have broad blades.')],107)
body('Both raters marked the predicted spindle absent on fragment 219. A second, disputed spelling on f101v.8 likewise failed to predict a bundle. A one-letter change can produce an unrelated word, so those failures concern the proposed extension to neighbouring spellings. The exact oky pair above is firmer evidence that the same caption can accompany noticeably different outlines.')
body('A plant part, preparation, use, or property absent from the drawing could still recur in both places. The pictures currently support only “label associated with this item.” None of these tests supplies a species, drug or instruction.')
links(('Original f99r, Yale',yale(175)),('Original f102v2, Yale',yale(181)),('Fragment placements','https://voynich.nu/q19/index.html#f99r'))

mark('What the marginal marks might mark', 'Testing the page layout')
body('A second reading of f66r is that a mark in the narrow column indexes the adjacent text. Before comparing spellings, the positions of all 34 marks and 32 body lines were estimated from the scan. The text lines and marks span nearly the same height, but their baselines drift. Twenty-two pairs satisfy a conservative distance rule and are each other’s nearest neighbour.')
pics([(str(P/'ring/f66-rows-overlay.png'),(.001,.095,.47,.47),'Upper passage. Red numbers mark column entries and blue numbers mark body lines. The number after the slash gives the vertical position in pixels.'),(str(P/'ring/f66-rows-overlay.png'),(.503,.31,.966,.685),'Lower passage. Red and blue levels drift relative to one another. The archive includes the full overlay and all 66 positions.')],148)
body('Two alignments are easy to see in both transcriptions. The marker sh at f66r.19 stands near the body line beginning shdy at .53. The marker y at .20 stands near the line ending kodary at .54. Across all readable pairs, a match at either end occurred in 3 of 18 pairs in Zandbergen–Landini and 2 of 19 in Takahashi. Shifting the rows gives averages of 2.39 and 2.53 respectively. Two striking examples were exactly what chance could produce.')
body('The outer margin also holds 15 full words. At entry .7, salf ends in the f written beside it. Across all clear pairings of a word with the nearest mark, initial or final matches occurred 3/13 times in one edition and 4/14 in the other. Rotating the words gave comparable counts. The 15-word list also fails as a simple sign key.')
section('A working legend for reading the manuscript')
table(['When you see…','What the evidence currently supports'],[
 ['A repeated sequence on a wheel','Treat an uncertain sign as a recoverable position. Allow deliberate variation between copies.'],
 ['The same caption next to two objects','Look for a shared referent or property. The object’s outline alone gives an unreliable definition.'],
 ['A qo-form beside the corresponding o-form','Examine the preceding word and its distance. A close neighbour ending in y favours q. After a drawing and on labels, q is rare.'],
 ['Several words with the same changing endings','Keep a family of candidate forms together. Check neighbours and immediate copying before proposing grammar.']
],[184,CW-184])
body('The strongest result concerns spelling across a word boundary, and it depends on the layout of the page. Short labels point to particular items, but the property they name remains unknown. The literal message is still undeciphered.')
links(('Original page, Yale',yale(119)),('Manuscript record','https://collections.library.yale.edu/catalog/2002046'))
finish();c.showPage();c.save()
