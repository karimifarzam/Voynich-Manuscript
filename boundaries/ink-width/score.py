"""Replay the consensus physical gap table and audit summaries from archived pixel intervals."""
import argparse
import csv
import statistics
from pathlib import Path

HERE=Path(__file__).resolve().parent


def read(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def write(path,rows):
    with path.open("w",newline="") as stream:
        out=csv.DictWriter(stream,fieldnames=rows[0],lineterminator="\n")
        out.writeheader()
        out.writerows(rows)


def median(seq):
    return round(statistics.median(seq),4) if seq else ""


def items(path):
    exclusions={(r["strip"],r["right_index"]):r["reason"] for r in read(HERE/"review-exclusions.csv")}
    readers=[{(r["strip"],r["ordinal"]):r for r in read(HERE/name)}
             for name in ("reader-one.csv","second-blind-ratings.csv")]
    rows=[]
    for r in read(path/"pixels.csv"):
        key=r["strip"],r["right_index"]
        reason=r["pre_review_reason"] or exclusions.get(key,"")
        accepted=not reason
        pitch=float(r["line_pitch_native_px"] or 1)
        measured=r["gap_primary"]
        row={k:r[k] for k in ("folio","locus","right_index","section","hand","quire","phase",
                                "it_eligible","strip","reader1_count","reader2_count","reader1_ordinal",
                                "reader2_ordinal","center_diff_pitches","native_x","native_body_y","line_pitch_native_px")}
        row.update(accepted=int(accepted),reason=reason,gap_native_px=measured if accepted else "",
                   gap_line_heights=round(int(measured)/pitch,5) if accepted else "")
        for variant in ("low","high"):
            gap=r["gap_"+variant]
            overlaps=(gap!="" and measured!="" and
                      min(int(r["right_"+variant]),int(r["right_primary"]))-
                      max(int(r["left_"+variant]),int(r["left_primary"]))>1)
            row["gap_line_heights_"+variant]=round(int(gap)/pitch,5) if accepted and overlaps else ""
        for i,ratings in enumerate(readers,1):
            est=""
            raw=ratings.get((r["strip"],r[f"reader{i}_ordinal"]))
            if raw and accepted:
                span=float(raw["right_edge"])-float(raw["left_edge"])
                est=round(max(0,span*float(r["axis_unit_native_px"])-1)/pitch,5)
            row[f"reader{i}_estimated_gap_pitches"]=est
        rows.append(row)
    if set(exclusions)!={ (r["strip"],r["right_index"]) for r in rows if r["reason"] in exclusions.values() }:
        raise ValueError("A visual exclusion did not match the pre-review table")
    if len(rows)!=103 or len({(r["folio"],r["locus"],r["right_index"]) for r in rows})!=len(rows):
        raise ValueError("Missing or duplicated registered item")
    return rows


def summary(name,part):
    kept=[r for r in part if r["accepted"]]
    return dict(scope=name,all_it_slots=len(part),it_eligible=sum(int(r["it_eligible"]) for r in part),
                accepted=len(kept),accepted_lines=len({(r["folio"],r["locus"]) for r in kept}),
                median_gap_native_px=median([int(r["gap_native_px"]) for r in kept]),
                median_gap_line_heights=median([r["gap_line_heights"] for r in kept]),
                median_abs_reader_center_difference_pitches=median([float(r["center_diff_pitches"]) for r in kept]),
                median_abs_second_width_minus_raster_pitches=median([abs(r["reader2_estimated_gap_pitches"]-r["gap_line_heights"]) for r in kept]),
                low_same_interval=sum(r["gap_line_heights_low"]!="" for r in kept),
                median_low=median([r["gap_line_heights_low"] for r in kept if r["gap_line_heights_low"]!=""]),
                high_same_interval=sum(r["gap_line_heights_high"]!="" for r in kept),
                median_high=median([r["gap_line_heights_high"] for r in kept if r["gap_line_heights_high"]!=""]))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input",type=Path,default=HERE)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    rows=items(args.input)
    groups={"all":rows}
    for field in ("phase","folio"):
        for val in sorted({r[field] for r in rows}):
            groups[val]=[r for r in rows if r[field]==val]
    write(args.output/"widths.csv",rows)
    write(args.output/"coverage.csv",[summary(name,g) for name,g in groups.items()])


if __name__=="__main__":
    main()
