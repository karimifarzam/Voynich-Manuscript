"""Compare two disjoint junctions on each line of the odd quires."""
import argparse
import csv
import hashlib
import itertools
import math
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import distance
import ivtff


@dataclass(frozen=True)
class Junction:
    index: int
    width: int
    left: str
    right: str
    end: str
    start: str


def junctions(line, located, order):
    for a, b in zip(line.tokens, line.tokens[1:]):
        if not (a.clean and b.clean and b.sep == "."):
            continue
        a_box, b_box = located.get(id(a)), located.get(id(b))
        if a_box is None or b_box is None or order[id(b_box)] != order[id(a_box)] + 1:
            continue
        width = b_box[1] - a_box[1] - a_box[3]
        if -6 <= width <= 30:
            yield Junction(b.index, width, a.text, b.text,
                           ivtff.last_unit(a.text), ivtff.first_unit(b.text))


def select(line, rows, internal):
    """Break width ties without using spelling or the order of the narrower gap."""
    best = None
    n = len(line.tokens)
    for a, b in itertools.combinations(rows, 2):
        if b.index - a.index < 2 or a.width == b.width:
            continue
        if internal and (a.index == 1 or b.index == n - 1 or
                         (2*a.index <= n) != (2*b.index <= n)):
            continue
        delta = abs(a.width - b.width)
        if best and delta < best[0]:
            continue
        key = hashlib.sha256(f"lw1|{line.ident}|{a.index}|{b.index}".encode()).digest()
        if best is None or delta > best[0] or key < best[1]:
            tight, wide = sorted([a, b], key=lambda x: x.width)
            best = delta, key, tight, wide
    return best[2:] if best else None


def learn(cells):
    left, right = Counter(), Counter()
    for (a, b), count in cells.items():
        left[a] += count
        right[b] += count
    total = cells.total()

    def score(j):
        expected = left[j.end] * right[j.start] / total
        return math.log2((cells[j.end, j.start]+1)/(expected+1)) if expected else 0.0
    return score


def describe(side):
    y, q, yq = (sum(r[key] for r in side) for key in ('y','q','yq'))
    n = len(side)
    odds = (yq+.5)*(n-y-q+yq+.5)/((y-yq+.5)*(q-yq+.5))
    return dict(n=n,y=y/n,q=q/n,yq=yq/n,odds=odds,
                gap=np.mean([r['gap'] for r in side]), score=np.mean([r['score'] for r in side]))


def compare(edition, rule, pairs, score, out):
    collections = defaultdict(list)
    for line, quire, (tight, wide) in pairs:
        cols = {}
        sides = []
        for label,j in [('tight',tight),('wide',wide)]:
            value = score(j)
            sides.append(dict(y=int(j.end=='y'), q=int(j.start=='q'),
                              yq=int(j.end=='y' and j.start=='q'),gap=j.width,score=value))
            cols.update({label+'_right_index':j.index,label+'_gap':j.width,
                         label+'_left':j.left,label+'_right':j.right,
                         label+'_yq':sides[-1]['yq'],label+'_training_score':f'{value:.6f}'})
        collections[quire].append(sides)
        out['line-pairs.csv'].append(dict(edition=edition,selection=rule,quire=quire,
                                          locus=line.ident,**cols))
    quire_sums = []
    def record(group, rows):
        a,b = map(describe,zip(*rows))
        diff = [sum(x['yq']-y['yq'] for x,y in rows),sum(x['score']-y['score'] for x,y in rows)]
        row = dict(edition=edition,selection=rule,quire=group,lines=len(rows))
        for measure in ['gap','y','q','yq','score']:
            row['tight_'+measure]=f"{a[measure]:.6f}"
            row['wide_'+measure]=f"{b[measure]:.6f}"
        row.update(yq_diff_pp=f"{100*diff[0]/len(rows):.4f}",
                   mean_score_difference=f"{diff[1]/len(rows):.6f}",
                   tight_only_yq=sum(x['yq']>y['yq'] for x,y in rows),
                   wide_only_yq=sum(x['yq']<y['yq'] for x,y in rows),
                   yq_odds_ratio_tight_over_wide=f"{a['odds']/b['odds']:.5f}")
        out['line-width-effects.csv'].append(row)
        return [len(rows),*diff]

    for q, part in sorted(collections.items()):
        quire_sums.append(record(q,part))
    record('all',[row for group in collections.values() for row in group])
    sums=np.array(quire_sums)
    rng=np.random.default_rng(6201201)
    n=len(sums)
    draws=sums[rng.integers(n,size=(4000,n))].sum(axis=1)
    signs=np.array(list(itertools.product([-1,1],repeat=n)))
    for k,name,scale in [(1,'yq difference (percentage points)',100),(2,'training score difference (bits)',1)]:
        target=sums[:,k].sum()
        low,high=np.quantile(scale*draws[:,k]/draws[:,0],[.025,.975])
        null=signs @ sums[:,k]
        out['line-width-uncertainty.csv'].append(dict(edition=edition,selection=rule,
             measure=name,quires=n,lines=int(sums[:,0].sum()),
             observed=f"{scale*target/sums[:,0].sum():.6f}",quire_ci_low=f'{low:.6f}',
             quire_ci_high=f'{high:.6f}',positive_quires=sum(sums[:,k]>0),
             null_patterns=len(signs),two_sided_sign_p=f'{np.mean(abs(null)>=abs(target)-1e-9):.6f}'))


def analyze(edition,inputs,boxes,out):
    pages=ivtff.load(edition,inputs)
    located,_=distance.align(pages,boxes)
    train=Counter()
    pairs=defaultdict(list)
    for page in pages:
        if page.name not in boxes or len(page.quire)!=1: continue
        q=ord(page.quire)-ord('A')+1
        order={id(box):i for i,box in enumerate(boxes[page.name])}
        for line in page.loci:
            if line.kind not in ('P0','P1'): continue
            rows=list(junctions(line,located,order))
            if q%2==0:
                train.update((r.end,r.start) for r in rows)
                continue
            for rule,internal in [('all eligible',False),('same half, internal',True)]:
                pair=select(line,rows,internal)
                if pair: pairs[rule].append((line,q,pair))
    for rule,selected in pairs.items():
        compare(edition,rule,selected,learn(train),out)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--inputs',type=Path,default=ivtff.DEFAULT_INPUTS)
    ap.add_argument('--output',type=Path,default=HERE)
    args=ap.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    out=defaultdict(list)
    boxes=distance.load_boxes()
    for edition in ['IT','ZL']:
        analyze(edition,args.inputs,boxes,out)
    for name,rows in out.items():
        with (args.output/name).open('w',newline='') as stream:
            writer=csv.DictWriter(stream,fieldnames=rows[0],lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)


if __name__=='__main__':
    main()
