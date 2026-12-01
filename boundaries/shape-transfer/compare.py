"""Predict same-line, one-edge-matched gap contrasts on held-out physical quires."""

import argparse
import hashlib
import importlib
import itertools
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common
import distance
import ivtff

line_study = importlib.import_module("line-width.compare")
SEED = 610212
PERMUTATIONS = 199
PENALTY = 20
MIN_COUNT = 10


@dataclass
class Site:
    locus: str
    quire: int
    point: object
    numeric: list

    @property
    def edge(self):
        return self.point.end, self.point.start


def read_data(edition, inputs):
    pages = ivtff.load(edition, inputs)
    boxes = distance.load_boxes()
    located, _ = distance.align(pages, boxes)
    training, testing = [], []
    for page in pages:
        if page.name not in boxes or len(page.quire) != 1:
            continue
        q = ord(page.quire) - ord("A") + 1
        order = {id(box): i for i, box in enumerate(boxes[page.name])}
        for line in page.loci:
            if line.kind not in common.PARAGRAPH:
                continue
            sites = []
            last = len(line.tokens) - 1
            for point in line_study.junctions(line, located, order):
                i = point.index
                a, b = line.tokens[i - 1 : i + 1]
                left, right = located[id(a)], located[id(b)]
                numeric = [
                    i == 1,
                    i == last,
                    i / last,
                    *left[3:5],
                    *right[3:5],
                    len(a.units),
                    len(b.units),
                ]
                sites.append(Site(line.ident, q, point, numeric))
            if len(sites) >= 2:
                (testing if q % 2 else training).append(sites)
    return training, testing


def select(sites):
    choices = []
    for a, b in itertools.combinations(range(len(sites)), 2):
        first, second = sites[a], sites[b]
        pa, pb = first.point, second.point
        if pb.index - pa.index < 2 or ((pa.end == pb.end) + (pa.start == pb.start)) != 1:
            continue
        tie = hashlib.sha256(f"shape1|{first.locus}|{pa.index}|{pb.index}".encode()).digest()
        choices.append((tie, a, b))
    if not choices:
        return None
    _, a, b = min(choices)
    return a, b


class Encoding:
    def __init__(self, sites):
        self.ends = {k: i for i, k in enumerate(sorted({s.point.end for s in sites}))}
        self.starts = {
            k: i + len(self.ends) for i, k in enumerate(sorted({s.point.start for s in sites}))
        }
        counts = Counter(s.edge for s in sites)
        self.pairs = {
            k: i for i, k in enumerate(sorted(k for k, n in counts.items() if n >= MIN_COUNT))
        }
        self.known = set(counts)

    def matrices(self, sites):
        marginals = len(self.ends) + len(self.starts)
        additive = np.zeros((len(sites), marginals + len(sites[0].numeric)))
        pairs = np.zeros((len(sites), len(self.pairs)))
        for i, s in enumerate(sites):
            if s.point.end in self.ends:
                additive[i, self.ends[s.point.end]] = 1
            if s.point.start in self.starts:
                additive[i, self.starts[s.point.start]] = 1
            additive[i, marginals:] = s.numeric
            if s.edge in self.pairs:
                pairs[i, self.pairs[s.edge]] = 1
        return additive, pairs


def unpack(lines):
    flat = [s for line in lines for s in line]
    bounds = np.cumsum([0] + [len(line) for line in lines])
    sections = [slice(a, b) for a, b in zip(bounds, bounds[1:])]
    return flat, sections


def centered(values, sections):
    result = values.copy()
    for sl in sections:
        result[sl] -= values[sl].mean(axis=0)
    return result


def shuffled(residual, sections, rng, reps):
    """Each column independently permutes residuals within every original line."""
    out = np.empty((len(residual), reps))
    for sl in sections:
        block = residual[sl]
        order = rng.random((len(block), reps)).argsort(axis=0)
        out[sl] = block[order]
    return out


