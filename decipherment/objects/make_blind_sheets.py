"""Rebuild the anonymized image sheets and their crop key. Requires Pillow and PyMuPDF.
Usage: python make_blind_sheets.py MANUSCRIPT.pdf OUTPUT_DIRECTORY
"""
import argparse
import hashlib
import random, csv, io
from PIL import Image,ImageDraw,ImageFont
import pymupdf
from pathlib import Path
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('scan',type=Path)
parser.add_argument('out',type=Path)
args=parser.parse_args()
out=args.out
out.mkdir(parents=True,exist_ok=True)
if hashlib.sha256(args.scan.read_bytes()).hexdigest()!='4a74ebc44b92b09b93c1461974b1c432b7a62f30bd80ef89bba9517c4bf8224b':
 raise ValueError('Unexpected PDF, relative crop coordinates are edition-specific.')
doc=pymupdf.open(args.scan)
# Polygon vertices use the original scan viewed in an 1100 x 800 box. Their
# purpose is to isolate specimens from adjacent captions and other specimens.
items=[
('f99r.3',69,175,'A','154,45 185,46 188,76 183,109 169,119 157,112 169,88 160,67','control'),
('f99r.4',70,175,'A','195,46 214,46 219,68 210,106 193,119 199,97 199,73','exact'),
('f99r.5',71,175,'A','225,48 252,50 260,64 264,90 247,110 228,127 213,139 214,132 230,114 223,107 232,94 229,76','control'),
('f99r.12',77,175,'B','108,139 142,131 171,132 207,126 221,123 210,136 181,146 209,149 199,156 171,160 202,167 196,171 166,166 135,165 115,160','control'),
('f99r.13',78,175,'B','222,142 244,135 257,137 274,145 300,161 335,163 343,174 329,189 294,183 273,175 246,179 227,174','control'),
('f99r.14',79,175,'B','332,145 346,137 362,122 396,124 443,135 523,163 529,193 501,187 483,177 442,167 397,176 374,176 355,167 352,150','exact'),
('f99r.23',83,175,'C','211,248 242,248 254,266 263,281 259,310 220,319 210,310 223,293 230,281 224,266','control'),
('f99r.24',84,175,'C','267,247 287,246 304,257 350,247 358,254 343,271 360,281 346,296 326,310 308,302 274,298 260,284','exact'),
('f99r.25',85,175,'C','370,271 388,259 407,254 420,256 415,270 407,282 399,288 384,303 368,318 358,317 372,292','control'),
('f89r1.3',24,162,'D','420,29 446,26 471,22 472,35 459,43 468,69 465,101 448,111 435,114 438,98 435,87 439,66 427,62 417,44','control'),
('f89r1.4',25,162,'D','473,26 493,19 507,19 501,36 495,45 505,58 510,69 502,82 520,94 499,99 490,91 482,99 473,97 485,81 466,69 475,55 484,48 482,37','exact'),
('f89r1.5',26,162,'D','510,54 531,42 553,32 587,35 617,21 634,19 634,38 612,44 574,48 549,49 535,54 526,66 537,81 600,84 636,69 637,93 618,101 568,103 536,100 513,91','control'),
('f99v.2',95,176,'E','244,29 251,23 269,25 276,51 291,55 295,88 292,111 277,130 261,143 242,130 236,112 234,82 241,66 259,58','exact'),
('f99v.3',96,176,'E','281,25 297,23 294,31 302,43 322,43 338,47 348,54 348,75 328,109 310,129 300,131 306,111 306,78 310,64 332,56 326,51 302,53 285,44','control'),
('f99v.4',97,176,'E','361,24 382,23 384,54 394,64 414,96 411,121 402,130 404,104 395,89 390,116 372,132 365,130 380,100 371,98 348,123 336,133 336,124 354,94 346,104 335,106 343,91 358,79 360,62 376,57','control'),
('f101v.7',188,180,'F','151,41 168,39 185,46 195,51 206,40 220,36 223,71 217,129 208,146 192,141 183,127 173,141 162,145 154,108','control'),
('f101v.8',189,180,'F','219,42 249,29 267,32 283,47 277,61 285,73 288,103 282,120 266,104 258,92 254,128 284,131 288,138 258,145 245,136 216,142 210,140 242,124 244,94 231,106 222,119 219,114 234,77 246,66','variant'),
('f101v.9',190,180,'F','280,58 307,59 315,48 329,33 339,31 338,58 366,45 377,43 372,66 359,84 385,81 390,90 380,108 357,119 349,128 372,129 377,140 355,147 324,144 299,147 290,140 296,131 319,126 317,113 290,111 271,98 272,88 303,85 291,77','control'),
('f102v2.7',218,181,'G','282,140 304,127 310,116 316,98 327,83 346,78 349,93 345,115 337,133 313,142 288,151 280,151','control'),
('f102v2.8',219,181,'G','347,174 360,164 374,160 382,153 369,145 369,128 373,119 388,96 402,107 415,102 425,90 443,89 441,114 445,130 437,136 422,155 414,166 387,167 365,177 345,181','neighbor'),
('f102v2.9',220,181,'G','451,145 463,135 468,124 471,112 480,99 502,84 517,77 536,79 529,104 516,118 510,133 498,138 479,144 461,155 447,157','control')]
rng=random.Random(418972)
rng.shuffle(items)
sheets=[]
try:
 font=ImageFont.truetype('DejaVuSans.ttf',19)
