"""Discover graphic ending families in separate quires; test line use on novel stems.
Run: python ending_test.py --output results [--inputs directory]
Requires Python 3.10+ and the supplied text-analysis/corpus/analyze.py and
text-analysis/patterns/phrases/repeated_passages.py (verified IVTFF and parsing rules).
"""
import argparse
import hashlib
import itertools
import math
import random
import statistics
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "text-analysis/patterns" / "phrases"))
from repeated_passages import BARRIER, SOURCES, read_loci, read_source, write_csv


@lru_cache(maxsize=None)
def is_train_stem(stem):
    return hashlib.sha256(stem.encode("ascii")).digest()[0] < 154


@dataclass(frozen=True)
class Token:
    stem: str
    ending: str
    quire: int
    layout: str
    hand: str
    locus: str
    pos: str
    prev: str
    after: str


def extract(loci):
    rows = []
    for loc,(words, folio, meta, kind) in loci.items():
        if kind not in {"P0","P1"} or len(words) < 2:
            continue
        for i,w in enumerate(words):
            if w == BARRIER or len(w) < 4:
                continue
            pos = "start" if i == 0 else "end" if i == len(words)-1 else "inside"
            rows.append(Token(w[:-2],w[-2:],ord(meta["Q"])-64,meta["I"],
                              meta.get("H",""),loc,pos,
                              words[i-1] if i else "",words[i+1] if i+1<len(words) else ""))
    return rows


def families(rows):
    out = defaultdict(Counter)
    for r in rows:
        out[r.stem][r.ending] += 1
    return out


def discover(stems):
    counts = Counter(suf for seen in stems.values() for suf in seen)
    top = {s for s,n in sorted(counts.items(),key=lambda x:(-x[1],x[0]))[:12]}
    triplets = Counter()
    for seen in stems.values():
        triplets.update(itertools.combinations(sorted(set(seen)&top),3))
    return min(triplets, key=lambda t:(-triplets[t],t)), triplets


def matching(rows, stem_counts, chosen):
    eligible = {s for s,seen in stem_counts.items() if sum(e in seen for e in chosen)>=2}
    return [r for r in rows if r.stem in eligible and r.ending in chosen]


def outcome(row, task):
    if task == "position":
        return row.pos
    if row.pos != "inside":
        return None
    w = row.prev if task == "previous token" else row.after
    return w if w not in {"",BARRIER} else None


def fit(rows, chosen, task):
    # Eight most frequent neighbouring forms from training alone; all other
    # forms share an OTHER outcome. Half-counts and a pooled prior regularise.
    ys = Counter(y for r in rows if (y:=outcome(r,task)) is not None)
    if task == "position":
        bins = sorted(ys)
    else:
        bins = [w for w,n in sorted(ys.items(),key=lambda x:(-x[1],x[0]))[:8]]
        bins.append("OTHER")
    ys_sorted=set(bins)
    def encode(y):
        return y if y in ys_sorted else "OTHER"
    pooled=Counter()
    by_ending=defaultdict(Counter)
    for r in rows:
        y=outcome(r,task)
        if y is not None:
            k=encode(y)
            pooled[k]+=1
            by_ending[r.ending][k]+=1
    prior={k:(pooled[k]+0.5)/(pooled.total()+0.5*len(bins)) for k in bins}
    probs={e:{k:(by_ending[e][k]+8*prior[k])/(by_ending[e].total()+8) for k in bins}
           for e in chosen}
    bits={e:{k:math.log2(probs[e][k]/prior[k]) for k in bins} for e in chosen}
    rows_out=[{"ending":e,"outcome":k,"training_observations":by_ending[e][k],
               "P_given_ending":round(probs[e][k],5),"pooled_P":round(prior[k],5)}
              for e in chosen for k in bins]
    return encode, bits, rows_out


def score(test, frequency, task, encode, weights, strict, seed, repeats):
    # Matched null: permute endings on held-out rows. Exchangeability is
    # restricted by quire, illustration, hand, target length, held-out target
    # frequency (power-of-two ranges), and optionally by exact stem.
    by=defaultdict(list)
    for r in test:
        y=outcome(r,task)
        if y is None:
            continue
        key=(r.quire,r.layout,r.hand,len(r.stem),frequency[r.stem+r.ending].bit_length())
        if strict:
            key+=(r.stem,)
        by[key].append((r,encode(y)))
    groups=[g for g in by.values() if len({r.ending for r,y in g})>=2]
    scored=sum(map(len,groups))
    if not scored:
        raise ValueError("No swappable test observations")
    true=0.
    perms=[0.]*repeats
    rng=random.Random(seed)
    for group in groups:
        ends=[r.ending for r,y in group]; ys=[y for r,y in group]
        true+=sum(weights[e][y] for e,y in zip(ends,ys))
        for j in range(repeats):
            # A fresh, uniformly random permutation of a list is unaffected
            # by whether the previous permutation or the original list is used.
            rng.shuffle(ends)
            perms[j]+=sum(weights[e][y] for e,y in zip(ends,ys))
    avg=statistics.mean(perms)
    ge=sum(p+1e-10 >= true for p in perms)
    return {"eligible_targets":sum(map(len,by.values())), "scored_targets":scored,
            "scored_stems":len({r.stem for g in groups for r,y in g}),
            "exchangeable_cells":len(groups),"bits_vs_no_ending":round(true/scored,6),
            "shuffled_mean_bits":round(avg/scored,6),
            "excess_bits_vs_shuffle":round((true-avg)/scored,6),
            "null_replicates":repeats,"seed":seed,"at_or_above":ge,
            "one_sided_p":round((ge+1)/(repeats+1),6)}


