"""Compare the ten upper/lower inscription pairs drawn on f75v."""

import argparse
import csv
import itertools
import math
import sys
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "text-analysis"))
from boundaries import ivtff


def units(word, mode):
    return tuple(ivtff.UNIT.findall(word) if mode == "grouped" else word)


def distance(a, b):
    prior = list(range(len(b) + 1))
    for i, x in enumerate(a, start=1):
        current = [i]
        for j, y in enumerate(b, start=1):
            current.append(min(current[-1] + 1, prior[j] + 1, prior[j - 1] + (x != y)))
        prior = current
    return prior[-1]


def similarity(a, b):
    return 1 - Fraction(distance(a, b), max(len(a), len(b)))


def pattern(seq):
    lookup = {}
    return tuple(lookup.setdefault(c, len(lookup)) for c in seq)


NAMES = "לאה", "רחל"
TARGET = pattern("".join(NAMES))


def fits(a, b):
    if len(a) != 3 or len(b) != 3:
        return False
    for x, y in ((a, b), (b, a)):
        if pattern(x + y) == TARGET or pattern(x[::-1] + y[::-1]) == TARGET:
            return True
    return False


def cols(edition, gaps):
    raw = ivtff.read_bytes(ivtff.EDITIONS[edition])
    loci = {}
    for line in raw.splitlines():
        m = ivtff.LOCUS.match(line)
        if not m or m[1] != "f75v" or not 18 <= int(m[2]) <= 37:
            continue
        n = int(m[2])
        assert m[4] == "Ln" and m[3] == ("@" if n % 2 == 0 else "+")
        # Only the expression following the locator is adapted.
        expression = m[5]
        selected = expression.replace(",", "") if gaps == "join" else expression
        tokens, _, _ = ivtff._tokens(selected)
        text = tokens[0].text if len(tokens) == 1 and tokens[0].clean else None
        loci[n] = (expression, text)
    assert len(loci) == 20
    return [(i + 1, loci[18 + i * 2], loci[19 + i * 2]) for i in range(10)]


def assignments(matrix, columns, local):
    n = len(columns)

    @lru_cache(None)
    def distributions(used):
        i = used.bit_count()
        if i == n:
            return Counter({0: 1})
        counts = Counter()
        for j in range(n):
            if used & (1 << j):
                continue
            if local and (columns[i] - 1) // 2 != (columns[j] - 1) // 2:
                continue
            for subtotal, number in distributions(used | (1 << j)).items():
                counts[matrix[i][j] + subtotal] += number
        return counts

    return distributions(0)


def quantile(distribution, fraction):
    target = math.ceil(sum(distribution.values()) * fraction)
    cumulative = 0
    for score, n in sorted(distribution.items()):
        cumulative += n
        if cumulative >= target:
            return score


def export(path, rows):
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def run(out):
    assert TARGET == (0, 1, 2, 3, 4, 0)
    assert fits("abc", "dea") and fits("dea", "abc") and fits("cba", "aed")
    assert not fits("abc", "dec") and not fits("abc", "ada")
    records, summary, combinations = [], [], []
    for edition, gaps, signs in itertools.product(
        ("IT", "ZL"), ("split", "join"), ("grouped", "constituent")
    ):
        context = dict(edition=edition, doubtful_gaps=gaps, signs=signs)
        selected = []
        word_counts = Counter()
        rawcols = cols(edition, gaps)
        for i, (raw_a, wa), (raw_b, wb) in rawcols:
            for w in (wa, wb):
                if w is not None:
                    word_counts[w] += 1
            a, b = (units(w, signs) if w is not None else None for w in (wa, wb))
            eligible = a is not None and b is not None
            records.append(
                dict(
                    **context,
                    column=i,
                    upper_locus=f"f75v.{16 + i * 2}",
                    lower_locus=f"f75v.{17 + i * 2}",
                    upper_reading=raw_a,
                    lower_reading=raw_b,
                    upper_units=" ".join(a or ()),
                    lower_units=" ".join(b or ()),
                    eligible=int(eligible),
                    similarity=float(similarity(a, b)) if eligible else "",
                    length_3_and_3=int(len(a) == len(b) == 3) if eligible else "",
                    name_pattern_fits=int(fits(a, b)) if eligible else "",
                )
            )
            if eligible:
                selected.append((i, a, b))
        cols_ok = [item[0] for item in selected]
        matrix, actual, wrong = [], Counter(), Counter()
        for i, a, _ in selected:
            row = []
            for j, _, b in selected:
                score = similarity(a, b)
                row.append(score)
                count = actual if i == j else wrong
                name_fit = fits(a, b)
                count["pairs"] += 1
                count["three_each"] += len(a) == len(b) == 3
                count["fits"] += name_fit
                combinations.append(
                    dict(
                        **context,
                        upper_column=i,
                        lower_column=j,
                        drawn_pair=int(i == j),
                        length_3_and_3=int(len(a) == len(b) == 3),
                        name_pattern_fits=int(name_fit),
                    )
                )
            matrix.append(row)
        scale = math.lcm(*(v.denominator for row in matrix for v in row))
        int_matrix = [[int(v * scale) for v in row] for row in matrix]
        n = len(selected)
        observed = sum(int_matrix[i][i] for i in range(n))
        for local in (False, True):
            dist = assignments(int_matrix, cols_ok, local)
            total = sum(dist.values())
            above = sum(count for score, count in dist.items() if score >= observed)
            expected = sum(score * count for score, count in dist.items()) / total
            fac = scale * n
            assert local or total == math.factorial(n)
            pairs = Counter((a, b) for i, a, b in selected)
            summary.append(
                dict(
                    **context,
                    control="neighbor swaps" if local else "all reassignments",
                    columns=n,
                    upper_lower_identical=sum(a == b for i, a, b in selected),
                    repeated_clean_word_types=" ".join(
                        sorted(w for w, c in word_counts.items() if c > 1)
                    ),
                    repeated_complete_pair_types=sum(c > 1 for c in pairs.values()),
                    observed_similarity=round(observed / fac, 6),
                    mean_reassignment_similarity=round(expected / fac, 6),
                    null_low=round(quantile(dist, 0.025) / fac, 6),
                    null_high=round(quantile(dist, 0.975) / fac, 6),
                    assignments=total,
                    at_least_observed=above,
                    exact_upper_fraction=round(above / total, 7),
                    actual_3_3=actual["three_each"],
                    actual_names_fit=actual["fits"],
                    wrong_pairs=wrong["pairs"],
                    wrong_3_3=wrong["three_each"],
                    wrong_names_fit=wrong["fits"],
                )
            )
    out.mkdir(exist_ok=True, parents=True)
    for name, rows in (
        ("columns", records),
        ("summary", summary),
        ("cross-pairs", combinations),
    ):
        export(out / (name + ".csv"), rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, default=HERE)
    run(p.parse_args().output)
