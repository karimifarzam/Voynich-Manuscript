"""Test three EVA alternations at ordinary separators and drawing interruptions."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from statistics import NormalDist

import numpy as np

import ivtff
from common import write_csv


FAMILIES = (("k/t", "k", "t"), ("sh/ch", "sh", "ch"), ("-ey/-dy", "ey", "dy"))
NULL_CRITICAL = NormalDist().inv_cdf(1 - .05 / 18) + NormalDist().inv_cdf(.8)
SEED = 20261201


def variant(token, family):
    if not token.clean:
        return None
    name, first, second = family
    units = token.units
    if name.startswith("-"):
        ending = "".join(units[-2:])
        if ending not in (first, second):
            return None
        return ("".join(units[:-2]) + "_", int(ending == first))
    indices = [i for i, u in enumerate(units) if u in (first, second)]
    if len(indices) != 1:
        return None
    i = indices[0]
    return ("".join(units[:i]) + "_" + "".join(units[i+1:]), int(units[i] == first))


@dataclass(frozen=True)
class Edge:
    a: int
    b: int
    page: str
    line: int
    left_pos: int
    lag: int
    half: int
    gap: bool


def inventory(pages, family):
    tokens, lines = [], []
    base_outcomes = defaultdict(set)
    for page, locus, _ in ivtff.paragraph_lines(pages):
        indices = []
        for position, token in enumerate(locus.tokens):
            result = variant(token, family)
            if result is None:
                indices.append(None)
                continue
            base, outcome = result
            half = int(2 * position >= len(locus.tokens))
            base_outcomes[base].add(outcome)
            indices.append(len(tokens))
            tokens.append((page.name, base, half, outcome, token.text))
        lines.append((page.name, locus, indices))

    edges, potential = [], Counter()
    for page, locus, indices in lines:
        for end in range(1, len(indices)):
            for lag in range(1, min(3, end) + 1):
                start = end - lag
                window = locus.tokens[start:end+1]
                separators = [t.sep for t in window[1:]]
                if any(not t.clean for t in window) or any(s not in (".", "-") for s in separators):
                    continue
                gaps = separators.count("-")
                if gaps > 1:
                    continue
                potential[(lag, bool(gaps))] += 1
                a, b = indices[start], indices[end]
                if a is None or b is None:
                    continue
                left_base, right_base = tokens[a][1], tokens[b][1]
                if (left_base == right_base or len(base_outcomes[left_base]) < 2
                        or len(base_outcomes[right_base]) < 2):
                    continue
                edges.append(Edge(a, b, page, locus.number, start+1, lag, tokens[b][2], bool(gaps)))
    return tokens, edges, potential


def shuffled_choices(tokens, draws, rng):
    groups = defaultdict(list)
    outcomes = np.array([t[3] for t in tokens], dtype=bool)
    for index, token in enumerate(tokens):
        groups[token[:3]].append(index)
    probabilities = np.empty(len(tokens))
    shuffled = np.empty((len(tokens), draws), dtype=bool)
    for indices in groups.values():
        n, k = len(indices), int(outcomes[indices].sum())
        probabilities[indices] = k/n
        if k in (0, n):
            shuffled[indices] = bool(k)
        else:
            ranks = rng.random((n, draws))
            selected = np.argpartition(ranks, k-1, axis=0)[:k]
            choices = np.zeros_like(ranks, dtype=bool)
            np.put_along_axis(choices, selected, True, axis=0)
            shuffled[indices] = choices
    return outcomes, probabilities, shuffled


def uncertainty(by_page, draws, rng):
    if len(by_page) < 2:
        return "", ""
    values = np.asarray(list(by_page.values()))
    picks = rng.integers(len(values), size=(draws, len(values)))
    sums = values[picks].sum(axis=1)
    low, high = np.quantile(sums[:, 0] / sums[:, 1], [.025, .975])
    return round(100 * low, 3), round(100 * high, 3)


def summarize(edition, family, distance, test, by_page, null, draws, rng, **info):
    numerator, denominator = np.sum(list(by_page.values()), axis=0) if by_page else (0, 0)
    row = dict(edition=edition, family=family, lag=distance, test=test, **info,
               panels=len(by_page), excess_pp="", low95_pp="", high95_pp="",
               random_effect_sd_pp="", approx_80pct_mde_pp="", p_raw=1., p_holm18="")
    if denominator:
        real = numerator / denominator
        tol = 1e-12
        tail = null <= real+tol if test == "gap minus matched clear" else null >= real-tol
        std = float(null.std(ddof=1))
        low, high = uncertainty(by_page, draws, rng)
        row.update(excess_pp=round(100*real, 3), low95_pp=low, high95_pp=high,
                   random_effect_sd_pp=round(100*std, 3),
                   approx_80pct_mde_pp=round(100*NULL_CRITICAL*std, 3) if std > 1e-12 else "",
                   p_raw=(1+int(tail.sum()))/(draws+1))
    return row


def analyze_edition(pages, edition, family, draws, rng):
    tokens, edges, potential = inventory(pages, family)
    outcomes, p, shuffled = shuffled_choices(tokens, draws, rng)
    rows, examples = [], []
    for lags, distance in [((1,), "1"), ((2, 3), "2-3")]:
        pair = [e for e in edges if e.lag in lags]
        a = np.array([e.a for e in pair], dtype=int)
        b = np.array([e.b for e in pair], dtype=int)
        gap = np.array([e.gap for e in pair], dtype=bool)
        same = outcomes[a] == outcomes[b]
        expected = p[a]*p[b] + (1-p[a])*(1-p[b])
        movable = (expected > 0) & (expected < 1)
        resid = same - expected
        for flag, test in [(False, "clear"), (True, "gap")]:
            pick = np.flatnonzero(gap == flag)
            by_page = defaultdict(lambda: np.zeros(2))
            for j in pick:
                by_page[pair[j].page] += (resid[j], 1)
            null = np.zeros(draws)
            # Bound temporary array size on large ordinary-space samples.
            for chunk in np.array_split(pick, max(1, (len(pick)+499)//500)):
                null += (shuffled[a[chunk]] == shuffled[b[chunk]]).sum(axis=0)
            if len(pick):
                null = (null - expected[pick].sum()) / len(pick)
            rows.append(summarize(edition, family[0], distance, test, by_page, null, draws, rng,
                        all_clean_windows=sum(potential[lag, flag] for lag in lags),
                        scored_windows=len(pick), varying_windows=int(movable[pick].sum()),
                        agreement_pct=round(100*same[pick].mean(),3) if len(pick) else "",
                        expected_pct=round(100*expected[pick].mean(),3) if len(pick) else "",
                        matched_clear_windows=""))
        cells = defaultdict(list)
        for j, e in enumerate(pair):
            cells[e.page, e.lag, e.half].append(j)
        by_page = defaultdict(lambda: np.zeros(2))
        null = np.zeros(draws)
        n_clear, n_gap, n_vary = 0, 0, 0
        for (page, _, _), group in cells.items():
            tags = gap[group]
            ng, nc = int(tags.sum()), int((~tags).sum())
            if not ng or not nc:
                continue
            scores = resid[group]
            # Correlate the continuously ordered score list and each circular
            # displacement of the gap mask. Position zero is the true layout.
            gap_sums = np.fft.irfft(np.conj(np.fft.rfft(tags))*np.fft.rfft(scores), n=len(group))
            differences = gap_sums - (ng/nc)*(scores.sum()-gap_sums)
            by_page[page] += (differences[0], ng)
            null += differences[rng.integers(len(group), size=draws)]
            n_gap += ng
            n_clear += nc
            n_vary += int(movable[np.asarray(group)[tags]].sum())
        rows.append(summarize(edition, family[0], distance, "gap minus matched clear", by_page,
                    null / max(1, n_gap), draws, rng, all_clean_windows="", scored_windows=n_gap,
                    varying_windows=n_vary, agreement_pct="", expected_pct="", matched_clear_windows=n_clear))
        if distance == "1":
            for agree in (True, False):
                selected = next((j for j in range(len(pair)) if gap[j] and same[j] == agree and movable[j]), None)
                if selected is not None:
                    e = pair[selected]
                    examples.append(dict(edition=edition, family=family[0], locus=f"{e.page}.{e.line}",
                                    left_index_1based=e.left_pos, left=tokens[e.a][4], right=tokens[e.b][4],
                                    left_base=tokens[e.a][1], right_base=tokens[e.b][1], same=int(agree)))
    return rows, examples


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, default=ivtff.DEFAULT_INPUTS)
    parser.add_argument("--output", type=Path, default=Path(__file__).parent)
    parser.add_argument("--draws", type=int, default=1999)
    args = parser.parse_args()
    if args.draws < 2:
        parser.error("--draws must be at least 2")
    rows, examples = [], []
    for ed_index, edition in enumerate(("ZL", "IT")):
        pages = ivtff.load(edition, args.inputs)
        for f_index, family in enumerate(FAMILIES):
            rng = np.random.default_rng(SEED+ed_index*1000+f_index)
            results, samples = analyze_edition(pages, edition, family, args.draws, rng)
            rows.extend(results)
            examples.extend(samples)
    primary = sorted((r for r in rows if r['lag'] == '1'), key=lambda r: r['p_raw'])
    assert len(primary) == 18
    adjusted = 0.
    for rank, row in enumerate(primary):
        adjusted = max(adjusted, min(1., row['p_raw']*(len(primary)-rank)))
        row['p_holm18'] = round(adjusted,6)
    args.output.mkdir(parents=True, exist_ok=True)
    write_csv(args.output / "variant-tests.csv", rows)
    write_csv(args.output / "variant-examples.csv", examples)


if __name__ == "__main__":
    main()