def within_one_edit(a,b):
    if abs(len(a)-len(b))>1:
        return False
    if len(a)==len(b):
        return sum(i!=j for i,j in zip(a,b))<=1
    if len(a)>len(b):
        a,b=b,a
    return any(a==b[:i]+b[i+1:] for i in range(len(b)))


def analyse(rows, edition, train_parity, repeats):
    train=[r for r in rows if r.quire%2==train_parity and is_train_stem(r.stem)]
    test=[r for r in rows if r.quire%2!=train_parity and not is_train_stem(r.stem)]
    assert not {r.quire for r in train}&{r.quire for r in test}
    assert not {r.stem for r in train}&{r.stem for r in test}
    assert not {r.stem+r.ending for r in train}&{r.stem+r.ending for r in test}
    tr,ts=families(train),families(test)
    chosen,triplets=discover(tr)
    fitted=matching(train,tr,chosen)
    held=matching(test,ts,chosen)
    freq=Counter(r.stem+r.ending for r in test)
    label={"edition":edition,"training_quires":"odd" if train_parity else "even",
           "held_out_quires":"even" if train_parity else "odd",
           "endings":" / ".join(chosen)}
    examples=[]
    first_hit={}
    for r in held:
        first_hit.setdefault((r.stem,r.ending),r.locus)
    for stem in sorted(ts):
        if all(ts[stem][e] for e in chosen):
            for e in chosen:
                examples.append({**label,"held_out_stem":stem,"ending":e,"form":stem+e,
                                 "held_out_count":ts[stem][e],"first_held_out_locus":first_hit[stem,e]})
    overview={**label,"training_stems":len(tr),"reserved_test_stems":len(ts),
              "training_complete_families":triplets[chosen],"held_out_complete_families":len(examples)//3,
              "training_stems_with_at_least_two_endings":len({r.stem for r in fitted}),
              "test_stems_with_at_least_two_endings":len({r.stem for r in held})}
    scores=[];params=[];sensitivity=[]
    for itask,task in enumerate(("position","previous token","following token")):
        encode,bits,parameters=fit(fitted,chosen,task)
        params += [{**label,"task":task,**p} for p in parameters]
        for strict in (False,True):
            seed=912804+train_parity*100+itask*10+strict
            scores.append({**label,"task":task,
                           "matched_control":"exact stem" if strict else "length",
                           **score(held,freq,task,encode,bits,strict,seed,repeats)})
        if not train_parity and task=="following token":
            eligible = [r for r in held if outcome(r,task) is not None]
            for n,(what,sample) in enumerate([
                  ("exclude Q13", [r for r in eligible if r.quire!=13]),
                  ("only Q13", [r for r in eligible if r.quire==13]),
                  ("exclude exact or one-edit following echoes",
                   [r for r in eligible if not within_one_edit(r.stem+r.ending,r.after)])]):
                sensitivity.append({**label,"subset":what,**score(sample,freq,task,encode,bits,
                                                                  True,50001+n,repeats)})
    return overview,examples,scores,params,sensitivity


def planted_check(rows, repeats):
    train=[r for r in rows if r.quire%2==0 and is_train_stem(r.stem)]
    test=[r for r in rows if r.quire%2==1 and not is_train_stem(r.stem)]
    tr,ts=families(train),families(test)
    chosen,_=discover(tr)
    fit_rows=matching(train,tr,chosen)
    held=matching(test,ts,chosen)
    frequency=Counter(r.stem+r.ending for r in test)
    synthetic=["CHECK-A","CHECK-B","CHECK-C"]
    controls=[]
    for n,planted in enumerate((True,False)):
        rng=random.Random(11628)
        def overlay(sample):
            new=[]
            for r in sample:
                if outcome(r,"following token") is None:
                    new.append(r)
                    continue
                y = rng.choice(synthetic)
                if planted and rng.random()<0.8:
                    y=synthetic[chosen.index(r.ending)]
                new.append(replace(r, after=y))
            return new
        xtrain=overlay(fit_rows)
        xtest=overlay(held)
        enc,weights,_=fit(xtrain,chosen,"following token")
        controls.append({"artificial_target":"80% planted ending association"
                         if planted else "independent uniform draw",
                         **score(xtest,frequency,"following token",enc,weights,True,
                                 11628+n,repeats)})
    return controls


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs",type=Path)
    parser.add_argument("--output",type=Path,default=Path("results"))
    parser.add_argument("--permutations",type=int,default=999)
    args=parser.parse_args()
    if args.permutations<1:
        parser.error("permutations must be positive")
    args.output.mkdir(parents=True,exist_ok=True)
    summaries=[];paradigms=[];results=[];parameters=[];sensitivity=[]
    for edition in SOURCES:
        rows=extract(read_loci(read_source(edition,args.inputs)))
        if edition==next(iter(SOURCES)):
            write_csv(args.output/"pipeline-checks.csv",planted_check(rows,args.permutations))
        for parity in (1,0):
            ov,ex,sc,pr,sn=analyse(rows,edition,parity,args.permutations)
            summaries.append(ov);paradigms+=ex;results+=sc;parameters+=pr;sensitivity+=sn
    write_csv(args.output/"sensitivity.csv",sensitivity)
    write_csv(args.output/"discovery.csv",summaries)
    write_csv(args.output/"held-out-families.csv",paradigms)
    write_csv(args.output/"role-tests.csv",results)
    write_csv(args.output/"fitted-role-probabilities.csv",parameters)


if __name__=="__main__":
    main()
