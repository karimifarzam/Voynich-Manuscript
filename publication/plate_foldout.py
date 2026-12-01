from pathlib import Path
from io import BytesIO
import urllib.request
from PIL import Image
import pymupdf
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle

from paths import SCAN, ART, BUILD, FONT_DIR
out = BUILD / 'foldout-supplement.pdf'
base = 'https://collections.library.yale.edu/iiif/2/1006203/'
yale = 'https://collections.library.yale.edu/catalog/2002046?child_oid=1006203'
original = 'https://dn721207.ca.archive.org/0/items/TheVoynichManuscript/Voynich_Manuscript.pdf#page=130'
detail = base + '6410,1190,1150,950/1100,/0/default.jpg'
panel = 'https://voynich.nu/q11/index.html#f72r3'
full = BytesIO((ART / 'unfolded.jpg').read_bytes())
crop = BytesIO((ART / 'unfolded-detail.jpg').read_bytes())
doc = pymupdf.open(SCAN)
source = BytesIO(doc.extract_image(doc[129].get_images()[0][0])['image'])
W,H = A4
c = canvas.Canvas(str(out),pagesize=A4,pageCompression=1)
c.setTitle('Voynich Manuscript | The fourth wheel on folio 72r')
for k,face in [('R','DejaVuSans'),('B','DejaVuSans-Bold'),('T','DejaVuSerif')]:
    pdfmetrics.registerFont(TTFont(k,str(FONT_DIR / (face + '.ttf'))))
ink='#263233'
green='#276254'
soft='#536462'
def text(x,top,t,font='R',size=10,color=ink):
    c.setFont(font,size);c.setFillColor(HexColor(color));c.drawString(x,H-top,t)
def para(x,top,w,t,size=9.6):
    p=Paragraph(t,ParagraphStyle('p',fontName='R',fontSize=size,leading=size*1.42,textColor=HexColor(ink)))
    _,h=p.wrap(w,1000);p.drawOn(c,x,H-top-h)
def photo(file,x,top,width,link):
    file.seek(0)
    im=Image.open(file);a,b=im.size;h=width*b/a
    file.seek(0);c.drawImage(ImageReader(file),x,H-top-h,width=width,height=h)
    c.linkURL(link,(x,H-top-h,x+width,H-top),relative=0)
    return h
def source_link(x,top,title,href):
    text(x,top,title,'B',9,green)
    c.linkURL(href,(x,H-top-3,x+pdfmetrics.stringWidth(title,'B',9),H-top+10),relative=0)
def rule(top):
    c.setStrokeColor(HexColor('#ccd4cf'));c.setLineWidth(.6);c.line(36,H-top,W-36,H-top)
text(36,40,'Folio atlas supplement   /   Scan 130','B',10,green)
text(36,76,'The fourth wheel on folio 72r','T',24)
para(36,93,525,'The fold conceals the center of the last diagram in the supplied PDF. Yale’s fully opened photograph shows four emblems across f71v and f72r, including the paired crustaceans at the right.',10.8)
text(36,156,'The unfolded sheet','B',12)
photo(full,36,169,W-72,yale)
para(36,359,520,'From left to right, f71v and f72r1 show a pale bull and a red bull. A clothed pair occupies f72r2. On f72r3, two crustaceans face opposite directions inside the ring of figures. The sequence supports the conventional identifications of Taurus, Taurus, Gemini, and Cancer.')
rule(421)
text(36,448,'The supplied scan','B',12)
text(311,448,'Detail of f72r3','B',12)
photo(source,36,461,252,original)
photo(crop,311,461,247,detail)
para(36,587,248,'Only the left edge of f72r3 shows at the far right of this photograph. The third diagram’s central figures remain visible.',9.4)
para(311,673,247,'The word just below the red animal is read as the month of July, written in a different hand. The Voynich-script labels around it remain unread.',9.4)
rule(741)
source_link(36,765,'Yale image record',yale)
source_link(210,765,'Original PDF, p. 130',original)
source_link(400,765,'Folio reference',panel)
para(36,786,520,'Images of Beinecke MS 408, Yale University Library. The enlarged detail is cropped from Yale image 1006203.',8.5)
c.showPage();c.save()
