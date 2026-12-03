"""Compare Fontana's decrypted hydraulic prose to length- and leaf-matched Voynich samples."""

import argparse
import csv
import hashlib
import random
import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "text-analysis"))
from boundaries import ivtff

DRAWS = 4999
SEED = 14201430


def score(words):
    """Like-edge collision probability minus cross-edge collision probability, without self-pairs."""
    first = Counter(w[0] for w in words)
    last = Counter(w[-1] for w in words)
    n = len(words)
    same = sum(x * (x - 1) for c in (first, last) for x in c.values())
    opposite = sum(x * last[k] for k, x in first.items()) - sum(w[0] == w[-1] for w in words)
    return (same - 2 * opposite) / (2 * n * (n - 1))


def read_latin():
    samples = {}
    source = HERE / "fontana.csv"
    print("fontana.csv SHA256", hashlib.sha256(source.read_bytes()).hexdigest())
    with source.open() as f:
        for row in csv.DictReader(f):
            words = row["cipher_prose"].lower().replace("v", "u").replace("j", "i").split()
            samples[row["folio"]] = [w for w in words if re.fullmatch("[a-z]{3,7}", w)]
    return samples


def pools(edition, section, grouped):
    leaves = defaultdict(lambda: defaultdict(list))
    for page in ivtff.load(edition):
        if page.section != section:
            continue
        for line in page.loci:
            if line.kind not in ("P0", "P1"):
                continue
            for token in line.tokens:
                if token.clean:
                    word = tuple(token.units if grouped else token.text)
                    if 3 <= len(word) <= 7:
                        leaves[page.leaf][len(word)].append(word)
    return leaves


def interval(values):
    s = sorted(values)
    return [round(x,6) for x in (s[int(.025*len(s))], statistics.median(s), s[int(.975*len(s))])]


def source_control(samples):
    all_words = sum(samples.values(), [])
    alphabet = sorted(set("".join(all_words)))
    key = {letter: ord("☀")+i for i, letter in enumerate(alphabet)}
    observed = score(all_words)
    renamed = score([tuple(key[c] for c in w) for w in all_words])
    assert renamed == observed
    rng = random.Random(SEED)
    draws = [score([w if rng.getrandbits(1) else w[::-1] for w in all_words]) for _ in range(DRAWS)]
    lo, median, hi = interval(draws)
    rows = [dict(sample="all", words=len(all_words), observed=round(observed,6),
                 bijection_score=round(renamed,6), reversed_null_low=lo,reversed_null_median=median,
                 reversed_null_high=hi, excess_flips_p=round((1+sum(x>=observed for x in draws))/(DRAWS+1),6))]
    for f, words in samples.items():
        rows.append(dict(sample=f, words=len(words), observed=round(score(words),6)))
    return observed,rows


def compare(edition, section, grouped, samples, fontana):
    pool = pools(edition, section, grouped)
    quotas = [Counter(map(len,words)) for words in samples.values()]
    eligible = [[leaf for leaf, by_length in pool.items()
                 if all(len(by_length[length]) >= n for length,n in quota.items())] for quota in quotas]
    thirds = set(eligible[2])
    distinct_triples = sum(len(thirds) - int(a in thirds) - int(b in thirds)
                           for a in eligible[0] for b in eligible[1] if a != b)
    if not distinct_triples:
        raise ValueError(f"No eligible triple for {edition}, {section}, {grouped}.")
    rng = random.Random(SEED)
    scores = []
    for _ in range(DRAWS):
        while True:
            leaves = [rng.choice(all_leaves) for all_leaves in eligible]
            if len(set(leaves)) == 3:
                break
        drawn = []
        for leaf, quota in zip(leaves, quotas):
            for length, n in quota.items():
                drawn.extend(rng.sample(pool[leaf][length], n))
        scores.append(score(drawn))
    lo,median,hi = interval(scores)
    return dict(edition=edition, section=section, units="grouped EVA" if grouped else "constituent EVA",
                source_tokens=sum(sum(q.values()) for q in quotas), distinct_eligible_leaf_triples=distinct_triples,
                leaves_f22v=len(eligible[0]),leaves_f26v=len(eligible[1]),leaves_f27r=len(eligible[2]),
                fontana=round(fontana,6),voynich_low=lo,voynich_median=median,voynich_high=hi,
                draws_below=sum(v<fontana for v in scores),draws_equal=sum(v==fontana for v in scores),
                draws_above=sum(v>fontana for v in scores),draws=DRAWS)


def write(path, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE)
    output = parser.parse_args().output
    output.mkdir(parents=True, exist_ok=True)
    samples = read_latin()
    fontana, control = source_control(samples)
    write(output / "fontana-results.csv", control)
    words = [dict(folio=f,eligible_position=i,length=len(w),normalized_word=w,
                  first=w[0],last=w[-1]) for f,words in samples.items() for i,w in enumerate(words,1)]
    write(output / "fontana-words.csv", words)
    rows = [compare(edition,section,grouped,samples,fontana)
            for section in ("biological","herbal") for grouped in (True,False) for edition in ("IT","ZL")]
    write(output / "matched-results.csv", rows)


if __name__ == "__main__":
    main()
