"""Compare each diagram's agreed caption spellings with its own and matched prose."""

import argparse
import csv
import itertools
import math
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[2] / "text-analysis"))
from boundaries import ivtff

EDS = ("IT","ZL")


@dataclass
class Panel:
    name: str
    leaf: str
    side: str
    order: int
    stratum: tuple
    labels: dict
    prose: dict


def read_edition(ed):
    outcome = {}
    for order,p in enumerate(ivtff.load(ed)):
        labels = {}
        prose = defaultdict(list)
        for l in p.loci:
            if l.kind.startswith("L") and len(l.tokens)==1 and l.tokens[0].clean:
                labels[l.ident]=l.tokens[0].text
            elif l.kind in ("P0","P1"):
                for t in l.tokens:
                    if t.clean:
                        prose[t.text].append(f"{l.ident}:{t.index}")
        matrix=(p.quire,p.section,p.variables.get("H",""),p.language)
        outcome[p.name]=(order,p.leaf,matrix,labels,prose)
    return outcome


def panels():
    eds={ed:read_edition(ed) for ed in EDS}
    eligible=[]
    for name,(order,leaf,stratum,zlabels,zprose) in eds["ZL"].items():
        if name not in eds["IT"]:
            continue
        _,_,itstratum,ilabels,iprose=eds["IT"][name]
        agree=defaultdict(list)
        for locus,word in zlabels.items():
            if ilabels.get(locus)==word:
                agree[word].append(locus)
        if not agree or min(sum(map(len,p.values())) for p in (zprose,iprose))<20:
            continue
        if stratum!=itstratum:
            raise ValueError(f"Edition disagreement in matching variables for {name}")
        side=re.match(r"f\d+([rv])",name).group(1)
        eligible.append(Panel(name,leaf,side,order,stratum,dict(agree),{"ZL":zprose,"IT":iprose}))
    return eligible


def select(eligible):
    def choose(items):
        return min(items,key=lambda p:(-len(p.labels),p.order))
    leaves=defaultdict(list)
    for p in eligible:
        leaves[p.leaf].append(p)
    national=defaultdict(list)
    facing=[]
    for leaf,opts in leaves.items():
        p=choose(opts)
        national[p.stratum].append(p)
        for st in dict.fromkeys(x.stratum for x in opts):
            rectos=[x for x in opts if x.stratum==st and x.side=="r"]
            versos=[x for x in opts if x.stratum==st and x.side=="v"]
            if rectos and versos:
                facing.append((choose(rectos),choose(versos)))
    return {"different leaves":[group for group in national.values() if len(group)>1],
            "same leaf, recto and verso":facing}


def hit_prob(k,N,n):
    """At least one of k specified word positions among n draws without replacement."""
    if not k:
        return Fraction()
    if N-k<n:
        return Fraction(1)
    return 1-Fraction(math.comb(N-n,k),math.comb(N,k))


def percentile(dist,q):
    target=math.ceil(sum(dist.values())*q)
    acc=0
    for s,n in sorted(dist.items()):
        acc+=n
        if acc>=target:
            return s


