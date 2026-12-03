"""Build the printable folio reader, then check all region texts in the PDF."""
import argparse
import csv
import io
import os
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from xml.sax.saxutils import escape

import pymupdf
from PIL import Image
from reportlab import rl_config
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "text-analysis/boundaries"))
import ivtff

W, H = landscape(A4)
MARGIN, MID, RIGHT = 35, 377, W - 35
IMAGE_TOP, IMAGE_FLOOR, TEXT_FLOOR = H - 67, 70, 53
DARK, GREEN, MUTED, RULE = "#232c2a", "#245c54", "#4d605c", "#b9c7c2"
PAPER = ROOT / "inputs/facsimile" / "Voynich_Manuscript.pdf"
ART = ROOT / "publications/source" / "art"
BASE_URL = "https://dn721207.ca.archive.org/0/items/TheVoynichManuscript/Voynich_Manuscript.pdf"
YALE = "https://collections.library.yale.edu/catalog/2002046"
F101V_LEFT = YALE + "?child_oid=1006250"
CANCER = "https://collections.library.yale.edu/iiif/2/1006203/6410,1190,1150,950/1100,/0/default.jpg"
SECTION = {"herbal":"Plant portraits", "pharmaceutical":"Jars and plant parts",
           "astronomical":"Astronomical diagrams", "cosmological":"Cosmological diagrams",
           "zodiac":"Zodiac", "biological":"Figures, pools and conduits",
           "stars":"Starred writing", "text":"Text and marginal writing",
           "physical":"Binding and flyleaves"}
# Fractional x limits follow visible folds and writing fields in the local scan.
# Some wide end panels themselves contain an extra fold without another catalogue panel.
FOLDS = {
    121:(("f67r1","f67r2"),(0,.50,1)), 122:(("f67v2","f67v1"),(0,.495,1)),
    123:(("f68r1","f68r2","f68r3"),(0,.301,.560,1)),
    124:(("f68v3","f68v2","f68v1"),(0,.444,.696,1)),
    126:(("f69v","f70r1","f70r2"),(0,.345,.598,1)),
    130:(("f71v","f72r1","f72r2"),(0,.344,.605,.888)),
    131:(("f72v3","f72v2"),(0,.432,1)),
    156:(("f85r2","f86v4","f86v6"),(0,.406,.737,1)),
    157:(("f86v5","f86v3"),(0,.399,1)),
    162:(("f88v","f89r1","f89r2"),(0,.328,.596,1)),
    164:(("f89v1","f90r1","f90r2"),(0,.393,.710,1)),
    170:(("f94v","f95r1","f95r2"),(0,.400,.712,1)),
    178:(("f100v","f101r"),(0,.402,1)),
    180:(("f101v","f102r1","f102r2"),(0,.378,.682,1)),
}
FIELDS = (("observation","What is visible"),("text_region","Where the writing sits"),
          ("reader_message","Possible reading"),("counterreading","Another explanation"))


def read(path):
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle))


def register_fonts():
    font_dir = Path(os.environ.get("VOYNICH_FONT_DIR", "/usr/share/fonts/truetype/dejavu"))
    for key, name in (("AtlasSans","DejaVuSans"),("AtlasBold","DejaVuSans-Bold"),("AtlasSerif","DejaVuSerif")):
        pdfmetrics.registerFont(TTFont(key, str(font_dir / (name+".ttf"))))


def text(c, x, y, value, size=10, font="AtlasSans", color=DARK, right=False):
    c.setFillColor(HexColor(color))
    c.setFont(font,size)
    (c.drawRightString if right else c.drawString)(x,y,value)


def rule(c,x,y,x2):
    c.setStrokeColor(HexColor(RULE))
    c.setLineWidth(.55)
    c.line(x,y,x2,y)


def paragraph(value, size=11.0, leading=16.0, font="AtlasSans", color=DARK):
    return Paragraph(escape(value), ParagraphStyle("body",fontName=font,fontSize=size,
                      leading=leading,textColor=HexColor(color),splitLongWords=1,
                      allowWidows=1,allowOrphans=1))