class Fit:
    def __init__(self, additive, pairs):
        gram = additive.T @ additive
        self.linear = np.linalg.pinv(gram, rcond=1e-10, hermitian=True) @ additive.T
        self.projection = self.linear @ pairs
        z = pairs - additive @ self.projection
        self.interaction = np.linalg.solve(z.T @ z + PENALTY * np.eye(z.shape[1]), z.T)

    def corrected(self, a, p):
        return p - a @ self.projection


def planted(sites, known):
    def offset(s):
        if s.edge not in known:
            return 0
        h = hashlib.sha256(("shape-plant|" + "|".join(s.edge)).encode()).digest()
        return 3.0 if h[0] < 128 else -3.0

    return np.array([offset(s) for s in sites])


def delta(x, index):
    return x[index[:, 1]] - x[index[:, 0]]


def interval(quire, improvement):
    unique = np.unique(quire)
    counts = np.array([(quire == q).sum() for q in unique])
    totals = np.array([improvement[quire == q].sum() for q in unique])
    rng = np.random.default_rng(SEED + 2)
    sample = rng.integers(len(unique), size=(4000, len(unique)))
    limits = np.percentile(totals[sample].sum(axis=1) / counts[sample].sum(axis=1), [2.5, 97.5])
    signs = np.array(list(itertools.product([-1.0, 1.0], repeat=len(unique))))
    p = np.mean(abs(signs @ totals) >= abs(totals.sum()) - 1e-9)
    return *limits, p, int((totals > 0).sum())


def fmt(x):
    return f"{x:.6f}"


def score_rows(edition, cohort, outcome, which, quire, y, base, enhanced):
    rows = []
    for name, idx in [
        ("all", which),
        *[(str(q), which & (quire == q)) for q in sorted(set(quire))],
    ]:
        if not idx.any():
            continue
        e0 = (y[idx] - base[idx]) ** 2
        e1 = (y[idx] - enhanced[idx]) ** 2
        improvement = e0 - e1
        ci_lo, ci_hi, sign_p, positive = (None,) * 4
        if name == "all":
            ci_lo, ci_hi, sign_p, positive = interval(quire[idx], improvement)
        rows.append(
            dict(
                edition=edition,
                cohort=cohort,
                outcome=outcome,
                quire=name,
                lines=int(idx.sum()),
                additive_RMSE_px=fmt(np.sqrt(e0.mean())),
                pair_RMSE_px=fmt(np.sqrt(e1.mean())),
                improvement_MSE_px2=fmt(improvement.mean()),
                quire_boot_p025="" if ci_lo is None else fmt(ci_lo),
                quire_boot_p975="" if ci_hi is None else fmt(ci_hi),
                two_sided_sign_p="" if sign_p is None else fmt(sign_p),
                positive_quires="" if positive is None else positive,
                contributing_quires=len(set(quire[idx])),
            )
        )
    return rows


