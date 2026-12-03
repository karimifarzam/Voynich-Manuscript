"""Hide extant runs of leaves to measure what a pair of bookends can predict."""
import argparse
import csv
import re
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def table(path):
    with path.open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def write(path, rows):
    with path.open("w", encoding="utf8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def source_leaves():
    sides = defaultdict(set)
    for r in table(ROOT / "text-analysis/lexicon/index-data/folios.csv"):
        m = re.fullmatch(r"f(\d+)([rv])\d*", r["folio"])
        if r["edition"] == "ZL" and m and int(m[1]) not in (85,86):
            sides[int(m[1]),m[2]].add(r["section"])
    return {n: tuple(next(iter(sides[n,s])) for s in ("r","v"))
            for n,_ in list(sides) if all(len(sides[n,s])==1 for s in ("r","v"))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=HERE)
    out = parser.parse_args().output
    out.mkdir(parents=True, exist_ok=True)
    leaves = source_leaves()
    total = Counter(s for v in leaves.values() for s in v)
    trials=[]
    for length in (1,2,6):
        for start in sorted(leaves):
            numbers = list(range(start,start+length))
            if any(n not in leaves for n in [start-1,*numbers,start+length]):
                continue
            left, right = leaves[start-1][1], leaves[start+length][0]
            actual = [s for n in numbers for s in leaves[n]]
            remainder = total-Counter(actual)
            baseline = min(remainder, key=lambda k:(-remainder[k],k))
            for i,value in enumerate(actual):
                predicted = left if i<length else right
                trials.append(dict(length=length,start_leaf=start,hidden_side=f"f{numbers[i//2]}{'rv'[i%2]}",
                                   left=left,right=right,endpoints="agree" if left==right else "differ",
                                   actual=value,nearer_prediction=predicted,outside_majority=baseline,
                                   nearer_hit=int(value==predicted),either_hit=int(value in (left,right)),
                                   majority_hit=int(value==baseline)))
    summary=[]
    for length in (1,2,6):
        for boundary in ("agree","differ","any"):
            subset=[r for r in trials if r["length"]==length and (r["endpoints"]==boundary or boundary=="any")]
            for cls in ("all","herbal","other"):
                sub=[r for r in subset if cls=="all" or (r["actual"]=="herbal")==(cls=="herbal")]
                if not sub:continue
                runs=defaultdict(list)
                for row in sub:runs[row['start_leaf']].append(row)
                summary.append(dict(length=length,endpoints=boundary,actual_class=cls,windows=len(runs),sides=len(sub),
                    nearer_correct=sum(r['nearer_hit'] for r in sub),either_correct=sum(r['either_hit'] for r in sub),
                    baseline_correct=sum(r['majority_hit'] for r in sub),
                    fully_correct_windows=(sum(all(r["nearer_hit"] for r in g) for g in runs.values()) if cls=="all" else "")))
    write(out/"hidden-sides.csv",trials)
    write(out/"results.csv",summary)
    actual_gaps=[]
    for start,length in ((12,1),(59,6),(74,1),(91,2),(97,2),(109,2)):
        left,right=leaves[start-1][1],leaves[start+length][0]
        for i in range(2*length):
            actual_gaps.append(dict(folio_side=f"f{start+i//2}{'rv'[i%2]}",run_length=length,left=left,right=right,
                            inference=left if left==right else f"{left} / {right}",nearer_illustration_class=left if i<length else right))
    write(out/"gap-predictions.csv",actual_gaps)


if __name__=="__main__":
    main()
