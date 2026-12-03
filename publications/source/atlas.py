import csv,json,re,math
from pathlib import Path
from collections import defaultdict
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from xml.sax.saxutils import escape
from PIL import Image
from paths import ROOT, BUILD, FONT_DIR, SCAN
OUT = BUILD
R = Path(__file__).resolve().parent
for name,file in [('S','DejaVuSans'),('B','DejaVuSans-Bold'),('T','DejaVuSerif')]:
 pdfmetrics.registerFont(TTFont(name,str(FONT_DIR / (file + '.ttf'))))
ink='#263233'; green='#276254'; ash='#536462'; hr='#CCD4CF';W,H=A4
def tx(c,x,y,s,font='S',size=10,color=ink):
 c.setFillColor(HexColor(color));c.setFont(font,size);c.drawString(x,y,s)
def para(c,x,top,w,s,size=9,leading=13,font='S',color=ink):
 p=Paragraph(s,ParagraphStyle('body',fontName=font,fontSize=size,leading=leading,textColor=HexColor(color),splitLongWords=False))
 _,h=p.wrap(w,1000);p.drawOn(c,x,top-h);return top-h
def link(u,s):return '<a color="'+green+'" href="'+escape(u, {'"':'&quot;'})+'"><u>'+escape(s)+'</u></a>'
def rule(c,x1,y1,x2,y2):
 c.setStrokeColor(HexColor(hr));c.setLineWidth(.6);c.line(x1,y1,x2,y2)
def build():
 import io
 import pymupdf
 thumbs = BUILD / 'thumbs'
 thumbs.mkdir(exist_ok=True)
 with (ROOT / 'inputs/facsimile/scan-register.csv').open() as f:
  rows = list(csv.DictReader(f))
 with pymupdf.open(SCAN) as scan:
  assert len(rows) == len(scan) == 209
  for i, page in enumerate(scan, 1):
   data = scan.extract_image(page.get_images()[0][0])['image']
   with Image.open(io.BytesIO(data)) as source:
    image = source.convert('RGB')
    image.thumbnail((236,255))
    image.save(thumbs / f'{i:03d}.jpg')
 c=canvas.Canvas(str(OUT/'atlas-body.pdf'),pagesize=A4,pageCompression=1)
 c.setTitle('Voynich Manuscript • An illustrated guide to all 209 scans')
 for start in range(0,len(rows),6):
  tx(c,34,H-36,'The Voynich Manuscript',font='T',size=22)
  tx(c,35,H-54,'Illustrated folio register  /  linked Internet Archive PDF',size=9,color=ash)
  rule(c,34,H-66,W-34,H-66)
  for k,row in enumerate(rows[start:start+6]):
   idx=start+k+1; x=36+k%2*268; top=H-79-(k//2)*238; cw=246
   t=para(c,x,top,cw,escape('Scan '+str(idx)+'   ·   '+row['folio_or_panels']),9.2,12,'B',green)
   im=thumbs/f'{idx:03d}.jpg'
   with Image.open(im) as img:a,b=img.size
   scale=min(cw/a,142/b)
   c.drawImage(str(im),x+(cw-a*scale)/2,top-167+(142-b*scale)/2,width=a*scale,height=b*scale)
   c.linkURL(row['yale_image_record'],(x,top-167,x+cw,top-25),relative=0)
   y1=para(c,x,top-174,cw,escape(row['visual_observation']),9,12)
   assert y1>=top-235,(idx,y1,top)
   rule(c,x,top-231,x+cw,top-231)
  tx(c,35,24,'Beinecke MS 408, Yale University Library. Select an image for the Yale record.',size=8,color=ash)
  c.setFont('S',8);c.drawRightString(W-35,24,f'{1+start//6} / {math.ceil(len(rows)/6)}')
  c.showPage()
 c.save()
if __name__=='__main__':build()
