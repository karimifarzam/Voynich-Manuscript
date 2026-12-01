from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
from math import cos,sin,pi
from io import BytesIO
import pymupdf
from paths import BUILD, FONT_DIR, SCAN
with pymupdf.open(SCAN) as scan:
 imgs = [Image.open(BytesIO(scan.extract_image(scan[i-1].get_images()[0][0])['image'])).convert('RGB') for i in (114,119)]
out = BUILD / 'rare-signs.png'
sheet=Image.new('RGB',(1450,1190),'#fbfaf6')
d=ImageDraw.Draw(sheet)
green='#1d635d';ink='#243431'; muted='#4e605c'; rule='#abbdb7'
def text(x,y,s,size=22,color=ink,bold=False,serif=False):
 font='DejaVuSerif' if serif else ('DejaVuSans-Bold' if bold else 'DejaVuSans')
 d.text((x,y),s,font=ImageFont.truetype(str(FONT_DIR / (font + '.ttf')),size),fill=color)
def ruleat(y):d.line((48,y,1400,y),fill=rule,width=2)
def fit(im,box):
 x,y,w,h=box
 im=im.copy();s=min(w/im.width,h/im.height);im=im.resize((round(im.width*s),round(im.height*s)),Image.Resampling.LANCZOS)
 xy=(round(x+(w-im.width)/2),round(y+(h-im.height)/2));sheet.paste(im,xy);return xy[0],xy[1],s
def drawpanel(i,box,frame,outline):
 x,y,s=fit(imgs[i].crop(box), frame)
 t=[round(x+(outline[0]-box[0])*s),round(y+(outline[1]-box[1])*s),round(x+(outline[2]-box[0])*s),round(y+(outline[3]-box[1])*s)]
 a,b,c,e=t
 for j,k in [(a,b),(a,e),(c,b),(c,e)]:
  d.line((j,k,j+(9 if j==a else -9),k),fill=green,width=2);d.line((j,k,j,k+(9 if k==b else -9)),fill=green,width=2)
text(48,28,'BEINECKE MS 408   /   QUIRE 8',19,green,True)
text(46,66,'Two rare signs on one folded sheet',41,serif=True)
text(48,130,'The second ring from the outside on f57v repeats four times. The crops use the first clockwise run after',22)
text(48,163,'the upper-left divider. On f66r, count the isolated signs between the left labels and the main prose.',22)
ruleat(218)
text(48,240,'f57v  ·  scan 114  ·  second ring',24,green,True)
text(765,240,'f66r  ·  scan 119  ·  isolated column',24,green,True)
text(48,299,'Slot 10  /  ZL  @169;v',23,bold=True)
text(765,299,'Locus 24  /  ZL  @169;',23,bold=True)
drawpanel(0,(606,192,742,262),(52,345,590,205),(653,216,691,243))
drawpanel(1,(38,309,167,393),(758,345,540,205),(96,342,114,362))
text(48,574,'Between f and t. The bracket includes the angular v.',20)
text(765,574,'Ninth isolated entry, between f and x.',20)
ruleat(636)
text(48,660,'Slot 17  /  ZL  @172;',23,bold=True)
text(765,660,'Locus 38  /  ZL  @172;',23,bold=True)
drawpanel(0,(888,275,981,357),(51,716,290,189),(927,314,950,338))
rot=imgs[0].crop((918,304,958,344)).resize((200,200),Image.Resampling.LANCZOS).rotate(41,resample=Image.Resampling.BICUBIC,expand=True,fillcolor='#fbfaf6')
fit(rot,(388,714,180,187))
text(329,919,'Same crop turned 41°',17,muted)
drawpanel(1,(58,722,182,810),(758,712,540,198),(113,755,139,779))
text(48,962,'Immediately before the o that starts the next run.',20)
text(765,962,'23rd isolated entry, between c and x.',20)
ruleat(1017)
text(48,1036,'What the strokes support',22,green,True)
text(48,1073,'The upper pair shares a small upper mark and a low stroke. The lower pair shares a forked outline.',21)
text(48,1105,'Takahashi records the two margin entries as ? and r. ZL itself flags the lower match as tentative.',21)
text(48,1144,'Source: embedded photographs from the supplied Internet Archive PDF. All crops preserve the original contrast.',16,muted)
sheet.save(out,optimize=True)
