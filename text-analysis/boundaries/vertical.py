"""Compare aligned spellings across neighbouring lines. Run from the repository root:
python text-analysis/boundaries/vertical.py --output build/vertical
"""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from statistics import median

import numpy as np

import ivtff
from common import PARAGRAPH, SEED, write_csv
from distance import BOXES, align, load_boxes


@dataclass(frozen=True)
class Word:
    text: str
    units: tuple
    centre: float
    height_centre: float
    width: int
    height: int
    clean: bool


def project(line, located):
    projected = []
    for tok in line.tokens:
        box = located.get(id(tok))
        if not box or min(box[3:]) <= 0:
            projected.append(None)
            continue
        _, x, y, w, h = box
        projected.append(Word(tok.text, tuple(tok.units), x+w/2, y+h/2, w, h, tok.clean))
    return projected


@lru_cache(maxsize=100000)
def neighbours(a, b):
    """Unit-level Levenshtein distance at most one; exact matches count."""
    if abs(len(a)-len(b)) > 1:
        return 0
    if len(a) == len(b):
        return int(sum(x != y for x, y in zip(a, b)) <= 1)
    if len(a) > len(b):
        a, b = b, a
    k = next((i for i in range(len(a)) if a[i] != b[i]), len(a))
    return int(a[k:] == b[k+1:])


class Rates:
    def __init__(self):
        self.n = 0
        self.strata = 0
        self.control_observations = 0
        self.aligned = np.zeros(2)
        self.control = np.zeros(2)

    def add(self, number, controls, aligned_scores, control_scores):
        self.n += number
        self.strata += 1
        self.control_observations += controls
        self.aligned += number * np.array(aligned_scores)
        self.control += number * np.array(control_scores)


def outcome(a, b):
    return np.array([neighbours(a.units, b.units), int(a.units == b.units)])


def vertical_offset(a, b, max_height):
    return 0 < b.height_centre-a.height_centre <= max_height


def category(i, n):
    if i == 1:
        return "second"
    if i == n-2:
        return "penultimate"
    return "middle"


def line_tests(upper, lower, rates, scope):
    present = [(i,w) for i,w in enumerate(upper) if w is not None]
    if not present:
        return
    exact_lags = defaultdict(lambda: [[], []])
    for j, target in enumerate(lower):
        if not 0 < j < len(lower)-1 or target is None or not target.clean:
            continue
        distances = [(abs(w.centre-target.centre), i) for i,w in present]
        mind = min(d for d,i in distances)
        closest = [i for d,i in distances if d == mind]
        if len(closest) == 1:
            i = closest[0]
            if 2 <= i <= len(upper)-3:
                left, candidate, right = upper[i-1:i+2]
                if all(w is not None and w.clean for w in (left,candidate,right)):
                    gap = 2.5 * median(w.height for w in (left,candidate,right,target))
                    if (mind <= min(candidate.width,target.width)/2
                            and target.centre-left.centre > min(left.width,target.width)/2
                            and right.centre-target.centre > min(right.width,target.width)/2
                            and all(vertical_offset(w,target,gap) for w in (left,candidate,right))):
                        aligned = outcome(target,candidate)
                        control = (outcome(target,left)+outcome(target,right))/2
                        rates["flanks_all"].add(1,2,aligned,control)
                        if len(left.units)==len(candidate.units)==len(right.units):
                            rates["flanks_equal_length"].add(1,2,aligned,control)
        for i, w in present:
            if not 0 < i < len(upper)-1 or not w.clean:
                continue
            if not vertical_offset(w,target,2.5*median([w.height,target.height])):
                continue
            delta = abs(w.centre-target.centre)
            aligned = delta <= min(w.width,target.width)/2
            off_axis = delta > (w.width+target.width)/2
            if aligned or off_axis:
                lag = len(upper) - i + j
                key = (lag,len(w.units),len(target.units),category(i,len(upper)),category(j,len(lower)))
                exact_lags[key][0 if aligned else 1].append(outcome(w,target))
    for aligned, off in exact_lags.values():
        if aligned and off:
            rates["exact_lag"].add(len(aligned),len(off),np.mean(aligned,axis=0),np.mean(off,axis=0))
    scope["line_pairs_scored"] += 1


