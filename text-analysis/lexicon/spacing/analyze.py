"""Replay exact-flank matches and masked endpoint measurements from tracked CSVs."""
import argparse
import csv
import itertools
import re
import sys
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from fractions import Fraction
from pathlib import Path
from statistics import correlation, mean

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "text-analysis/boundaries"))
import ivtff


def read(path):
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle))


def save(out, name, rows):
    with (out / name).open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def rounded(x):
    return round(float(x), 6)


def classify(zl, it):
    if zl == it == "joined":
        return "J"
    if zl == it == "space":
        return "S"
    if "uncertain" in (zl, it) or zl != it:
        return "D"
    raise ValueError((zl, it))


def hist_pair(kind, anchor, d, s):
    return dict(design=kind, stratum=anchor, d_id=d["clip"], s_id=s["clip"],
                d_locus=d["locus"], s_locus=s["locus"], d_zl=d["zl_class"],
                d_it=d["it_reading"], d_ink_px=d["ink_px"], s_ink_px=s["ink_px"],
                difference_px=rounded(d["width"] - s["width"]),
                d_two_share=d["reader_two_share"], s_two_share=s["reader_two_share"])


def reassigned_differences(sites, positives):
    for chosen in itertools.combinations(range(len(sites)), positives):
        yield mean(r["width"] for i,r in enumerate(sites) if i in chosen) - mean(
            r["width"] for i,r in enumerate(sites) if i not in chosen)


def permutation_summary(design, groups, ds, ss, pairs, universe):
    used_d = {r["d_id"] for r in pairs}
    used_s = {r["s_id"] for r in pairs}
    observed = mean(mean(r["width"] for r in d) - mean(r["width"] for r in s)
                    for d,s in groups)
    ref = list(universe)
    extremes = sum(abs(sum(t)/len(t)) >= abs(observed) for t in ref)
    diffs = [r["difference_px"] for r in pairs]
    return dict(design=design, strata=len(groups), pairs=len(pairs),
                disputed_used=len(used_d), ordinary_used=len(used_s),
                disputed_unmatched=len(ds)-len(used_d), ordinary_unmatched=len(ss)-len(used_s),
                both_joined_outside_comparison=10, lower=sum(v<0 for v in diffs),
                ties=diffs.count(0), higher=sum(v>0 for v in diffs),
                macro_difference_source_px=rounded(observed), extreme=extremes,
                permutations=len(ref), two_sided_ref=rounded(extremes/len(ref)))


def historical(loci):
    h = read(ROOT/"text-analysis/boundaries/reader-spaces/crosswalk.csv")
    for r in h:
        p,line=loci["IT"][r["folio"],int(r["line"])]
        r.update(group=classify(r["zl_class"],r["it_reading"]), width=Fraction(r["ink_px"]),
                 section=p.section, hand=line.hand, locus=line.ident)
    ds=[r for r in h if r["group"]=="D"]
    ss=[r for r in h if r["group"]=="S"]
    pairs,summary=[],[]
    for field in ("folio","leaf"):
        groups=[]
        comparisons=[]
        permutations=[]
        for key in sorted({r[field] for r in ds} & {r[field] for r in ss}):
            d=[r for r in ds if r[field]==key]
            s=[r for r in ss if r[field]==key]
            groups.append((d,s))
            comparisons.extend(hist_pair(field,key,a,b) for a,b in itertools.product(d,s))
            permutations.append(list(reassigned_differences(d+s,len(d))))
        pairs.extend(comparisons)
        summary.append(permutation_summary(field,groups,ds,ss,comparisons,itertools.product(*permutations)))
    for label,eligible_d in (("disjoint_hand_section",ds),
                             ("disjoint_hand_section_without_f31v5",[r for r in ds if r["clip"]!="c04"])):
        edges=sorted(((d,s) for d,s in itertools.product(eligible_d,ss)
                      if (d["hand"],d["section"])==(s["hand"],s["section"]) and d["leaf"]!=s["leaf"]),
                     key=lambda pair:(pair[0]["quire"]!=pair[1]["quire"],
                                      abs(int(pair[0]["leaf"])-int(pair[1]["leaf"])),
                                      pair[0]["clip"],pair[1]["clip"]))
        used=set()
        comparisons=[]
        groups=[]
        values=[]
        for d,s in edges:
            leaves={d["leaf"],s["leaf"]}
            if leaves & used:
                continue
            used |= leaves
            groups.append(([d],[s]))
            values.append(d["width"]-s["width"])
            comparisons.append(hist_pair(label, d["hand"]+"/"+d["section"],d,s))
        pairs.extend(comparisons)
        summary.append(permutation_summary(label,groups,eligible_d,ss,comparisons,
                                          itertools.product(*[(x,-x) for x in values])))
    return pairs,summary


