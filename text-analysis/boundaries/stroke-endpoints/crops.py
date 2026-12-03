"""Extract anonymized endpoint tiles and native, unmarked source crops from the tracked PDF."""
import argparse
import csv
import hashlib
import io
from pathlib import Path

import numpy as np
import pymupdf
from PIL import Image,ImageDraw
from scipy import ndimage

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]


def read(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def write(path,rows):
    with path.open("w",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=rows[0],lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def anon(row):
    raw=f"concealed ink cuts v1 {row['folio']}:{row['locus']}:{row['cut']}"
    return hashlib.sha256(raw.encode()).hexdigest()[:6].upper()


def score_native(tile,cy,xmid,pitch):
    """Threshold sensitivity in the nominated horizontal band; do not assume a word split."""
    pixels=np.array(tile.convert("L"),dtype=float)
    radius=max(5,round(.37*pitch))
    bg=ndimage.percentile_filter(pixels,85,size=radius*2+1)
    contrast=bg-pixels
    half=max(1,round(.08*pitch))
    band=slice(cy-half,cy+half+1)
    reference=np.quantile(contrast[band],.9)
    output={}
    for suffix,factor in (("low",.18),("primary",.25),("high",.32)):
        mask=contrast>max(5,reference*factor)
        labels,_=ndimage.label(mask,structure=np.ones((3,3),int))
        mask &= np.bincount(labels.ravel())[labels]>=max(2,round((pitch/18)**2))
        occupied=np.flatnonzero(mask[band].any(axis=0))
        runs=[(max(a+1-xmid,xmid-(b-1),0),abs((b+a)/2-xmid),a,b) for a,b in zip(occupied,occupied[1:]) if b-a>=2]
        val=""
        if runs:
            off,_,a,b=min(runs)
            if off<=.2*pitch:
                val=b-a-1
        output["raster_"+suffix+"_px"]=val
    return output


def build(dest,sheets):
    dest.mkdir(exist_ok=True,parents=True)
    for d in ("blind","native"):
        (sheets/d).mkdir(exist_ok=True,parents=True)
    source=ROOT/"inputs/facsimile/Voynich_Manuscript.pdf"
    with source.open("rb") as stream:
        if hashlib.file_digest(stream,"sha256").hexdigest()!="4a74ebc44b92b09b93c1461974b1c432b7a62f30bd80ef89bba9517c4bf8224b":
            raise ValueError("Unexpected facsimile")
    doc=pymupdf.open(source)
    sites=read(HERE/"sites.csv")
    rows=[]
    line_views=[]
    for line in read(HERE/"lines.csv"):
        page=doc[int(line["pdf_page"])-1]
        raw=doc.extract_image(page.get_images()[0][0])["image"]
        im=Image.open(io.BytesIO(raw)).convert("RGB")
        sx,sy=im.width/int(line["survey_w"]),im.height/int(line["survey_h"])
        knots=np.array(line["x_knots"].split(),float)
        yy=np.array(line["y_body"].split(),float);next_y=np.array(line["y_next"].split(),float)
        for site in (r for r in sites if r["folio"]==line["folio"]):
            key=anon(site)
            info=dict(blind_id=key,folio=site["folio"],locus=site["locus"],cut=site["cut"],
                      native_x="",native_body_y="",pitch_native_px="",crop_left="",crop_top="",crop_width="",
                      crop_height="",raster_low_px="",raster_primary_px="",raster_high_px="")
            rows.append(info)
            if not site["survey_x"]:
                continue
            s=float(site["survey_x"])
            center=round(s*sx);cy=round(np.interp(s,knots,yy)*sy)
            pitch=np.interp(s,knots,next_y-yy)*sy
            half_width=max(10,round(1.40*pitch)); half_height=round(.68*pitch)
            left=center-half_width;top=cy-half_height
            tile=im.crop((left,top,center+half_width+1,cy+half_height+1))
            tile.save(sheets/"native"/(key+".png"))
            # The axis 0–100 covers the first through last original pixel center.
            w,h=281,117
            roi=tile.convert("L")
            arr=np.array(roi,dtype=float)
            bg=ndimage.percentile_filter(arr,85,size=max(7,round(.58*pitch))|1)
            contrast=Image.fromarray(np.clip(249-2*(bg-arr),0,255).astype("uint8"))
            sheet=Image.new("RGB",(321,164),"white")
            sheet.paste(contrast.resize((w,h),Image.Resampling.BILINEAR),(20,12))
            draw=ImageDraw.Draw(sheet)
            draw.line((160,3,160,12),fill="#a61d35",width=2)
            draw.line((160,128,160,134),fill="#a61d35",width=2)
            draw.line((8,70,17,70),fill="#a61d35",width=2);draw.line((304,70,313,70),fill="#a61d35",width=2)
            for v in range(0,101,5):
                px=20+round(v*280/100)
                draw.line((px,134,px,138+2*(v%10==0)),fill="black")
                if v%10==0:draw.text((px-5,142),str(v),fill="black")
            sheet.save(sheets/"blind"/(key+".png"))
            info.update(native_x=center,native_body_y=cy,pitch_native_px=f"{pitch:.4f}",crop_left=left,
                        crop_top=top,crop_width=tile.width,crop_height=tile.height,
                        **score_native(tile,half_height,half_width,pitch))
        # Full row with its neighbouring rows retained, so each cut can be checked in context.
        x0=round(sx*(min(knots)-4)); x1=round(sx*(max(knots)+4))
        y0=round(sy*(min(yy)-18)); y1=round(sy*(max(next_y)+5))
        window=im.crop((x0,y0,x1,y1))
        ratio=min(1.25,1040/window.width)
        width,height=round(window.width*ratio),round(window.height*ratio)
        view=Image.new("RGB",(1060,height+24),"white")
        view.paste(window.resize((width,height)),(10,22))
        draw=ImageDraw.Draw(view)
        draw.text((10,2),f"{line['folio']}.{line['locus']}   native scan page {line['pdf_page']}",fill="#263a45")
        for s in (a for a in sites if a["folio"]==line["folio"] and a["survey_x"]):
            x=float(s["survey_x"])
            px=10+round((x*sx-x0)*ratio)
            py=22+round((float(np.interp(x,knots,yy))*sy-y0)*ratio)
            draw.line((px,py-18,px,py-6),fill="#a12535",width=2)
            draw.text((px-4,py-31),s["cut"],fill="#772034")
        line_views.append(view)
    combined=Image.new("RGB",(1060,sum(a.height for a in line_views)),"white")
    offset=0
    for part in line_views:
        combined.paste(part,(0,offset))
        offset+=part.height
    combined.save(sheets/"registered-lines.png")
    doc.close()
    write(dest/"registration.csv",rows)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--sheets",type=Path,required=True)
    args=parser.parse_args()
    build(args.output,args.sheets)