except OSError:
 font=ImageFont.load_default()
manifest=[]
for j,(locus,frag,i,row,polygon,kind) in enumerate(items):
 page=doc[i-1];im=Image.open(io.BytesIO(doc.extract_image(page.get_images()[0][0])['image'])).convert('RGB')
 tw,th=im.size; scale=min(1100/tw,800/th,1)
 pts=[tuple(round(int(n)/scale) for n in pt.split(',')) for pt in polygon.split()]
 mask=Image.new('L',im.size);ImageDraw.Draw(mask).polygon(pts,fill=255)
 # Feather the crop boundary outward to retain the ends of outlines, especially
 # low-contrast roots. The few text-bearing areas are covered below.
 k=2*round(6/scale)+1
 ImageDraw.Draw(mask).line(pts+[pts[0]], fill=255, width=k, joint="curve")
 erase={
 'f99r.14':[(389,137,451,153)], 'f99v.3':[(286,37,322,57)],
 'f99r.24':[(259,243,284,260),(308,240,335,251)],
 'f99r.25':[(396,240,425,260)], 'f99r.5':[(222,40,253,55)],
 'f101v.9':[(294,142,318,149)], 'f99r.3':[(150,40,174,53)],
 }
 pen=ImageDraw.Draw(mask)
 for x0,y0,x1,y1 in erase.get(locus,[]):
  pen.rectangle(tuple(round(n/scale) for n in (x0,y0,x1,y1)),fill=0)
 base=Image.new('RGB',im.size,(234,226,204));base.paste(im,mask=mask);base=base.crop(mask.getbbox())
 cell=Image.new('RGB',(222,222),(234,226,204))
 base.thumbnail((208,181)) if max(base.size)>181 else None
 # Enlarge uniformly while preserving aspect even for small source drawings.
 sc=min(195/base.width,180/base.height)
 base=base.resize((max(1,round(sc*base.width)),max(1,round(sc*base.height))),Image.Resampling.LANCZOS)
 cell.paste(base,((222-base.width)//2,9+(180-base.height)//2));ImageDraw.Draw(cell).text((12,193),f'{j+1:02}',fill='#191919',font=font)
 if j%12==0:sheets.append(Image.new('RGB',(222*4,222*3),'white'))
 sheets[-1].paste(cell,((j%12)%4*222,(j%12)//4*222))
 manifest.append((f'{j+1:02}',locus,frag,i,row,kind,polygon))
for n,sheet in enumerate(sheets):sheet.save(out/f'blind-{n+1}.jpg',quality=95)
with (out/'crop-key.csv').open('w',newline='') as f:
 wr=csv.writer(f);wr.writerow(['id','locus','fragment','pdf_page','row','category','polygon_preview_pixels']);wr.writerows(manifest)