SEPS = {".":"space",",":"uncertain","^":"start","-":"drawing"}


def cut_info(line, pos):
    seq = "".join(t.text for t in line.tokens)
    bounds = {m.end() for m in ivtff.UNIT.finditer(seq)}
    if pos not in bounds:
        raise ValueError((line.ident,pos))
    sep = "joined"
    start = 0
    for token in line.tokens:
        if start < pos <= start+len(token.text):
            left_index=token.index
        if start == pos:
            sep=SEPS[token.sep]
        start+=len(token.text)
    edge=ivtff.last_unit(seq[:pos])+">"+ivtff.first_unit(seq[pos:])
    return edge,sep,left_index


def inspect_cut(p,l,zlspot,loci):
    z=loci["ZL"][p,int(l)][1]
    i=loci["IT"][p,int(l)][1]
    t=re.fullmatch(r"w(\d+)(?::(\d+))?",zlspot)
    idx=int(t[1])
    offset=int(t[2]) if t[2] else len(z.tokens[idx].text)
    cut=sum(len(t.text) for t in z.tokens[:idx])+offset
    zseq="".join(t.text for t in z.tokens)
    iseq="".join(t.text for t in i.tokens)
    # Search equal runs first for both flanks, then for the right flank alone.
    # The latter retains an explicit mismatch at c58, ZL s versus IT r.
    blocks=SequenceMatcher(None,zseq,iseq,autojunk=False).get_matching_blocks()
    b=next((b for b in blocks if b.a<cut<b.a+b.size),None)
    if b is None:
        b=next(b for b in blocks if b.a<=cut<b.a+b.size)
    icut=cut-b.a+b.b
    ze,zsep,zi=cut_info(z,cut)
    ie,isep,ii=cut_info(i,icut)
    return dict(zl_edge=ze,it_edge=ie,zl_reading=zsep,it_reading=isep,zl_left_index=zi,
                it_left_index=ii,zl_locus_char_cut=cut,it_locus_char_cut=icut,
                group=classify(zsep,isep))


def ratings(extra):
    suffix="-extra" if extra else ""
    tables=[read(HERE/("reader-"+name+suffix+".csv")) for name in ("one","two")]
    return [{r["blind_id"]:r for r in t} for t in tables]


def consensus(rec,a,b):
    pitch=float(rec["pitch_clip_px"]);scale=(int(rec["crop_width"])-1)/100
    widths={k:"" for k in ("one_px","two_px","consensus_clip_px","consensus_pitch")}
    for name,r in (("one_px",a),("two_px",b)):
        if r["status"]=="separate":
            widths[name]=rounded(max(0,(int(r["right"])-int(r["left"]))*scale-1))
    if a["status"]==b["status"]=="contact":
        return dict(widths,one_px=0,two_px=0,consensus_clip_px=0,consensus_pitch=0,status="contact")
    if a["status"]!=b["status"] or a["status"]!="separate":
        return dict(widths,status="unresolved")
    diffs=[(int(a[field])-int(b[field]))*scale for field in ("left","right")]
    if max(map(abs,diffs))>.20*pitch or abs(mean(diffs))>.13*pitch:
        return dict(widths,status="endpoints disagree")
    width=mean((widths["one_px"],widths["two_px"]))
    return dict(widths,consensus_clip_px=rounded(width),
                consensus_pitch=rounded(width/pitch) if rec["pitch_qc_pass"]=="1" else "",
                status="accepted" if rec["pitch_qc_pass"]=="1" else "accepted; pitch failed")


