"""Make a facsimile plate of MS 408 f68r3 and Cod.arab. 464, image 52."""
import argparse
import hashlib
import io
import os
import urllib.request
from pathlib import Path

import pymupdf
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ARAB = "https://api.digitale-sammlungen.de/iiif/image/v2/bsb00037026_00052/full/950,/0/default.jpg"
YALE = "https://collections.library.yale.edu/iiif/2/1006196/4780,1110,1550,1050/1150,/0/default.jpg"
SOURCES = (
    ("yale-f68r3.jpg", YALE, "3cf64fb0dbb73df42f857aa3ff63f29d4eb63ba4d02113465c215b4ea208aa31"),
    ("bsb-cod-arab-464-image52.jpg", ARAB, "9b4adedb47f9232a9edd05ee3d5f47b14c0b2d1813800fd02afa7906b194248a"),
)
FONT_DIR = Path(os.environ.get("VOYNICH_FONT_DIR", "/usr/share/fonts/truetype/dejavu"))
RESAMPLE = Image.Resampling.LANCZOS
GREEN, DARK, MUTED = "#205950", "#202b2a", "#4a5a58"


def label(draw,x,y,message,size,bold=False,serif=False,color=DARK):
    family = "DejaVuSerif" if serif else "DejaVuSans"
    filename = family + ("-Bold" if bold else "") + ".ttf"
    font = ImageFont.truetype(str(FONT_DIR / filename),size)
    draw.text((x,y),message,font=font,fill=color)


def put(dest,img,x,y,width,height):
    obj=img.copy()
    obj.thumbnail((width,height),RESAMPLE)
    dest.paste(obj,(x,y))
    return obj.size


def build(output,fetch):
    for name,url,digest in SOURCES:
        path=HERE/name
        if fetch:
            raw=urllib.request.urlopen(url,timeout=45).read()
        else:
            raw=path.read_bytes()
        if hashlib.sha256(raw).hexdigest()!=digest:
            raise ValueError("Unexpected source photograph: "+name)
        if fetch:
            path.write_bytes(raw)
    with Image.open(HERE / SOURCES[0][0]) as im:
        yale=im.convert("RGB")
    with Image.open(HERE / SOURCES[1][0]) as im:
        arab=im.convert("RGB")
    with pymupdf.open(ROOT/"inputs/facsimile/Voynich_Manuscript.pdf") as pdf:
        frame=pdf[122]
        with Image.open(io.BytesIO(pdf.extract_image(frame.get_images()[0][0])["image"])) as im:
            context=im.convert("RGB")
    canvas=Image.new("RGB",(1560,1024),"white")
    dr=ImageDraw.Draw(canvas)
    label(dr,38,19,"MANUSCRIPT COMPARISON",18,bold=True,color=GREEN)
    label(dr,38,48,"Seven drawn stars and two named lunar mansions",43,serif=True)
    dr.line((39,116,1521,116),fill="#afc0b8",width=2)
    label(dr,38,135,"Voynich manuscript, f68r3",29,bold=True)
    label(dr,38,180,"Beinecke MS 408  ·  parchment dated 1404–1438",20,color=MUTED)
    label(dr,820,135,"Al-Qazwīnī, Wonders of Creation",29,bold=True)
    label(dr,820,180,"Munich, Cod.arab. 464  ·  Wasit, Iraq, 1280",20,color=MUTED)
    put(canvas,yale,38,226,733,499)
    label(dr,38,734,"The compact cluster has its own nearby string. A curved line",21)
    label(dr,38,764,"runs from the group toward the face at the wheel’s centre.",21)
    # Separate zoom shows the count without obscuring any star with a numeral.
    cluster=yale.crop((280,95,442,235))
    canvas.paste(cluster.resize((165,143),RESAMPLE),(38,827))
    label(dr,38,977,"Cluster detail",16,color=MUTED)
    # Fixed locator for the rightmost wheel in the original three-panel scan.
    sz=put(canvas,context,232,805,490,166)
    x0,y0=232,805
    dr.rectangle((x0+round(.568*sz[0]),y0+round(.10*sz[1]),
                  x0+round(.928*sz[0]),y0+round(.833*sz[1])),outline="#2c6c67",width=3)
    label(dr,232,977,"The outlined wheel on facsimile page 123.",16,color=MUTED)
    label(dr,820,223,"Third mansion  ·  al-Thurayyā (Pleiades)",25,bold=True,color=GREEN)
    put(canvas,arab.crop((88,292,925,508)),820,271,695,191)
    label(dr,820,475,"Six open circles, four above two. The opening prose",21)
    label(dr,820,505,"also specifies six stars.",21)
    dr.line((820,568,1519,568),fill="#ccd5d0",width=2)
    label(dr,820,601,"Fourth mansion  ·  al-Dabarān",25,bold=True,color=GREEN)
    put(canvas,arab.crop((90,926,925,1136)),820,651,695,185)
    label(dr,820,853,"Seven circles form an arch. This group has a different",21)
    label(dr,820,883,"name on the very same manuscript page.",21)
    label(dr,820,977,"Source images and coordinates accompany this plate.",16,color=MUTED)
    canvas.save(output,quality=91,optimize=True,subsampling=0)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=HERE/"cluster-and-mansions.jpg")
    parser.add_argument("--fetch",action="store_true",help="Refresh both pinned IIIF photographs")
    opts=parser.parse_args()
    build(opts.output,opts.fetch)
