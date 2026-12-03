"""Make anonymous complete-line strips and directly measure dark ink in the tracked PDF."""
import argparse
import csv
import hashlib
import io
import sys
from pathlib import Path

import numpy as np
import pymupdf
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent))
import ivtff

PDF_DIGEST = "4a74ebc44b92b09b93c1461974b1c432b7a62f30bd80ef89bba9517c4bf8224b"
THRESHOLDS = {"low": 0.18, "primary": 0.25, "high": 0.32}


def read(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def write(path, rows):
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


class RasterLine:
    """Piecewise-linear interpolation along the body of a manually located row."""

    def __init__(self, array, landmark, row):
        self.row = row
        self.folio = landmark["folio"]
        self.name = hashlib.sha256(f"levelwise20261201 {self.folio} {row}".encode()).hexdigest()[:6].upper()
        self.array = array
        height, width = array.shape
        native_x = width/int(landmark["survey_width"])
        native_y = height/int(landmark["survey_height"])
        self.knots = np.array(landmark["x_knots"].split(), float)*native_x
        self.y = np.array(landmark[f"row{row}_y"].split(), float)*native_y
        self.pitch = np.array(landmark[f"row{row+1}_y"].split(), float)*native_y - self.y
        self.width = self.knots[-1] - self.knots[0]

    def native_x(self, axis):
        return self.knots[0] + self.width * axis / 1000

    def heights(self, x):
        return np.interp(x,self.knots,self.y), np.interp(x,self.knots,self.pitch)

    def strip(self):
        xs = self.native_x(np.arange(1001))
        body, pitch = self.heights(xs)
        ys = body[None,:] + np.arange(-38,25)[:,None]/55*pitch[None,:]
        pixels = ndimage.map_coordinates(self.array,[ys,np.broadcast_to(xs,ys.shape)],order=1).astype(float)
        background = ndimage.percentile_filter(pixels,85,size=(13,41))
        enhanced = Image.fromarray(np.clip(251-2*(background-pixels),0,255).astype("uint8"))
        sheet = Image.new("RGB",(1041,95),"white")
        sheet.paste(enhanced,(20,3))
        draw = ImageDraw.Draw(sheet)
        for tick in range(0,1001,10):
            draw.line((20+tick,68,20+tick,71+(tick%50==0)*4),fill="black")
            if tick%50==0:
                draw.text((12+tick,76),str(tick),fill="black")
        for x, last in ((3,16),(1024,1036)):
            draw.line((x,41,last,41),fill="#ac3050",width=2)
        return sheet

    def projections(self):
        """Native columns only. Adaptive contrast is estimated independently on each line."""
        left, right = np.floor(self.knots[[0,-1]]).astype(int)
        axes = np.arange(left,right+1)
        body, pitch = self.heights(axes)
        radius = max(3,round(0.60*np.median(pitch)))
        top = max(0,int(np.min(body)-2*radius))
        bottom = min(len(self.array),int(np.max(body)+2*radius)+1)
        tile = self.array[top:bottom,left:right+1].astype(float)
        background = ndimage.percentile_filter(tile,85,size=radius*2+1)
        contrast = background-tile
        depth = np.maximum(1,np.rint(.08*pitch).astype(int))
        mask = abs(np.arange(top,bottom)[:,None]-np.rint(body)[None,:])<=depth[None,:]
        reference = np.quantile(contrast[mask],.90)
        out = {}
        for name,ratio in THRESHOLDS.items():
            threshold=max(5.,ratio*reference)
            ink=contrast>threshold
            labels,_=ndimage.label(ink,structure=np.ones((3,3),int))
            ink &= np.bincount(labels.ravel())[labels]>=max(2,round((np.median(pitch)/18)**2))
            occupied = axes[(ink & mask).any(axis=0)]
            out[name]=(threshold,[(a,b) for a,b in zip(occupied,occupied[1:]) if b-a>=2])
        return out


def registered(a, b, n, slot, line):
    """Return corresponding reader annotations or an explicit ordinal failure."""
    if len(a)==n:
        anchor,other,swapped=a,b,False
    elif len(b)==n:
        anchor,other,swapped=b,a,True
    else:
        return None,None,"neither word count matches IT"
    if not other or abs(len(other)-n)>1:
        return None,None,"second count more than one away"
    base=anchor[slot-1]
    index=min(range(len(other)),key=lambda j:abs(float(other[j]["center"])-float(base["center"])))
    comparison=other[index]
    closest=min(range(len(anchor)), key=lambda j:abs(float(anchor[j]["center"])-float(comparison["center"])))
    if closest!=slot-1:
        return None,None,"centers have competing matches"
    from_left=index==slot-1
    from_right=len(other)-index==n-slot+1
    if not (from_left or from_right) or (len(other)==n and not from_left):
        return None,None,"word ordinal disagrees"
    x1,x2=float(base["center"]),float(comparison["center"])
    _,pitch=line.heights(line.native_x((x1+x2)/2))
    if abs(x1-x2)>max(5,0.4*pitch*1000/line.width):
        return None,None,"center disagreement exceeds tolerance"
    r1,r2=(comparison,base) if swapped else (base,comparison)
    if r1["uncertain"]=="1" or r2["uncertain"]=="1":
        return r1,r2,"reader flagged artwork or ambiguity"
    return r1,r2,""


def measure_line(line, slots, first, second):
    projection = line.projections()
    records=[]
    for slot in slots:
        right = int(slot["right_index"])
        a,b,reason=registered(first,second,len(slots),right,line)
        rec=dict(**slot,strip=line.name,axis_unit_native_px=f"{line.width/1000:.6f}",
                 reader1_count=len(first),reader2_count=len(second),
                 reader1_ordinal="",reader2_ordinal="",reader1_center="",reader2_center="",
                 center_diff_pitches="",native_x="",native_body_y="",line_pitch_native_px="")
        if not int(slot["it_eligible"]):
            reason="IT uncertain or drawing separator"
        if a and b:
            x1,x2=line.native_x(float(a["center"])),line.native_x(float(b["center"]))
            x=(x1+x2)/2
            y,pitch=line.heights(x)
            rec.update(reader1_ordinal=a["ordinal"],reader2_ordinal=b["ordinal"],
                       reader1_center=a["center"],reader2_center=b["center"],
                       center_diff_pitches=f"{abs(x1-x2)/pitch:.3f}",native_x=f"{x:.3f}",
                       native_body_y=f"{y:.3f}",line_pitch_native_px=f"{pitch:.3f}")
        for name,(threshold,runs) in projection.items():
            rec["threshold_"+name]=f"{threshold:.3f}"
            rec["left_"+name]=rec["right_"+name]=rec["gap_"+name]=""
            if reason:
                continue
            candidates=[(max(l+1-x,x-(r-1),0),abs((l+r)/2-x),l,r) for l,r in runs]
            if candidates:
                off,_,l,r=min(candidates)
                if off<=.12*pitch:
                    rec["left_"+name],rec["right_"+name],rec["gap_"+name]=l,r,r-l-1
        rec["pre_review_reason"]=reason or ("" if rec["gap_primary"]!="" else "no bounded local interval")
        records.append(rec)
    return records


def draw_review(sheet, line, rows, excluded=()):
    draw=ImageDraw.Draw(sheet)
    for r in rows:
        if r["gap_primary"]=="":
            continue
        color="#9c2633" if (line.name,str(r["right_index"])) in excluded else "#156452"
        for k in ("left_primary","right_primary"):
            axis=(float(r[k])-line.knots[0])*1000/line.width
            x=20+round(axis)
            for y in (26,49):
                draw.line((x,y,x,y+7),fill=color,width=2)
        center=20+round((float(r["native_x"])-line.knots[0])*1000/line.width)
        draw.text((center-3,0),str(r["right_index"]),fill="#2d3973")
    return sheet


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--measure",action="store_true",help="use the two frozen readings to obtain widths")
    parser.add_argument("--sheets",type=Path,help="save anonymous strips and, with --measure, flanking markers")
    args=parser.parse_args()
    args.output.mkdir(exist_ok=True,parents=True)
    if args.sheets:
        args.sheets.mkdir(exist_ok=True,parents=True)
    source=ROOT/"inputs/facsimile/Voynich_Manuscript.pdf"
    with source.open("rb") as stream:
        if hashlib.file_digest(stream,"sha256").hexdigest()!=PDF_DIGEST:
            raise ValueError("Tracked facsimile differs")
    pages={p.name:p for p in ivtff.load("IT")}
    doc=pymupdf.open(source)
    observed=[]
    if args.measure:
        readers=[read(HERE/name) for name in ("reader-one.csv","second-blind-ratings.csv")]
    slots=[]
    reviewed = []
    if args.measure and args.sheets:
        excluded = {(r["strip"],r["right_index"]) for r in read(HERE/"review-exclusions.csv")}
    for lm in read(HERE/"landmarks.csv"):
        pg=pages[lm["folio"]]
        page=doc[int(lm["scan_page"])-1]
        bitmap=doc.extract_image(page.get_images()[0][0])["image"]
        array=np.array(Image.open(io.BytesIO(bitmap)).convert("RGB").convert("L"))
        para=[l for l in pg.loci if l.kind in ("P0","P1")]
        for number,locus in enumerate(para[:2],1):
            line=RasterLine(array,lm,number)
            rows=[dict(folio=pg.name,locus=locus.number,right_index=i,section=pg.section,
                       hand=pg.variables["H"],quire=ord(pg.quire)-64,
                       phase="development" if pg.name in ("f1r","f75r") else "validation",
                       it_eligible=int(l.clean and r.clean and r.sep=="."))
                  for i,(l,r) in enumerate(zip(locus.tokens,locus.tokens[1:]),1)]
            slots.extend(rows)
            if args.sheets:
                line.strip().save(args.sheets/(line.name+".png"))
            if args.measure:
                line_reads=[sorted((r for r in reader if r["strip"]==line.name),
                                   key=lambda r:int(r["ordinal"])) for reader in readers]
                measured=measure_line(line,rows,*line_reads)
                observed.extend(measured)
                if args.sheets:
                    sheet=draw_review(line.strip(),line,measured,excluded)
                    sheet.save(args.sheets/(line.name+"-review.png"))
                    if (pg.name,number) in {("f1r",2),("f33r",2),("f75r",2),("f94r",2)}:
                        reviewed.append((f"{pg.name}.{locus.number}  |  {line.name}",sheet))
    if reviewed:
        plate=Image.new("RGB",(1041,len(reviewed)*115),"white")
        captions=ImageDraw.Draw(plate)
        for i,(title,sheet) in enumerate(reviewed):
            captions.text((20,i*115),title,fill="#243641")
            plate.paste(sheet,(0,i*115+15))
        plate.save(args.sheets/"line-audit.png")
    doc.close()
    write(args.output/"slots.csv",slots)
    if args.measure:
        write(args.output/"pixels.csv",observed)


if __name__=="__main__":
    main()