def draw_paragraph(c, p, x, top, width):
    _,height = p.wrap(width,1000)
    p.drawOn(c,x,top-height)
    return top-height


def link(c,x,y,label,url,size=9):
    text(c,x,y,label,size,"AtlasBold",GREEN)
    width=pdfmetrics.stringWidth(label,"AtlasBold",size)
    c.linkURL(url,(x,y-3,x+width,y+size+2),relative=0,thickness=0)
    return x+width


def ros_view(region):
    cell=re.match(r"R([1-9])\b",region)
    if cell:
        num=int(cell[1])-1
        cx=(.225,.559,.831)[num//3]
        cy=(.207,.504,.813)[num%3]
        return (max(0,cx-.154),max(0,cy-.156),min(1,cx+.154),min(1,cy+.156))
    corners={"northwest":(.068,.028,.31,.235),"northeast":(.754,.008,.981,.246),
             "southwest":(.064,.745,.296,.990),"southeast":(.762,.755,.984,.986)}
    for name,box in corners.items():
        if region.startswith(name):
            return box
    if region.startswith("interior subpanel"):
        left,right=(.05,.397) if "left" in region else (.397,.735) if "middle" in region else (.735,1)
        top,bottom=(0,.51) if "upper" in region else (.50,1)
        return (left,top,right,bottom)
    return None


def view(record):
    folio,scan=record["panel"],int(record["pdf_page"])
    if folio=="f72r3":
        return "Yale enlargement of the unfolded f72r3 centre",None
    if folio=="fRos":
        box=ros_view(record["region"])
        return ("Detail of the Rosettes foldout" if box else "Entire opened Rosettes foldout"),box
    if scan in FOLDS:
        panels,cuts=FOLDS[scan]
        i=panels.index(folio)
        # A slight overlap preserves shared ink on the fold.
        return "Panel detail from the foldout photograph",(max(0,cuts[i]-.005),0,min(1,cuts[i+1]+.005),1)
    return "Entire photographed surface",None


class Images:
    def __init__(self,doc):
        self.doc=doc
        self.cache={}

    def get(self,scan,folio="",box=None):
        key=(scan,folio=="f72r3",box)
        if key not in self.cache:
            if folio=="f72r3":
                original=(ART/"unfolded-detail.jpg").read_bytes()
            else:
                p=self.doc[scan-1]
                original=self.doc.extract_image(p.get_images()[0][0])["image"]
            with Image.open(io.BytesIO(original)) as src:
                img=src.convert("RGB")
            if box:
                width,height=img.size
                img=img.crop(tuple(round(v*(width if i%2==0 else height)) for i,v in enumerate(box)))
            img.thumbnail((865,865),Image.Resampling.LANCZOS)
            result=io.BytesIO()
            img.save(result,format="JPEG",quality=71,optimize=True)
            self.cache[key]=(result.getvalue(),img.size)
        return self.cache[key]

    def draw(self,c,record,left,bottom,right,top):
        if record["panel"]=="f101v":
            # The text crosses a damaged fold; no single exposure shows the whole design.
            # Follow the paper edges identified in the botanical contact-sheet audit.
            pieces=((179,(.20,0,.99,1),F101V_LEFT),
                    (180,(.06,0,.37,1),record["yale_url"]))
            halves=[(self.get(scan,box=box),url) for scan,box,url in pieces]
            gap=4
            aspect=sum(w/h for (_, (w,h)),url in halves)
            height=min(top-bottom,(right-left-gap)/aspect)
            x=left+(right-left-gap-height*aspect)/2
            for (raw,(w,h)),url in halves:
                width=height*w/h
                c.drawImage(ImageReader(io.BytesIO(raw)),x,top-height,width,height,mask=None)
                c.linkURL(url,(x,top-height,x+width,top),relative=0,thickness=0)
                x+=width+gap
            return "Two exposures of one continuous design",top-height
        description,box=view(record)
        raw,(w,h)=self.get(int(record["pdf_page"]),record["panel"],box)
        scale=min((right-left)/w,(top-bottom)/h)
        width,height=w*scale,h*scale
        x,y=left+(right-left-width)/2,top-height
        c.drawImage(ImageReader(io.BytesIO(raw)),x,y,width,height,mask=None)
        target=CANCER if record["panel"]=="f72r3" else record["yale_url"]
        c.linkURL(target,(x,y,x+width,y+height),relative=0,thickness=0)
        return description,y


def frame(c,page):
    rule(c,MARGIN,35,RIGHT)
    text(c,MARGIN,20,"Beinecke MS 408  /  Yale University Library",8,color=MUTED)
    text(c,RIGHT,20,f"Folio reader  ·  {page}",8,color=MUTED,right=True)


def intro(c,images,records,n_panels,n_regions,first_index):
    c.bookmarkPage("intro")
    c.addOutlineEntry("Using the atlas","intro",0)
    text(c,MARGIN,H-42,"YALE UNIVERSITY LIBRARY   /   BEINECKE MS 408",10,"AtlasBold",GREEN)
    text(c,MARGIN,H-102,"The Voynich manuscript",40,"AtlasSerif")
    text(c,MARGIN,H-142,"A folio-by-folio reader",25,"AtlasSerif",GREEN)
    y=draw_paragraph(c,paragraph(
        f"This atlas follows {n_panels} surviving catalogue panels through {n_regions} individual entries. "
        "Five exterior and flyleaf photographs frame the sequence. Each entry pairs a scan with a description, "
        "a possible use of the panel and a competing explanation. The images and their arrangement support these readings. "
        "The main script has no accepted translation.",12,18),MARGIN,H-172,445)
    y-=22
    text(c,MARGIN,y,"Finding a passage",13,"AtlasBold")
    y=draw_paragraph(c,paragraph(
        "Use the PDF bookmarks to jump to a folio. The linked photograph opens the Yale source; the scan number "
        "identifies the corresponding page in the supplied facsimile. A folio ending in r is a recto and v a verso. "
        "Additional numbers distinguish the panels of a foldout. The nine-roundel Rosettes sheet has its own series of detail views.",10.6,15.6),
        MARGIN,y-11,445)
    y-=22
    text(c,MARGIN,y,"Opening text samples",13,"AtlasBold")
    y=draw_paragraph(c,paragraph(
        "On manuscript entries the small sample gives up to six opening tokens from the Zandbergen–Landini "
        "transcription in EVA. Dots are editorial spaces, commas uncertain divisions and a dash a drawing gap. "
        "EVA records sign forms; it assigns neither sounds nor meanings. These panel openings also appear on "
        "detail pages for orientation.",10.6,15.6),MARGIN,y-11,445)
    y-=23
    link(c,MARGIN,y,"Yale manuscript record",YALE)
    link(c,MARGIN+177,y,"Supplied facsimile",BASE_URL)
    for j,(folio,title) in enumerate((("f1v","Plant portrait"),("f78r","Linked pools"),("f103r","Starred writing"))):
        r=next(row for row in records if row["panel"]==folio)
        iy=H-51-j*162
        images.draw(c,r,533,iy-131,RIGHT,iy)
        xx=600
        text(c,xx,iy-143,f"{folio}  ·  {title}",8.5,"AtlasBold",GREEN)
        c.linkRect("",f"r{first_index[folio]}",(538,iy-148,RIGHT,iy-132),relative=0,thickness=0)
    frame(c,1)
    c.showPage()


def sample_map():
    result={}
    for page in ivtff.load("ZL"):
        locus=next((line for line in page.loci if line.tokens),None)
        if not locus:
            continue
        s=locus.tokens[0].text
        for t in locus.tokens[1:6]:
            s+=t.sep+t.text
        if len(locus.tokens)>6:
            s+=" …"
        result[page.name]=f"{locus.ident}   {s}"
    return result


def section_name(row):
    s=row["section"]
    return SECTION.get(s,s.replace("_"," ").capitalize())


def page_start(c,row,folio,surface,index,n,continuation,images=None):
    name=surface if surface else ("Rosettes foldout" if folio=="fRos" else f"Folio {folio[1:]}")
    text(c,MARGIN,H-29,name,21,"AtlasSerif")
    tag=section_name(row)
    if n>1:
        tag+=f"  /  region {index} of {n}"
    if continuation:
        tag+="  /  continued"
    text(c,RIGHT,H-27,tag,10,"AtlasBold",GREEN,right=True)
    rule(c,MARGIN,H-42,RIGHT)
    if images:
        desc,base=images.draw(c,row,MARGIN,IMAGE_FLOOR,MID-31,IMAGE_TOP)
        y=max(53,base-17)
        text(c,MARGIN,y,desc,8.4,color=MUTED)
        if folio=="f101v":
            x=link(c,MARGIN,y-13,"Yale left",F101V_LEFT,8.4)
            x=link(c,x+12,y-13,"p. 179",BASE_URL+"#page=179",8.4)
            x=link(c,x+20,y-13,"Yale right",row["yale_url"],8.4)
            link(c,x+12,y-13,"p. 180",BASE_URL+"#page=180",8.4)
        else:
            x=link(c,MARGIN,y-13,"Yale image",row["yale_url"],8.4)
            link(c,x+14,y-13,f"Facsimile p. {row['pdf_page']}",BASE_URL+"#page="+row["pdf_page"],8.4)


def entry(c,images,row,i,index,n,start,sample,surface):
    folio=row["panel"]
    c.bookmarkPage(f"r{i}")
    if index==1:
        c.addOutlineEntry(surface or ("Rosettes foldout" if folio=="fRos" else folio),f"r{i}",0)
    elif n>1:
        c.addOutlineEntry(row["region"],f"r{i}",1)
    page_num=start
    page_start(c,row,folio,surface,index,n,False,images)
    x, width=MID,RIGHT-MID
    y=IMAGE_TOP
    eyebrow="AREA TO INSPECT" if not surface else "PHYSICAL SURFACE"
    text(c,x,y-8,eyebrow,8,"AtlasBold",GREEN)
    y=draw_paragraph(c,paragraph(row["region"],18.4,23.3,"AtlasSerif"),x,y-17,width)-17
    for field,caption in FIELDS:
        if not row[field]:
            continue
        label=caption
        if surface and field=="reader_message":
            label="Use of this surface"
        p=paragraph(row[field])
        while p:
            if y-TEXT_FLOOR<54:
                frame(c,page_num)
                c.showPage()
                page_num+=1
                page_start(c,row,folio,surface,index,n,True)
                x,width=MARGIN,RIGHT-MARGIN
                y=IMAGE_TOP
            text(c,x,y-8,label,9.4,"AtlasBold",GREEN)
            y-=15
            _,ph=p.wrap(width,10000)
            if ph<=y-TEXT_FLOOR:
                y=draw_paragraph(c,p,x,y,width)-13
                break
            parts=p.split(width,y-TEXT_FLOOR)
            if len(parts)<2:
                raise ValueError(f"Cannot break long paragraph on {folio}")
            draw_paragraph(c,parts[0],x,y,width)
            p=parts[1]
            y=TEXT_FLOOR
            label=caption+" (continued)"
    if sample:
        # Place the editorial sample after, or beneath, all interpretive prose.
        p=paragraph(sample,9.1,13.2,color=MUTED)
        _,ph=p.wrap(width,1000)
        if y-26-ph<TEXT_FLOOR:
            frame(c,page_num)
            c.showPage()
            page_num+=1
            page_start(c,row,folio,surface,index,n,True)
            x,width=MARGIN,RIGHT-MARGIN
            y=IMAGE_TOP
        rule(c,x,y-3,x+width)
        text(c,x,y-17,"Panel opening in EVA  ·  ZL",8.5,"AtlasBold",MUTED)
        draw_paragraph(c,p,x,y-23,width)
    frame(c,page_num)
    c.showPage()
    return page_num


def normalize(value):
    return re.sub(r"\s+","",unicodedata.normalize("NFKC",value)).replace("\u00ad","")


def verify(output,spans):
    with pymupdf.open(output) as doc:
        if len(doc)!=spans[-1][2]:
            raise ValueError("PDF page count and entry pagination differ")
        for row,first,last in spans:
            pages=[doc[p-1] for p in range(first,last+1)]
            content=normalize(" ".join(p.get_text() for p in pages))
            for field in ("region",*(f for f,_ in FIELDS)):
                value=normalize(row[field])
                if value and value not in content:
                    raise ValueError(f"Missing printable text: {row['panel']} / {field}")
            if not any(link.get("uri")==row["yale_url"] for link in pages[0].get_links()):
                raise ValueError("Yale source link missing for "+row["panel"])
            if not pages[0].get_images():
                raise ValueError("Photograph missing for "+row["panel"])
            if row["panel"]=="f101v":
                links={link.get("uri") for link in pages[0].get_links()}
                if F101V_LEFT not in links or len(pages[0].get_images())!=2:
                    raise ValueError("One f101v exposure is missing")
        if not doc.get_toc():
            raise ValueError("Missing folio navigation")


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input",type=Path,default=HERE/"regions.csv")
    ap.add_argument("--output",type=Path,default=HERE.parent/"reader-atlas.pdf")
    args=ap.parse_args()
    regions=read(args.input)
    known={p.name for p in ivtff.load("ZL")}
    if set(r["panel"] for r in regions)!=known:
        raise ValueError("Region table must cover every ZL catalogue panel")
    physical=[]
    for s in read(HERE.parent/"baths-text/physical-matter.csv"):
        physical.append(dict(panel="surface-"+s["pdf_page"],section="physical",region=s["physical_surface"],
                             observation=s["observation"],text_region="",reader_message=s["reader_function"],
                             counterreading=s["alternative"],yale_url=s["yale_url"],pdf_page=s["pdf_page"]))
    all_rows=physical[:2]+regions+physical[2:]
    totals=Counter(r["panel"] for r in all_rows)
    first_index={}
    for i,r in enumerate(all_rows):
        first_index.setdefault(r["panel"],i)
    register_fonts()
    # JPEGs are already compressed. Storing binary streams avoids ASCII85 expansion.
    rl_config.useA85 = 0
    args.output.parent.mkdir(parents=True,exist_ok=True)
    c=canvas.Canvas(str(args.output),pagesize=(W,H),pageCompression=1,invariant=1)
    c.setTitle("The Voynich manuscript — A folio-by-folio reader")
    c.setAuthor("Voynich Manuscript Research")
    c.setSubject("Observations, possible reader functions and alternative explanations for every surviving panel")
    samples=sample_map()
    with pymupdf.open(PAPER) as source:
        images=Images(source)
        intro(c,images,regions,len(known),len(regions),first_index)
        indices=defaultdict(int)
        next_page=2
        spans=[]
        for i,r in enumerate(all_rows):
            folio=r["panel"]
            indices[folio]+=1
            surface=r["region"] if r["section"]=="physical" else None
            last=entry(c,images,r,i,indices[folio],totals[folio],next_page,samples.get(folio),surface)
            spans.append((r,next_page,last))
            next_page=last+1
    c.save()
    verify(args.output,spans)
    print(f"Verified {len(regions)} region entries, {len(known)} panels and five physical surfaces "
          f"in {next_page-1} PDF pages ({args.output.stat().st_size/2**20:.2f} MiB).")


if __name__=="__main__":
    main()
