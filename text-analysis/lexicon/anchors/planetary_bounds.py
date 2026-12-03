"""Test whether clean Voynich figure labels encode externally specified degree rulers."""
import argparse
import csv
import hashlib
import itertools
import re
from collections import defaultdict
from dataclasses import dataclass, replace
from fractions import Fraction
from functools import cache
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
HASHES = {
    "ZL3b-n.txt": "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc",
    "IT2a-n.txt": "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5",
}
SIGNS = {
    "Aries": ["f70v1","f71r"], "Taurus": ["f71v","f72r1"], "Cancer": ["f72r3"],
    "Leo": ["f72v3"], "Virgo": ["f72v2"], "Libra": ["f72v1"],
    "Scorpio": ["f73r"], "Sagittarius": ["f73v"],
}
HELD = ("Scorpio","Sagittarius")
PLANETS = ("Jupiter","Mars","Mercury","Saturn","Venus")
PLANTED = dict(zip(PLANETS, ["aaaa","ddddd","kkkk","ooooo","yyyy"]))
LABEL = re.compile(r"^<(f[0-9]+[rv][0-9]*)\.([0-9]+),[@&]Lz>\s*(.*)$")
PHASES = tuple(itertools.product((1,-1),range(30)))


@dataclass(frozen=True)
class Slot:
    sign: str
    degree: int
    locus: str
    raw: str
    word: str
    ruler: str


def emit(path, rows):
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def tables():
    result = {}
    with (HERE / "bounds.csv").open() as stream:
        for row in csv.reader(stream):
            if row[0] == "sign":
                continue
            rulers = []
            for cell in row[1:]:
                planet, count = cell.split()
                rulers.extend([planet] * int(count))
            assert len(rulers) == 30 and set(rulers) == set(PLANETS)
            result[row[0]] = rulers
    assert len(result) == 12
    return result


def read_slots(path, rulers):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != HASHES[path.name]:
        raise ValueError(f"Unexpected edition: {path}")
    panels = defaultdict(list)
    for line in data.decode().splitlines():
        match = LABEL.match(line)
        if match:
            panel, index, raw = match.groups()
            raw = re.sub(r"<![^>]*>", "", raw).strip()
            panels[panel].append((f"{panel}.{index}",raw))
    result = []
    for sign,panel_names in SIGNS.items():
        labels = [row for panel in panel_names for row in panels[panel]]
        if len(labels) != 30:
            raise ValueError(f"{sign} has {len(labels)} slots")
        for i, (locus, raw) in enumerate(labels):
            word = raw if re.fullmatch("[a-z]+",raw) else ""
            result.append(Slot(sign,i+1,locus,raw,word,rulers[sign][i]))
    return result


@cache
def similarity(a,b):
    previous = list(range(len(b)+1))
    for i,x in enumerate(a,1):
        current = [i]
        for j,y in enumerate(b,1):
            current.append(min(current[-1]+1,previous[j]+1,previous[j-1]+(x!=y)))
        previous = current
    return 1-Fraction(previous[-1],max(len(a),len(b)))


def dictionary(rows):
    groups = {p:[r.word for r in rows if r.ruler == p and r.word] for p in PLANETS}
    candidates = set(word for words in groups.values() for word in words)
    support = {w:{p:mean(similarity(w,v) for v in words) for p,words in groups.items()}
               for w in candidates}
    top = []
    for p in PLANETS:
        scored = [(support[w][p] - mean(support[w][q] for q in PLANETS if q != p),w)
                  for w in set(groups[p])]
        top.append(sorted(scored,key=lambda item:(-item[0],item[1]))[:len(PLANETS)])
    assignments = []
    for choices in itertools.product(*top):
        score, words = zip(*choices)
        if len(set(words)) == len(PLANETS):
            assignments.append((-sum(score),words))
    best = min(assignments)[1]
    return dict(zip(PLANETS,best))


def row_scores(row, lexicon):
    sim = {p:similarity(row.word,w) for p,w in lexicon.items()}
    nearest = [p for p,d in sim.items() if d == max(sim.values())]
    return nearest, {p:Fraction(int(p in nearest),len(nearest)) for p in PLANETS}


def phase_score(read, points, sequence, phase, parity=None):
    direction, offset = phase
    return sum(points[r.degree][sequence[(offset+direction*(r.degree-1)) % 30]]
               for r in read if parity is None or r.degree % 2 == parity)


