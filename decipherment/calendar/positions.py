"""Test a numerical crib on zodiac labels. Python 3.10+, standard library.
The accompanying label-slots.csv contains the two position-indexed transcriptions.
"""
import argparse
import csv
import itertools
import math
import random
import statistics
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILE = HERE/"label-slots.csv"
SHEET = {"70": "J1", "71": "K1", "72": "K1", "73": "L1"}
SPLITS = {"Aries": ["f70v1", "f71r"], "Taurus": ["f71v", "f72r1"]}
INCOMPLETE = {"f70v2", "f72r2"}


def writer(path, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def grouped(rows, mode):
    pages = defaultdict(list)
    for r in rows:
        pages[r["panel"]].append(r)
    out = {}
    def add(unit, page_ids, items):
        out[unit] = dict(pages=page_ids, sheets={SHEET[p[1:3]] for p in page_ids},
                         sign=items[0]["sign"], items=items)
    if mode == "rings":
        for p, items in pages.items():
            for n, group in itertools.groupby(items, key=lambda r:r["group"]):
                rr = list(group)
                if len(rr)>=5:
                    add(p+"-g"+n, [p], rr)
        return out
    if mode == "whole_sign":
        for sign, pair in SPLITS.items():
            add(sign, pair, pages[pair[0]] + pages[pair[1]])
    for p, items in pages.items():
        if p in INCOMPLETE or (mode=="whole_sign" and items[0]["sign"] in SPLITS):
            continue
        if mode=="noon":
            reordered=[]
            for n, group in itertools.groupby(items, key=lambda r:r["group"]):
                rr=list(group)
                if not all(r["clock"] for r in rr):
                    break
                def minutes(r):
                    h,m=map(int, r["clock"].split(":"))
                    return 60*(h%12)+m
                zero=min(range(len(rr)),key=lambda i: (minutes(rr[i]),i))
                reordered.extend(rr[zero:]+rr[:zero])
            if len(reordered)!=len(items):
                continue
            items=reordered
        add(p,[p],items)
    return out


@lru_cache(None)
def components(label):
    padded="^"+label+"$"
    return frozenset(padded[i:i+2] for i in range(len(padded)-1))


def planted(label, index):
    # An intentionally invented, redundant two-place base-six index.
    digits="abcdef"
    code=digits[index//6]+digits[index%6]
    return "xz"+code+"z"+code+"xz"+label if label else ""


def similarity(a,b):
    x,y=components(a),components(b)
    return len(x&y)/math.sqrt(len(x)*len(y))


def pair_scores(a,b,plant, parity=None):
    left=[r["joined_label"] for r in a["items"]]
    right=[r["joined_label"] for r in b["items"]]
    n=len(left)
    if plant:
        left=[planted(x,i) for i,x in enumerate(left)]
        right=[planted(x,i) for i,x in enumerate(right)]
    # Each training wheel ranks the candidate slots on the new wheel independently.
    rankings=[]
    for label in left:
        rank=[None]*n
        if label:
            sims=[similarity(label,v) if v else None for v in right]
            other=[v for v in sims if v is not None]
            if len(other)>1:
                for j,sim in enumerate(sims):
                    if sim is not None:
                        tied=sum(abs(sim-v)<1e-12 for v in other)
                        lower=sum(v < sim-1e-12 for v in other)
                        rank[j]=((lower+.5*(tied-1))/(len(other)-1),
                                1/tied if abs(sim-max(other))<1e-12 else 0.,
                                1/len(other))
        rankings.append(rank)
    shifts=[]
    for shift in range(n):
        selected=[row[(i+shift)%n] for i,row in enumerate(rankings)
                  if row[(i+shift)%n] is not None and (parity is None or i%2==parity)]
        shifts.append(tuple(statistics.mean(r[j] for r in selected) for j in range(3))+
                      (len(selected),) if selected else (.5,0.,0.,0))
    return shifts


def test(edition,mode,units,plant,trials):
    directed=[]
    per_wheel=[]
    for a,ua in units.items():
        scores=[]
        for b,ub in units.items():
            if (ua["sheets"] & ub["sheets"] or ua["sign"]==ub["sign"] or
                len(ua["items"])!=len(ub["items"])):
                continue
            shifts=pair_scores(ua,ub,plant)
            if shifts[0][-1]<1:
                continue
            scores.append((b,shifts))
        if not scores: continue
        per_wheel.append(dict(edition=edition,mode=mode,plant=int(plant),target=a,
                              sign=ua["sign"],slots=len(ua["items"]),sheets="+".join(sorted(ua["sheets"])),
                              comparison_wheels=" ".join(b for b,_ in scores),
                              fixed_rank=statistics.mean(s[0][0] for b,s in scores),
                              fixed_top1=statistics.mean(s[0][1] for b,s in scores),
                              top1_baseline=statistics.mean(s[0][2] for b,s in scores),
                              mean_comparable_labels=statistics.mean(s[0][3] for b,s in scores)))
        directed.extend((a,b,shifts,1/len(scores)) for b,shifts in scores)
    n=len(per_wheel)
    val=statistics.mean(r["fixed_rank"] for r in per_wheel)
    rng=random.Random(20261130)
    nul=[]
    for _ in range(trials):
        phase={a:rng.randrange(len(ua["items"])) for a,ua in units.items()}
        nul.append(sum(s[(phase[b]-phase[a])%len(s)][0]*w for a,b,s,w in directed)/n)
    nul.sort()
    summary=dict(edition=edition,mode=mode,plant=int(plant),elig_units=n,
                 directed_pairs=len(directed),fixed_rank=val,
                 fixed_top1=statistics.mean(r["fixed_top1"] for r in per_wheel),
                 top1_baseline=statistics.mean(r["top1_baseline"] for r in per_wheel),
                 null_mean=statistics.mean(nul),null_025=nul[int(.025*trials)],
                 null_975=nul[int(.975*trials)],
                 p_one_sided=(1+sum(x>=val-1e-12 for x in nul))/(1+trials),draws=trials)
    return per_wheel,summary


def free_phase(edition, units, plant, trials):
    """Fit a free zero on odd-numbered slots, evaluate even-numbered slots.
    Null draws rotate the even-numbered subsequence of each panel separately.
    """
    units={a:u for a,u in units.items() if len(u["items"])==30}
    pairs=[]
    for a, ua in units.items():
        refs=[(b,u) for b,u in units.items() if not ua["sheets"]&u["sheets"] and ua["sign"]!=u["sign"]]
        for b,ub in refs:
            cal=[r[0] for r in pair_scores(ua,ub,plant,parity=0)]
            check=[r[0] for r in pair_scores(ua,ub,plant,parity=1)]
            cache={}
            for ta,tb in itertools.product(range(0,30,2),repeat=2):
                training=[cal[(s+(s%2)*tb)%30] for s in range(30)]
                best=max(training)
                tied=[s for s in range(30) if abs(training[s]-best)<1e-12]
                cache[ta,tb]=statistics.mean(check[(s+((s+1)%2)*tb-ta)%30] for s in tied)
            pairs.append((a,b,cache,1/len(refs)))
    def evaluate(phases):
        return sum(cache[phases[a],phases[b]]*w for a,b,cache,w in pairs)/len(units)
    observed=evaluate(dict.fromkeys(units,0))
    rng=random.Random(20261130)
    values=sorted(evaluate({a:rng.randrange(0,30,2) for a in units}) for _ in range(trials))
    return dict(edition=edition,plant=int(plant),wheels=len(units),directed_pairs=len(pairs),
                calibration="odd_slots_choose_rotation",evaluation="even_slots_rank",
                observed=observed,random_mean=statistics.mean(values),
                random_025=values[int(.025*trials)],random_975=values[int(.975*trials)],
                p_one_sided=(1+sum(x>=observed-1e-12 for x in values))/(1+trials),draws=trials)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--labels",type=Path,default=FILE)
    ap.add_argument("--output",type=Path,default=HERE)
    ap.add_argument("--trials",type=int,default=9999)
    opts=ap.parse_args()
    opts.output.mkdir(parents=True,exist_ok=True)
    with opts.labels.open(encoding="utf-8") as f:
        rows=list(csv.DictReader(f))
    clocks={(r["panel"],r["group"],r["slot"]):r["clock"] for r in rows if r["edition"]=="ZL3b-n.txt"}
    comparisons=[]; summaries=[]; phases=[]
    for edition in ("ZL3b-n.txt","IT2a-n.txt"):
        data=[{**r, "clock":clocks.get((r["panel"],r["group"],r["slot"]),"")}
              for r in rows if r["edition"]==edition]
        for injected in (False,True):
            phases.append(free_phase(edition,grouped(data,"whole_wheel"),injected,opts.trials))
        for mode in ("whole_wheel","rings","whole_sign","noon"):
            units=grouped(data,mode)
            for plant in ([False,True] if mode=="whole_wheel" else [False]):
                per,summary=test(edition,mode,units,plant,opts.trials)
                comparisons+=per; summaries.append(summary)
    writer(opts.output/"free-phase-tests.csv",phases)
    writer(opts.output/"position-tests.csv",summaries)
    writer(opts.output/"held-out-wheels.csv",comparisons)


if __name__=="__main__":
    main()