def fresh(loci):
    source={r["clip"]:r for r in read(ROOT/"inputs/reader-spaces/items.csv")}
    out=[]
    for extra in (False,True):
        ix=read(HERE/("extra-index.csv" if extra else "image-index.csv"))
        a,b=ratings(extra)
        for v in ix:
            name,clip=v["site"],v["clip"]
            if extra and name==clip:
                continue # masking repeats carry no statistical weight
            src=source[clip]
            spot={"A78":"w7","A81":"w2"}.get(name,src["spot"])
            item=inspect_cut(v["folio"],v["line"],spot,loci)
            if not extra: assert item["zl_reading"]==src["zl_class"], (name,item)
            role="adjacent control" if extra else "benchmark" if src["gap_px"] else "fresh survey target"
            first,second=a[v["blind_id"]],b[v["blind_id"]]
            measure=consensus(v,first,second)
            out.append(dict(site=name,role=role,image_clip=clip,folio=v["folio"],line=v["line"],
                            zl_spot=spot,case=v["case"],**item,
                            human_gap_px=src["gap_px"] if not extra else "",
                            human_two_share=src["share_two"] if not extra else "",
                            blind_id=v["blind_id"],one_status=first["status"],two_status=second["status"],
                            pitch_px=v["pitch_clip_px"],pitch_qc_pass=v["pitch_qc_pass"],**measure))
    return out


def rank(values):
    return [1+sum(x<t for x in values)+(values.count(t)-1)/2 for t in values]


def spearman(rows,a,b):
    return rounded(correlation(rank([float(r[a]) for r in rows]),rank([float(r[b]) for r in rows])))


def fresh_comparisons(data):
    rows=[r for r in data if r["role"]!="benchmark"]
    pairs=[]
    checks=[]
    for d in rows:
        if d["group"]!="D": continue
        for s in rows:
            if s["group"]!="S" or s["folio"]!=d["folio"] or s["case"]!=d["case"]: continue
            exact=len({d["zl_edge"],d["it_edge"],s["zl_edge"],s["it_edge"]})==1
            diffs={}
            for key in ("consensus_clip_px","consensus_pitch","human_two_share"):
                diffs[key]=rounded(float(d[key])-float(s[key])) if exact and d[key]!="" and s[key]!="" else ""
            pairs.append(dict(d_id=d["site"],s_id=s["site"],face=d["folio"],d_zl_edge=d["zl_edge"],
                              d_it_edge=d["it_edge"],s_zl_edge=s["zl_edge"],s_it_edge=s["it_edge"],
                              exact=int(exact),d_clip_px=d["consensus_clip_px"],s_clip_px=s["consensus_clip_px"],
                              d_pitch=d["consensus_pitch"],s_pitch=s["consensus_pitch"],
                              difference_clip_px=diffs["consensus_clip_px"],difference_pitch=diffs["consensus_pitch"],
                              difference_human_two_share=diffs["human_two_share"]))
    def check(k,v):
        checks.append({"measure":k,"value":v})
    for role in ("benchmark","fresh survey target","adjacent control"):
        rr=[r for r in data if r["role"]==role]
        check(role+" all",len(rr))
        check(role+" physical consensus",sum(r["consensus_clip_px"]!="" for r in rr))
        check(role+" pitch consensus",sum(r["consensus_pitch"]!="" for r in rr))
    rr=[r for r in data if r["role"]=="benchmark" and r["consensus_clip_px"]!=""]
    check("human vs consensus clip px Spearman",spearman(rr,"human_gap_px","consensus_clip_px"))
    for feature in ("difference_clip_px","difference_pitch"):
        diffs=[Fraction(str(r[feature])) for r in pairs if r[feature]!=""]
        ref=list(itertools.product(*[(x,-x) for x in diffs]))
        check(feature+" measured pairs",len(diffs))
        check(feature+" lower",sum(d<0 for d in diffs))
        check(feature+" tied",diffs.count(0))
        check(feature+" higher",sum(d>0 for d in diffs))
        if diffs:
            check(feature+" mean",rounded(mean(diffs)))
            check(feature+" two-sided sign-flip ref",rounded(sum(abs(sum(t))>=abs(sum(diffs)) for t in ref)/len(ref)))
    return pairs,checks


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=HERE)
    out=parser.parse_args().output
    out.mkdir(exist_ok=True,parents=True)
    loci={k:{(p.name,l.number):(p,l) for p in ivtff.load(k) for l in p.loci} for k in ("ZL","IT")}
    pairs,summary=historical(loci)
    measurements=fresh(loci)
    new,checks=fresh_comparisons(measurements)
    for name,table in (("historical-matches",pairs),("historical-summary",summary),("fresh-sites",measurements),
                       ("fresh-matches",new),("checks",checks)):
        save(out,name+".csv",table)


if __name__=="__main__":
    main()