def analyze(edition, condition, slots, rulertable):
    training = [r for r in slots if r.sign not in HELD]
    lexicon = dictionary(training)
    lex_rows, forecasts, sign_rows = [],[],[]
    for p,w in lexicon.items():
        support = [r.locus for r in training if r.ruler == p and r.word == w]
        elsewhere = sum(r.word == w and r.ruler != p for r in training)
        lex_rows.append(dict(edition=edition,condition=condition,ruler=p,word=w,
                             training_support=len(support),training_other=elsewhere,
                             supporting_loci=" ".join(support)))

    correct = Fraction(0)
    exact = count = 0
    phase_scores, phases_correct, phases_n = [], Fraction(0), 0
    for sign in HELD:
        rows = [r for r in slots if r.sign == sign]
        read = [r for r in rows if r.word]
        sequence = rulertable[sign]
        points = {}
        literal = {}
        correct_sign = Fraction(0)
        for r in rows:
            predicted, frac, hit = "", "", ""
            if r.word:
                nearest, points[r.degree] = row_scores(r,lexicon)
                predicted = "|".join(nearest)
                frac = float(points[r.degree][r.ruler])
                correct_sign += points[r.degree][r.ruler]
                literal[r.degree] = {p:int(r.word == w) for p,w in lexicon.items()}
                hit = literal[r.degree][r.ruler]
            forecasts.append(dict(edition=edition,condition=condition,sign=sign,
                slot=r.degree,locus=r.locus,raw=r.raw,word=r.word,expected_ruler=r.ruler,
                predicted_rulers=predicted,credit=frac,literal_hit=hit))
        fixed_literal = phase_score(read,literal,sequence,(1,0))
        literal_best = max(phase_score(read,literal,sequence,h) for h in PHASES)
        phase_scores.append([phase_score(read,points,sequence,(1,k)) for k in range(30)])
        odd = {h:phase_score(read,points,sequence,h,1) for h in PHASES}
        best_odd = [h for h,v in odd.items() if v == max(odd.values())]
        even = mean(phase_score(read,points,sequence,h,0) for h in best_odd)
        even_n = sum(r.degree % 2 == 0 for r in read)
        phases_correct += even
        phases_n += even_n
        count += len(read)
        correct += correct_sign
        exact += fixed_literal
        sign_rows.append(dict(edition=edition,condition=condition,sign=sign,
            slots=len(rows),readable=len(read),distinct_words=len({r.word for r in read}),
            fixed_literal=fixed_literal,max_literal_any_origin_direction=literal_best,
            correct_credit=float(correct_sign),accuracy=float(correct_sign / len(read)),
            tied_odd_phase_fits=len(best_odd),even_n=even_n,even_credit=float(even)))
    null = [sum(pair) for pair in itertools.product(*phase_scores)]
    assert len(null) == 900
    mean_null = mean(null) / count
    summary = dict(edition=edition,condition=condition,train_clean=sum(bool(r.word) for r in training),
                   held_raw=60,held_clean=count,correct_credit=float(correct),
                   accuracy=float(correct/count),null_mean=float(mean_null),null_phase_combinations=len(null),
                   at_least_observed=sum(n >= correct for n in null),
                   exact_one_sided_p=float(Fraction(sum(n>=correct for n in null),len(null))),
                   exact_clean_hits=exact,phase_fit_even_n=phases_n,phase_fit_even_accuracy=float(phases_correct/phases_n))
    if condition == "planted":
        assert lexicon == PLANTED and correct == count and exact == count
    return lex_rows,forecasts,sign_rows,summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs",type=Path,default=HERE.parents[2]/"inputs/transcriptions")
    parser.add_argument("--output",type=Path,default=HERE)
    args = parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    rulertable = tables()
    dictionaries,forecasts,signs,summaries = [],[],[],[]
    for edition in HASHES:
        rows = read_slots(args.inputs/edition,rulertable)
        control = [replace(r,word=PLANTED[r.ruler],raw=PLANTED[r.ruler]) if r.word else r for r in rows]
        for condition,source in (("observed",rows),("planted",control)):
            lex,f,s,summary = analyze(edition,condition,source,rulertable)
            dictionaries.extend(lex)
            forecasts.extend(f)
            signs.extend(s)
            summaries.append(summary)
    for name,rows in (("word-candidates",dictionaries),("held-out-slots",forecasts),
                      ("per-sign",signs),("results",summaries)):
        emit(args.output/f"{name}.csv",rows)


if __name__ == "__main__":
    main()
