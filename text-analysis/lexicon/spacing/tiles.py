"""Rebuild anonymized clips and local scan scale from the pinned unmarked photographs."""
import argparse
import csv
import hashlib
import io
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
COMMIT = "895307e3c8d5fbb5ccb3fe18e0bfc1f73174afbf"


def digest(s):
    return hashlib.sha256(s.encode()).hexdigest()


def selected():
    with (ROOT/"inputs/reader-spaces/items.csv").open(newline="") as f:
        source=list(csv.DictReader(f))
    benchmark=sorted((r for r in source if r["case"]=="or-aiin"),
                     key=lambda r:digest("width-benchmark-1 "+r["clip"]))[:12]
    return benchmark+[r for r in source if r["case"]!="or-aiin"]


def local_pitch(img,cx,cy):
    arr=np.array(img.convert("L"),dtype=float)
    h,w=arr.shape
    band=arr[:,max(0,round(cx-.18*w)):min(w,round(cx+.18*w))]
    bg=ndimage.percentile_filter(band,85,size=(13,23))
    ink=np.maximum(0,bg-band)
    mass=ndimage.gaussian_filter1d(np.minimum(ink,100).mean(axis=1),max(2,.012*h))
    def peak(lo,hi):
        idx=np.arange(max(0,round(lo)),min(h,round(hi)+1))
        return int(idx[np.argmax(mass[idx])])
    y=peak(cy-h*.09,cy+h*.09)
    up=peak(y-.32*h,y-.11*h)
    down=peak(y+.11*h,y+.32*h)
    d1,d2=y-up,down-y
    valid=(min(d1,d2)/max(d1,d2)>=.6 and mass[up]>=.20*mass[y] and mass[down]>=.20*mass[y])
    return y,up,down,(down-up)/2,valid


def make(rows,raw_zip,out,extras=False):
    out.mkdir(exist_ok=True,parents=True)
    (out/"blind").mkdir(exist_ok=True)
    archive=zipfile.ZipFile(raw_zip)
    index=[]
    for r in rows:
        clip=r["clip"]
        site=r.get("site",clip)
        name=digest(("another patch array " if extras else "blind glyph flanks alpha ")+site)[:6].upper()
        data=archive.read(clip+".jpg")
        img=Image.open(io.BytesIO(data)).convert("RGB")
        w,h=img.size
        if (w,h)!=(int(r["image_w"]),int(r["image_h"])): raise ValueError("Image size differs")
        # All source photographs center the rectangle containing the designated mark.
        cx,cy=int(r.get("cx",round((w-1)/2))),int(r.get("cy",round((h-1)/2)))
        bound_x=round(w*.067);bound_y=round(h*.135)
        tile=img.crop((cx-bound_x,cy-bound_y,cx+bound_x+1,cy+bound_y+1))
        disp=tile.resize((281,135),Image.Resampling.BILINEAR)
        sheet=Image.new("RGB",(321,181),"white");sheet.paste(disp,(20,15))
        dr=ImageDraw.Draw(sheet)
        dr.line((160,4,160,14),fill="#a62736",width=2);dr.line((160,150,160,157),fill="#a62736",width=2)
        dr.line((6,82,17,82),fill="#a62736",width=2);dr.line((304,82,315,82),fill="#a62736",width=2)
        for tick in range(0,101,5):
            x=20+round(tick*280/100)
            dr.line((x,155,x,159+2*(tick%10==0)),fill="black")
            if tick%10==0:dr.text((x-5,163),str(tick),fill="black")
        sheet.save(out/"blind"/(name+".png"))
        center,up,down,pitch,valid=local_pitch(img,cx,cy)
        index.append(dict(blind_id=name,site=site,clip=clip,case=r["case"],folio=r["folio"],line=r["line"],
                          source_sha256=hashlib.sha256(data).hexdigest(),crop_center_x=cx,crop_center_y=cy,
                          crop_width=tile.width,crop_height=tile.height,pitch_up_row=up,pitch_center_row=center,
                          pitch_down_row=down,pitch_clip_px=pitch,pitch_qc_pass=int(valid)))
    with (out/"image-index.csv").open("w",newline="") as st:
        wr=csv.DictWriter(st,fieldnames=index[0],lineterminator="\n");wr.writeheader();wr.writerows(index)


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output",type=Path,required=True)
    ap.add_argument("--images",type=Path,required=True)
    ap.add_argument("--extras",action="store_true")
    args=ap.parse_args()
    rows=selected()
    if args.extras:
        lookup={r["clip"]:r for r in rows}
        decoys=sorted(rows,key=lambda r:digest("add control masking "+r["clip"]))[:4]
        rows=decoys+[dict(lookup["c54"],site="A78",cx=617,cy=193,line="27"),
                     dict(lookup["c55"],site="A81",cx=616,cy=82,line="18")]
    make(rows,args.images,args.output,args.extras)
