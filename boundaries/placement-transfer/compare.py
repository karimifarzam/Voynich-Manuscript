"""Select one spelling in even IT quires and test its paragraph placement on odd quires."""

import argparse
import math
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common
import ivtff

SEED = 6120201


@dataclass
class Start:
    panel: str
    quire: int
    locus: str
    word: str
    unit: str
    initial: bool
    context: str


def records(edition, inputs, even):
    rows = []
    pages = ivtff.load(edition, inputs)
    for p in pages:
        if len(p.quire) != 1:
            continue
        q = ord(p.quire) - 64
        if (q % 2 == 0) != even:
            continue
        for line in p.loci:
            if line.kind not in common.PARAGRAPH or not line.tokens or not line.tokens[0].clean:
                continue
            t = line.tokens[0]
            context = " ".join(x.text if x.clean else "[" + x.text + "]" for x in line.tokens[:5])
            rows.append(
                Start(
                    p.name, q, line.ident, t.text, ivtff.first_unit(t.text), t.para_start, context
                )
            )
    return rows


def strata(rows):
    out = defaultdict(list)
    for r in rows:
        out[r.panel, r.unit].append(r)
    return out


def moments(n, p, k):
    mean = k * p / n
    var = k * (p / n) * (1 - p / n) * (n - k) / (n - 1) if n > 1 else 0.0
    return mean, var


def panel_counts(groups, word):
    out = []
    unit = ivtff.first_unit(word)
    for (_, u), rows in groups.items():
        if u != unit:
            continue
        n, p, k, o = (
            len(rows),
            sum(r.initial for r in rows),
            sum(r.word == word for r in rows),
            sum(r.word == word and r.initial for r in rows),
        )
        e, v = moments(n, p, k)
        out.append(dict(panel=rows[0].panel, quire=rows[0].quire, n=n, p=p, k=k, o=o, e=e, v=v))
    return out


def ranking(train):
    groups = strata(train)
    counts = Counter(r.word for r in train)
    out = []
    for word, n in counts.items():
        if n < 8:
            continue
        data = panel_counts(groups, word)
        represented = [r for r in data if r["k"] > 0]
        qs = len({r["quire"] for r in represented})
        active = sum(r["v"] > 0 for r in data)
        if len(represented) < 4 or qs < 2 or active < 3:
            continue
        o = sum(r["o"] for r in data)
        e, v = sum(r["e"] for r in data), sum(r["v"] for r in data)
        score = (o - e) / math.sqrt(1 + v)
        out.append(
            dict(
                word=word,
                opening=ivtff.first_unit(word),
                occurrences=n,
                panels=len(represented),
                quires=qs,
                informative_panels=active,
                observed_paragraph_starts=o,
                expected_paragraph_starts=e,
                conditional_variance=v,
                score=score,
            )
        )
    return sorted(out, key=lambda r: (-r["score"], r["word"]))


def distribution(n, p, k):
    """Exact finite conditional count distribution for one panel and opening unit."""
    mass = np.zeros(min(p, k) + 1)
    for x in range(max(0, p + k - n), len(mass)):
        mass[x] = math.comb(p, x) * math.comb(n - p, k - x) / math.comb(n, k)
    return mass


def test(edition, rows, word):
    group = panel_counts(strata(rows), word)
    mass = np.array([1.0])
    totals = Counter()
    quire = defaultdict(lambda: np.zeros(2))
    panels = []
    for r in group:
        n, p, k, o, e, v = (r[a] for a in ("n", "p", "k", "o", "e", "v"))
        mass = np.convolve(mass, distribution(n, p, k))
        for c in ["n", "p", "k", "o", "e", "v"]:
            totals[c] += r[c]
        if k:
            quire[r["quire"]] += np.array([o - e, k])
        panels.append(
            dict(
                edition=edition,
                word=word,
                panel=r["panel"],
                quire=r["quire"],
                same_opening_opportunities=n,
                paragraph_starts=p,
                continuations=n - p,
                target_occurrences=k,
                target_paragraph_starts=o,
                target_continuations=k - o,
                expected_paragraph_starts=e,
                variance=v,
                informative=int(v > 0),
            )
        )
    assert np.isclose(mass.sum(), 1.0) and np.isclose(np.arange(len(mass)) @ mass, totals["e"])
    lo, hi = np.searchsorted(mass.cumsum(), [0.025, 0.975])
    n, p, k, o, e = (totals[x] for x in ("n", "p", "k", "o", "e"))
    diff = 100 * (o - e) / k if k else ""
    ci = ["", ""]
    if len(quire) >= 5:
        values = np.array(list(quire.values()))
        rng = np.random.default_rng(SEED)
        draws = values[rng.integers(len(values), size=(4000, len(values)))].sum(1)
        ci = np.percentile(100 * draws[:, 0] / draws[:, 1], [2.5, 97.5]).tolist()
    sensitivity = dict(
        edition=edition,
        target=word,
        unit=ivtff.first_unit(word),
        odd_all_clean_line_starts=len(rows),
        same_opening_opportunities=n,
        panels_with_same_opener=len(group),
        target_panels=sum(r["k"] > 0 for r in group),
        target_quires=len(quire),
        informative_target_panels=sum(r["v"] > 0 for r in group),
        target_paragraph_starts=o,
        target_continuations=k - o,
        other_same_unit_paragraph_starts=p - o,
        other_same_unit_continuations=n - p - k + o,
        expected_target_paragraph_starts=e,
        null_p025=int(lo),
        null_p975=int(hi),
        one_sided_exact_p=mass[o:].sum(),
        target_initial_rate_pct=100 * o / k if k else "",
        target_null_rate_pct=100 * e / k if k else "",
        excess_initial_placement_pp=diff,
        quire_boot_p025=ci[0],
        quire_boot_p975=ci[1],
    )
    cases = [
        dict(
            edition=edition,
            word=word,
            quire=r.quire,
            locus=r.locus,
            role="paragraph start" if r.initial else "continuation",
            first_five_tokens=r.context,
        )
        for r in rows
        if r.word == word
    ]
    return {"test": [sensitivity], "panels": panels, "cases": cases}


def formatted(row):
    return {k: f"{v:.6f}" if isinstance(v, (float, np.floating)) else v for k, v in row.items()}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--inputs", type=Path, default=ivtff.DEFAULT_INPUTS)
    cli.add_argument("--output", type=Path, default=HERE)
    args = cli.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    ranked = ranking(records("IT", args.inputs, True))
    if not ranked or ranked[0]["score"] <= 0:
        raise SystemExit("No candidate passed the frozen positive-score selection.")
    candidate = ranked[0]["word"]
    tables = defaultdict(list)
    tables["ranking"] = [dict(rank=i + 1, **r) for i, r in enumerate(ranked)]
    for edition in ("IT", "ZL"):
        for name, rows in test(edition, records(edition, args.inputs, False), candidate).items():
            tables[name] += rows
    for name, rows in tables.items():
        common.write_csv(args.output / ("placement-" + name + ".csv"), [formatted(r) for r in rows])


if __name__ == "__main__":
    main()