def compute(groups,ed,design):
    matrices=[]
    details=[]
    hits=[]
    report=[]
    for group in groups:
        sizes=[sum(map(len,p.prose[ed].values())) for p in group]
        n=min(sizes)
        matrix=[]
        for i,p in enumerate(group):
            row=[]
            prose=p.prose[ed]
            own=[w for w in p.labels if w in prose]
            for w in own:
                hits.append(dict(design=design,edition=ed,panel=p.name,word=w,
                                 labels=" | ".join(p.labels[w]),prose=" | ".join(prose[w])))
            for target,N in zip(group,sizes):
                tprose=target.prose[ed]
                den=len(p.labels)
                prob=sum((hit_prob(len(tprose.get(w,())),N,n) for w in p.labels),Fraction())/den
                row.append(prob)
                details.append(dict(design=design,edition=ed,label_panel=p.name,prose_panel=target.name,
                                    rarefied_tokens=n,caption_types=den,actual_prose_size=N,
                                    complete_label_types_found=sum(w in tprose for w in p.labels),
                                    expected_percent=round(float(100*prob),5)))
            report.append(dict(design=design,edition=ed,panel=p.name,leaf=p.leaf,section=p.stratum[1],
                               quire=p.stratum[0],hand=p.stratum[2],currier=p.stratum[3],stratum_panels=len(group),
                               distinct_captions=len(p.labels),eligible_prose_words=sizes[i],rarefied_tokens=n,
                               local_caption_types_observed=len(own),local_prose_occurrences=sum(len(prose[w]) for w in own)))
            matrix.append(row)
        matrices.append(matrix)

    # Place fractions on a single integer denominator. Thus different assignments with equal scores tie exactly.
    denom=math.lcm(*(x.denominator for m in matrices for row in m for x in row))
    dist=Counter({0:1})
    target=0
    panel_n=0
    foreign=Fraction()
    for matrix in matrices:
        m=len(matrix)
        panel_n+=m
        scores=[[int(x*denom) for x in row] for row in matrix]
        target+=sum(scores[i][i] for i in range(m))
        foreign+=sum((matrix[i][j] for i in range(m) for j in range(m) if i!=j),Fraction())/(m-1)
        values=Counter(sum(scores[i][j] for i,j in enumerate(perm)) for perm in itertools.permutations(range(m)))
        combined=Counter()
        for x,mult in dist.items():
            for y,k in values.items():
                combined[x+y]+=mult*k
        dist=combined
    scale=denom*panel_n
    cnt=sum(dist.values())
    count_ge=sum(k for v,k in dist.items() if v>=target)
    mean=Fraction(sum(v*k for v,k in dist.items()),cnt)
    pct=lambda v:round(float(100*v/scale),5)
    summary=dict(design=design,edition=ed,strata=len(groups),panels=panel_n,
                 distinct_physical_leaves=len({p.leaf for group in groups for p in group}),
                 panel_caption_types=sum(r["distinct_captions"] for r in report),
                 local_types_found=sum(r["local_caption_types_observed"] for r in report),
                 local_prose_occurrences=sum(r["local_prose_occurrences"] for r in report),
                 observed_pct=pct(target),other_panels_only_pct=round(float(100*foreign/panel_n),5),
                 permutation_mean_pct=pct(mean),difference_pp=pct(target-mean),
                 null_low_pct=pct(percentile(dist,.025)),null_high_pct=pct(percentile(dist,.975)),
                 assignments=cnt,assignments_at_least_observed=count_ge,upper_p=round(count_ge/cnt,7))
    return summary,details,hits,report


def fixture():
    group=[]
    for i,c in enumerate("abcd"):
        label={c:["label"],"common":["label"]}
        text={"common":["1"],c:["2"],"filler":["3"]}
        group.append(Panel(c,c,"r",i,("test","test","",""),label,{"IT":text}))
    s,_,_,_=compute([group],"IT","synthetic")
    assert s["observed_pct"]==100 and s["other_panels_only_pct"]==50
    assert s["assignments"]==24 and s["assignments_at_least_observed"]==1
    assert hit_prob(1,10,4)==Fraction(2,5) and hit_prob(2,5,3)==Fraction(9,10)
    return s


def write(path,rows):
    with path.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,default=HERE)
    out=p.parse_args().output
    out.mkdir(parents=True,exist_ok=True)
    eligible=panels()
    sets=select(eligible)
    totals=[]; matrix=[]; hits=[]; roster=[]
    for design,groups in sets.items():
        for ed in EDS:
            s,m,h,r=compute(groups,ed,design)
            totals.append(s);matrix.extend(m);hits.extend(h);roster.extend(r)
    write(out/"summary.csv",totals)
    write(out/"matrix.csv",matrix)
    write(out/"hits.csv",hits)
    write(out/"panels.csv",roster)
    write(out/"fixture.csv",[fixture()])
    elig=[]
    for p in eligible:
        row=dict(panel=p.name,leaf=p.leaf,section=p.stratum[1],quire=p.stratum[0],hand=p.stratum[2],
                 currier=p.stratum[3],agreed_caption_types=len(p.labels))
        for design,groups in sets.items():
            row[design]=int(any(p.name==x.name for group in groups for x in group))
        elig.append(row)
    write(out/"eligible.csv",elig)


if __name__=="__main__":
    main()
