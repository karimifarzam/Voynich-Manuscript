from paths import BUILD, SCAN, FONT_DIR
import pymupdf as fitz
from pathlib import Path
src=fitz.open(SCAN)
out=fitz.open()
p=out.new_page(width=780,height=630)
ink=(.10,.14,.14); muted=(.29,.33,.33)
def txt(x,y,s,size=12,bold=False,color=ink):
    p.insert_text((x,y),s,fontsize=size,fontname='hebo' if bold else 'helv',color=color)
def crop(pg,box,area):
    original=src[pg-1].rect
    region=fitz.Rect(box[0]*original.width,box[1]*original.height,box[2]*original.width,box[3]*original.height)
    p.show_pdf_page(fitz.Rect(*area),src,pg-1,clip=region)
def link(area,url):
    p.insert_link({'kind':fitz.LINK_URI,'from':fitz.Rect(*area),'uri':url})
txt(32,43,'One root, two drawings',27,True)
txt(32,66,'A test of whether an illustrated fragment supplies a word for the corresponding herbal page.',12,color=muted)
txt(32,103,'Folio 18v',15,True)
txt(407,103,'Folio 102r2, lower row',15,True)
txt(32,123,'A single plant and a paragraph of writing.',11,color=muted)
txt(407,123,'The same root shape beside a container.',11,color=muted)
# These are excerpts of the supplied scan. Crops use fractions of PDF page width/height.
crop(36,(0,0,1,1),(51,134,355,382))
crop(180,(.665,.04,.997,.973),(399,134,721,382))
txt(32,408,'Root detail',12,True);txt(407,408,'Fragment 212',12,True)
crop(36,(.30,.67,.935,.981),(32,414,369,505))
crop(180,(.668,.649,.863,.924),(396,414,733,505))
txt(32,532,'The small bulb, repeated hooks and long curved tip agree in both drawings.',13,True)
txt(32,554,'The fragment label reads koldarod in both EVA editions. The paragraph on f18v opens with told.',12)
txt(32,573,'That label occurs nowhere in the paragraph. The shape links the drawings more securely than the words.',12)
p.draw_line((32,589),(747,589),color=(.72,.74,.73),width=.65)
txt(32,608,'Beinecke MS 408, Yale University Library. Linked PDF, pp. 36 and 180.',10,color=muted)
txt(484,608,'View f18v at Yale',10,color=(.12,.32,.47));txt(599,608,'View f102r2 at Yale',10,color=(.12,.32,.47))
link((480,594,585,614),'https://collections.library.yale.edu/catalog/2002046?child_oid=1006109')
link((595,594,729,614),'https://collections.library.yale.edu/catalog/2002046?child_oid=1006251')
out.set_metadata({'title':'One root, two drawings - Voynich MS 408','subject':'Testing a literal plant-name crib on folios 18v and 102r2'})
out.save(str(BUILD / 'figure-root-comparison.pdf'),garbage=4,deflate=True)
