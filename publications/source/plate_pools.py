from paths import BUILD, SCAN, FONT_DIR
from io import BytesIO
from pathlib import Path
from PIL import Image
import pymupdf
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.pagesizes import A4
from xml.sax.saxutils import escape
for face in ['DejaVuSans','DejaVuSans-Bold','DejaVuSerif']:
 pdfmetrics.registerFont(TTFont(face,str(FONT_DIR / (face + '.ttf'))))
src=pymupdf.open(SCAN)
dst=str(BUILD / 'paired-watercourses.pdf')
c=Canvas(dst,pagesize=A4,pageCompression=1);c.setTitle('Drawings across two folds • Voynich Manuscript, Quire 13')
W,H=A4;ink='#213631';teal='#216257';light='#bac9c3'
def txt(x,top,t,font='DejaVuSans',size=10,color=ink):
 c.setFont(font,size);c.setFillColor(HexColor(color));c.drawString(x,H-top,t)
def para(x,top,width,t,sz=9.4):
 p=Paragraph(escape(t),ParagraphStyle('body',fontName='DejaVuSans',fontSize=sz,leading=sz*1.42,textColor=HexColor(ink)))
 _,h=p.wrap(width,1100);p.drawOn(c,x,H-top-h);return top+h
def photo(n,x,top,maxw,maxh,region=None):
 srcimage=Image.open(BytesIO(src.extract_image(src[n-1].get_images()[0][0])['image'])).convert('RGB')
 if region:
  a,b,d,e=region
  scale=srcimage.width/850
  srcimage=srcimage.crop(tuple(round(i*scale) for i in [a,b,d,e]))
 w,h=srcimage.size
 scale=min(maxw/w,maxh/h);w*=scale;h*=scale
 xs=x+(maxw-w)/2;ys=H-top-maxh+(maxh-h)/2
 by=BytesIO();srcimage.save(by,'JPEG',quality=91);by.seek(0)
 c.drawImage(ImageReader(by),xs,ys,w,h)
 c.linkURL('https://collections.library.yale.edu/catalog/2002046?child_oid='+str(n+1006073),(xs,ys,xs+w,ys+h),relative=0)
def plate(num,title,description,photos,cap,detail,verdict):
 txt(32,33,"BEINECKE MS 408   /   QUIRE 13",size=9,color=teal)
 txt(32,75,title,font='DejaVuSerif',size=23)
 para(32,89,528,description)
 for i,(folio,n,z) in enumerate(photos):
  x=32+269*i
  txt(x,152,folio+'  ·  supplied PDF p. '+str(n),font='DejaVuSans-Bold',size=10,color=teal)
  photo(n,x,163,254,306)
  photo(n,x,484,254,135,z)
 txt(32,643,'Across the fold',font='DejaVuSans-Bold',size=11)
 para(32,650,528,detail)
 txt(32,707,'What the text does here',font='DejaVuSans-Bold',size=11)
 para(32,714,528,verdict)
 txt(32,811,'Select a photograph to open its full Yale record. Separate images preserve the visible binding edges.',size=8,color=teal)
 txt(W-37,811,str(num),size=8,color=teal)
 c.showPage()
plate(1,'Three connected basins','A green basin occupies the middle of f78v. The two green basins on f81r are linked by a long conduit in the left margin. The lower photographs enlarge the two inner margins.',[('f78v',142,(720,480,849,680)),('f81r',147,(5,557,140,780))],'','Two branches run into the fold at the side of the first basin. Two branches emerge at the corresponding inner margin and meet the vertical conduit. The drawing connects three chambers occupied by figures. No arrow specifies the direction of flow.','Across 90 different-leaf verso–recto comparisons, the pair ranks first for overall token-frequency resemblance in two transcriptions. Removing the three commonest quire words drops it to ranks 31 and 33. Neither transcription gives a shared intact three-token sequence within a line.')
plate(2,'A spray between two figures','The upper inner margins of f76v and f83r show two figures with raised hands or objects near a curved spray. The bottom photographs enlarge this part of each page.',[('f76v',138,(703,18,849,131)),('f83r',151,(24,19,161,155))],'','The figure on the left faces the fold. On the other leaf, a dotted arc curves near the raised object held by the figure. The two pages plausibly depict one event. Which figure generates, receives or observes the spray remains open.','The last two prose lines of f76v and first two of f83r share five forms, the strongest two-line boundary resemblance in the 90 comparisons. Two pairs of words in f76v.35 recur separately in f83r.6 and f83r.20. Both pages also show paragraph boundaries.')
c.save()