def analyze(edition, inputs):
    trainlines, testlines = read_data(edition, inputs)
    train, tslices = unpack(trainlines)
    test, hslices = unpack(testlines)
    index = []
    for sites, sl in zip(testlines, hslices):
        ij = select(sites)
        if ij:
            index.append([sl.start + ij[0], sl.start + ij[1]])
    index = np.array(index)
    quire = np.array([test[i].quire for i, j in index])
    same_end = np.array([test[i].point.end == test[j].point.end for i, j in index])
    all_sites = np.ones(len(index), dtype=bool)
    schema = Encoding(train)
    a, p = schema.matrices(train)
    a, p = centered(a, tslices), centered(p, tslices)
    h, hp = schema.matrices(test)
    model = Fit(a, p)
    z = model.corrected(h, hp)
    dh, dz = delta(h, index), delta(z, index)
    yt = centered(np.array([s.point.width for s in train], dtype=float), tslices)
    yh = np.array([s.point.width for s in test], dtype=float)
    y = delta(yh, index)
    alpha = model.linear @ yt
    residual = yt - a @ alpha
    beta = model.interaction @ residual
    base = dh @ alpha
    full = base + dz @ beta
    summary = []
    for what, mask in [
        ("all", all_sites),
        ("matched ending", same_end),
        ("matched opening", ~same_end),
    ]:
        summary += score_rows(edition, what, "manuscript", mask, quire, y, base, full)

    noise = shuffled(residual, tslices, np.random.default_rng(SEED), PERMUTATIONS)
    sim = base[:, None] + dz @ (model.interaction @ noise)
    placebo = ((y - base) ** 2).mean() - ((y[:, None] - sim) ** 2).mean(axis=0)
    actual = ((y - base) ** 2 - (y - full) ** 2).mean()
    controls = [
        dict(
            edition=edition,
            control="shuffled training residual",
            lines=len(index),
            replicas=PERMUTATIONS,
            real_improvement_px2=fmt(actual),
            placebo_mean_px2=fmt(placebo.mean()),
            placebo_p025=fmt(np.percentile(placebo, 2.5)),
            placebo_p975=fmt(np.percentile(placebo, 97.5)),
            upper_tail_plus_one=fmt((1 + (placebo >= actual - 1e-9).sum()) / (1 + len(placebo))),
        )
    ]
    train_noise = shuffled(residual, tslices, np.random.default_rng(SEED + 3), 1)[:, 0]
    test_noise = shuffled(
        centered(yh - h @ alpha, hslices), hslices, np.random.default_rng(SEED + 4), 1
    )[:, 0]
    for add_effect in [False, True]:
        ys = a @ alpha + train_noise
        yh_synth = h @ alpha + test_noise
        if add_effect:
            ys += centered(planted(train, schema.known), tslices)
            yh_synth += planted(test, schema.known)
        al = model.linear @ ys
        be = model.interaction @ (ys - a @ al)
        pred = dh @ al
        name = "synthetic 3 px interaction" if add_effect else "synthetic additive only"
        summary += score_rows(
            edition, "all", name, all_sites, quire, delta(yh_synth, index), pred, pred + dz @ be
        )

    loci = []
    for k, (i, j) in enumerate(index):
        a0, b0 = test[i], test[j]
        row = dict(
            edition=edition,
            locus=a0.locus,
            quire=a0.quire,
            shared_edge="ending" if same_end[k] else "opening",
            shared_unit=a0.point.end if same_end[k] else a0.point.start,
        )
        for label, site in [("A", a0), ("B", b0)]:
            pt = site.point
            row.update(
                {
                    label + "_right_index": pt.index,
                    label + "_left_word": pt.left,
                    label + "_right_word": pt.right,
                    label + "_end": pt.end,
                    label + "_start": pt.start,
                    label + "_width_px": pt.width,
                }
            )
        row.update(
            observed_B_minus_A_px=fmt(y[k]),
            additive_B_minus_A_px=fmt(base[k]),
            pair_B_minus_A_px=fmt(full[k]),
            improvement_squared_error_px2=fmt((y[k] - base[k]) ** 2 - (y[k] - full[k]) ** 2),
        )
        loci.append(row)
    support = dict(
        edition=edition,
        even_lines=len(trainlines),
        even_junctions=len(train),
        even_quires=len(set(s.quire for s in train)),
        even_pair_types=len(schema.known),
        retained_interaction_types=len(schema.pairs),
        odd_lines_with_two_sites=len(testlines),
        odd_junctions_on_these_lines=len(test),
        odd_selected_lines=len(index),
        odd_selected_quires=len(set(quire)),
        selected_matching_end=int(same_end.sum()),
        selected_matching_start=int((~same_end).sum()),
        selected_equal_width=int((y == 0).sum()),
        selected_junctions_with_trained_pair=sum(
            test[k].edge in schema.pairs for ij in index for k in ij
        ),
    )
    return {"support": [support], "effects": summary, "placebo": controls, "loci": loci}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--inputs", type=Path, default=ivtff.DEFAULT_INPUTS)
    cli.add_argument("--output", type=Path, default=HERE)
    args = cli.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    all_tables = defaultdict(list)
    for edition in ["IT", "ZL"]:
        for name, rows in analyze(edition, args.inputs).items():
            all_tables[name] += rows
    for name, rows in all_tables.items():
        common.write_csv(args.output / ("shape-" + name + ".csv"), rows)


if __name__ == "__main__":
    main()
