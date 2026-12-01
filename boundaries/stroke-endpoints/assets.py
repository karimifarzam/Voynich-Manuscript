"""Bundle original RGB pixels losslessly and make a captioned plate from the frozen data."""
import argparse
import csv
from pathlib import Path
import zipfile
from PIL import Image,ImageDraw,ImageFont

HERE=Path(__file__).resolve().parent


def indexed(path):
    with path.open(newline="") as stream:
        return {r["blind_id"]:r for r in csv.DictReader(stream)}


def make(sheets,output):
    output.mkdir(exist_ok=True,parents=True)
    with zipfile.ZipFile(output/"native-rasters.zip","w") as archive:
        for f in sorted((sheets/"native").glob("*.png")):
            record=zipfile.ZipInfo(f.name,(2026,12,1,0,0,0))
            record.external_attr=0o644<<16
            archive.writestr(record,f.read_bytes(),compress_type=zipfile.ZIP_STORED)
    rows=indexed(HERE/"endpoints.csv")
    readers=[indexed(HERE/f"reader-{s}.csv") for s in ("one","two")]
    captions=[
        ("077D43","Both editions join"),("B01124","IT splits, ZL joins"),
        ("4A3D71","Both editions split"),("30ABFB","IT splits, ZL marks doubt"),
        ("FCBD6F","IT splits, ZL joins"),("F7BDDB","Both readers unable to locate")]
    w,h=325,186
    plate=Image.new("RGB",(w*3,h*2),"white");draw=ImageDraw.Draw(plate)
    small=ImageFont.load_default(size=14);big=ImageFont.load_default(size=16)
    for i,(key,caption) in enumerate(captions):
        r=rows[key]
        ox=w*(i%3);oy=h*(i//3)
        with Image.open(sheets/"native"/(key+".png")) as image:
            tile=image.resize((289,120),Image.Resampling.BILINEAR)
        plate.paste(tile,(ox+16,oy+26))
        draw.text((ox+16,oy+4),f"{r['folio']}.{r['locus']}  ·  cut {r['cut']}  ·  {r['left_unit']} | {r['right_unit']}",font=big,fill="#192b38")
        for reader,up,color in zip(readers,(True,False),("#286188","#9b4724")):
            a=reader[key]
            if a["status"] not in ("separate","contact"):
                continue
            for field in ("left","right"):
                x=ox+16+round(float(a[field])*288/100)
                top=oy+26+(41 if up else 68)
                draw.line((x,top,x,top+10),fill=color,width=2)
        label=f"{float(r['width_pitches']):.3f} pitches" if r["width_pitches"] else "no width"
        draw.text((ox+16,oy+151),caption,font=small,fill="#253742")
        draw.text((ox+16,oy+168),label,font=small,fill="#253742")
    plate.save(output/"examples.png")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sheets",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    make(args.sheets,args.output)
