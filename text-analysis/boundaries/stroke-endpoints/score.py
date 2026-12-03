"""Verify all IT/ZL cut locations, combine sealed reader ratings, and summarize physical widths."""
import argparse
import csv
import statistics
import sys
from collections import Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import ivtff


def read(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def write(path,rows):
    with path.open("w",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=rows[0],lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def md(values):
    vals=[float(v) for v in values if v!=""]
    return round(statistics.median(vals),4) if vals else ""


def cuts(line):
    text=""
    above={}
    slots=[]
    for token in line.tokens:
        if slots:
            above[len(text)]=token.sep
        slots.extend([token.index]*len(token.text))
        text+=token.text
    return text,above,slots


def verify(sites):
    editions=[{p.name:p for p in ivtff.load(ed)} for ed in ("IT","ZL")]
    output={}
    for lm in read(HERE/"lines.csv"):
        folio=lm["folio"]
        nl=int(lm["locus"])
        lines=[next(l for l in pages[folio].loci if l.number==nl) for pages in editions]
        (a,x,i),(b,y,z)=map(cuts,lines)
        if a!=b:
            raise ValueError(f"Glyph streams disagree on {folio}.{nl}")
        offsets=set(x)|set(y)
        word_start=0
        for token in lines[0].tokens:
            pos=word_start+len(token.units[0])
            if token.clean and len(token.units)>=2 and pos not in offsets:
                offsets.add(pos)
                break
            word_start+=len(token.text)
        group=[s for s in sites if s["folio"]==folio]
        assert {int(s["cut"]) for s in group}==offsets
        for s in group:
            cut=int(s["cut"])
            assert s["full_line_eva"]==a and (s["it"],s["zl"])==(x.get(cut,"joined"),y.get(cut,"joined"))
            assert a[:cut].endswith(s["left_unit"]) and a[cut:].startswith(s["right_unit"])
            output[folio,cut]=dict(it_left_index=i[cut-1],it_right_index=i[cut],
                                       zl_left_index=z[cut-1],zl_right_index=z[cut])
    return output


def combine(image,a,b):
    keys=("consensus","width_native_px","width_pitches","center_diff_pitches","max_edge_diff_pitches")
    vals=dict(zip(keys,("locator excluded","","","","")))
    if a is None or b is None:
        return vals
    if a["status"]!=b["status"] or a["status"] not in ("separate","contact"):
        vals["consensus"]="not jointly definite"
        return vals
    scale=(int(image["crop_width"])-1)/100
    pitch=float(image["pitch_native_px"])
    left=[float(v["left"]) for v in (a,b)]
    right=[float(v["right"]) for v in (a,b)]
    mids=[(u+v)/2 for u,v in zip(left,right)]
    mid_diff=abs(mids[1]-mids[0])*scale/pitch
    edge_diff=max(abs(left[0]-left[1]),abs(right[0]-right[1]))*scale/pitch
    vals.update(center_diff_pitches=round(mid_diff,5),max_edge_diff_pitches=round(edge_diff,5))
    if mid_diff>.13 or edge_diff>.2:
        vals["consensus"]="endpoint disagreement"
        return vals
    width=max(0,(statistics.mean(right)-statistics.mean(left))*scale-1)
    if a["status"]=="contact":
        width=0
    vals.update(consensus=a["status"],width_native_px=round(width,3),width_pitches=round(width/pitch,5))
    return vals


def result(input_dir):
    sites=read(HERE/"sites.csv")
    slot_map=verify(sites)
    pics={(r["folio"],r["cut"]):r for r in read(input_dir/"registration.csv")}
    first,second=({r["blind_id"]:r for r in read(HERE/f"reader-{k}.csv")} for k in ("one","two"))
    expected={r["blind_id"] for r in pics.values() if r["native_x"]!=""}
    assert set(first)==set(second)==expected
    rows=[]
    for site in sites:
        reg=pics[site["folio"],site["cut"]]
        key=reg["blind_id"]
        a,b=first.get(key),second.get(key)
        pos=slot_map[site["folio"],int(site["cut"])]
        vals=combine(reg,a,b)
        row=dict(blind_id=key, **{k:site[k] for k in ("folio","locus","cut","it","zl","group","left_unit","right_unit")},
                 **pos,reader_one=a["status"] if a else "",reader_two=b["status"] if b else "",**vals,
                 pitch_native_px=reg["pitch_native_px"])
        for k in ("low","primary","high"):
            val=reg["raster_"+k+"_px"]
            row["raster_"+k+"_pitches"]=round(float(val)/float(reg["pitch_native_px"]),5) if val!="" else ""
        rows.append(row)
    return rows


def summarize(scope,rows):
    keep=[r for r in rows if r["width_pitches"]!=""]
    delta=[abs(r["raster_primary_pitches"]-r["width_pitches"]) for r in keep if r["raster_primary_pitches"]!=""]
    return dict(scope=scope,registered=len(rows),presented=sum(bool(r["reader_one"]) for r in rows),
                accepted=len(keep),separate=sum(r["consensus"]=="separate" for r in rows),
                agreed_contacts=sum(r["consensus"]=="contact" for r in rows),
                narrow_at_most_quarter=sum(r["width_pitches"]<=.25 for r in keep),
                median_native_px=md(r["width_native_px"] for r in keep),median_pitches=md(r["width_pitches"] for r in keep),
                primary_raster_n=len(delta),median_abs_raster_diff_pitches=md(delta))


def controls(rows):
    pairs=[]
    for r in rows:
        if r["group"]!="disputed" or r["width_pitches"]=="":
            continue
        candidates=[s for s in rows if s["folio"]==r["folio"] and s["locus"]==r["locus"]
                    and s["group"]=="agreed_space" and s["width_pitches"]!=""]
        if not candidates:
            continue
        s=min(candidates,key=lambda s:(abs(int(s["cut"])-int(r["cut"])),int(s["cut"])))
        shape=(r["left_unit"],r["right_unit"])
        same=[t["blind_id"] for t in candidates if shape==(t["left_unit"],t["right_unit"])]
        pairs.append(dict(folio=r["folio"],disputed_id=r["blind_id"],ordinary_id=s["blind_id"],
                          disputed_pitches=r["width_pitches"],ordinary_pitches=s["width_pitches"],
                          signed_difference=round(r["width_pitches"]-s["width_pitches"],5),
                          exact_shape_ordinary_ids=" ".join(same)))
    return pairs


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input",type=Path,default=HERE)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args();args.output.mkdir(parents=True,exist_ok=True)
    rows=result(args.input)
    groups={"all":rows}
    for col in ("group","folio"):
        for val in sorted({r[col] for r in rows}):
            groups[val]=[r for r in rows if r[col]==val]
    groups["disputed_joined_in_one"]=[r for r in rows if r["group"]=="disputed" and "joined" in (r["it"],r["zl"])]
    groups["disputed_space_vs_doubtful"]=[r for r in rows if r["group"]=="disputed" and "joined" not in (r["it"],r["zl"])]
    write(args.output/"endpoints.csv",rows)
    write(args.output/"coverage.csv",[summarize(name,part) for name,part in groups.items()])
    matched=controls(rows)
    write(args.output/"same-line-controls.csv",matched)


if __name__=="__main__":
    main()