def panels_for(edition, inputs, boxes):
    pages = ivtff.load(edition,inputs)
    located, coverage = align(pages,boxes)
    mapped = {p:(n,m) for p,n,m in coverage}
    panel_rows, scopes = [], []
    for page in pages:
        if page.name not in boxes:
            continue
        scope = Counter()
        scope["total_tokens"],scope["registered_tokens"] = mapped[page.name]
        rates = defaultdict(Rates)
        linear = [(l,project(l,located)) if l.kind in PARAGRAPH and l.tokens else (None, [])
                  for l in page.loci]
        for (a,wa),(b,wb) in zip(linear,linear[1:]):
            if a is None or b is None:
                continue
            scope["successive_prose_loci"] += 1
            if (a.hand != b.hand or b.locator != "+" or b.tokens[0].para_start
                    or a.tokens[-1].para_end or any(t.sep=="-" for t in a.tokens+b.tokens)):
                continue
            scope["eligible_line_pairs"] += 1
            line_tests(wa,wb,rates,scope)
        scopes.append(dict(edition=edition,panel=page.name,quire=page.quire,
                           **{k:scope[k] for k in ["total_tokens","registered_tokens","successive_prose_loci",
                                                   "eligible_line_pairs","line_pairs_scored"]}))
        for method,res in rates.items():
            if not res.n:
                continue
            for k,measure in enumerate(("unit_distance_le1","exact_spelling")):
                panel_rows.append(dict(edition=edition,method=method,measure=measure,panel=page.name,
                                       quire=page.quire,n=res.n,strata=res.strata,
                                       control_candidates=res.control_observations,
                                       aligned_hits=res.aligned[k],control_weighted_hits=res.control[k]))
    return panel_rows,scopes


def direction(values):
    return (sum(v>1e-10 for v in values),sum(v < -1e-10 for v in values),
            sum(abs(v)<=1e-10 for v in values))


def summarise(rows):
    panels, quires, summary = [], [], []
    groups = defaultdict(list)
    for r in rows:
        groups[r["edition"], r["method"], r["measure"]].append(r)
        diff = (r["aligned_hits"]-r["control_weighted_hits"])/r["n"]
        panels.append(dict(**r,delta_pp=round(100*diff,6)))
    for (ed,method,measure), part in sorted(groups.items()):
        meta = dict(edition=ed,method=method,measure=measure)
        by_quire = defaultdict(lambda:np.zeros(3))
        panel_effects=[]
        for r in part:
            vals = (r["n"],r["aligned_hits"],r["control_weighted_hits"])
            by_quire[r["quire"]] += vals
            panel_effects.append(vals[1]-vals[2])
        for q,(n,hit,baseline) in sorted(by_quire.items()):
            quires.append(dict(**meta,quire=q,n=int(n),aligned_hits=hit,
                               control_weighted_hits=baseline,delta_pp=round(100*(hit-baseline)/n,6)))
        qmat=np.array([v for q,v in sorted(by_quire.items())])
        total=qmat.sum(axis=0)
        n,yes,expected=total
        rng=np.random.default_rng(SEED)
        estimates=qmat[rng.integers(len(qmat),size=(5000,len(qmat)))].sum(axis=1)
        pct=(estimates[:,1]-estimates[:,2])/estimates[:,0]*100
        ci=np.percentile(pct,[2.5,97.5])
        leave=total-qmat
        jack=100*(leave[:,1]-leave[:,2])/leave[:,0]
        pmat = np.array([(r["n"], r["aligned_hits"], r["control_weighted_hits"]) for r in part])
        prng = np.random.default_rng(SEED + 1)
        panel_boot = pmat[prng.integers(len(pmat),size=(5000,len(pmat)))].sum(axis=1)
        panel_ci = np.percentile(100*(panel_boot[:,1]-panel_boot[:,2])/panel_boot[:,0],[2.5,97.5])
        ppos,pneg,ptie=direction(panel_effects)
        qpos,qneg,qtie=direction(qmat[:,1]-qmat[:,2])
        summary.append(dict(**meta,n=int(n),panels=len(part),quires=len(qmat),
                            matched_strata=sum(r["strata"] for r in part),
                            control_candidates=sum(r["control_candidates"] for r in part),
                            aligned_pct=round(100*yes/n,6),control_pct=round(100*expected/n,6),
                            delta_pp=round(100*(yes-expected)/n,6),
                            q_boot_low=round(ci[0],6),q_boot_high=round(ci[1],6),
                            page_boot_low=round(panel_ci[0],6),page_boot_high=round(panel_ci[1],6),
                            leave_q_min=round(jack.min(),6),leave_q_max=round(jack.max(),6),
                            panels_pos=ppos,panels_neg=pneg,panels_tie=ptie,
                            quires_pos=qpos,quires_neg=qneg,quires_tie=qtie))
    return panels,quires,summary


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--inputs",type=Path,default=ivtff.DEFAULT_INPUTS)
    ap.add_argument("--boxes",type=Path,default=BOXES)
    ap.add_argument("--output",type=Path,default=Path(__file__).resolve().parent)
    args=ap.parse_args()
    rows=[]; coverage=[]
    boxes = load_boxes(args.boxes)
    for edition in ("IT","ZL"):
        part,scope=panels_for(edition,args.inputs,boxes)
        rows.extend(part);coverage.extend(scope)
    panels,quires,summary=summarise(rows)
    args.output.mkdir(parents=True,exist_ok=True)
    for name,table in (("summary",summary),("panels",panels),("quires",quires),("coverage",coverage)):
        write_csv(args.output/("vertical-"+name+".csv"),table)


if __name__=="__main__":
    main()
