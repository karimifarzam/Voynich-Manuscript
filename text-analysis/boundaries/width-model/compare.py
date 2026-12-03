"""Evaluate free-running models on paired ink and editorial width measurements.

From the repository root: python text-analysis/boundaries/width-model/compare.py --output build/width-model
For the rectangle-only diagnosis, add --editorial-only (no direct data are then used).
"""

import argparse
import csv
import importlib
import math
import random
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
from types import SimpleNamespace

import numpy as np

BOUNDARY = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BOUNDARY))
import common
import distance
import generator as gen
import ivtff
import registers

SEED = 202612017
DIRECT = ("<=0.25 line heights", ">0.25 to 0.50 line heights", ">0.50 line heights")
WEIGHTS = np.arange(21) / 20
REPS = gen.REPLICAS


def read_csv(path):
    with open(path, newline="", encoding="utf8") as stream:
        return list(csv.DictReader(stream))


def split(pages, even):
    return [p for p in pages if ((ord(p.quire) - 64) % 2 == 0) == even]


def catalog(pages):
    """Same clean-slot order as the frozen generator; retain addresses only for scoring."""
    lookup, words, page_ids = {}, [], []
    for p in pages:
        for loc in p.loci:
            if loc.kind not in common.PARAGRAPH and loc.kind not in registers.LABELS:
                continue
            for j, t in enumerate(loc.tokens):
                if t.clean:
                    lookup[p.name, loc.number, j] = len(words)
                    words.append(t.text)
                    page_ids.append(p.name)
    return lookup, words, page_ids


class WidthFit(gen.Model):
    def __init__(self, layout, words):
        super().__init__(layout, words)
        for slot, word in zip(layout.slots, words):
            if slot.band and slot.previous >= 0:
                self.units[slot.role, slot.band, "independent"].append(gen.first(word))
        self.counts = {k: Counter(v) for k, v in self.units.items()}

    def probabilities(self, slot, end, unit):
        role, reg, band = slot.role, slot.register, slot.band

        def backoff(p, k):
            c = self.counts.get(k)
            if not c:
                return p
            return (c[unit] + gen.PRIOR * p) / (len(self.units[k]) + gen.PRIOR)

        base = self.counts[reg,][unit] / len(self.units[reg,])
        by_role = backoff(base, (reg, role))
        by_end = backoff(by_role, (role, end, "end"))
        edge = backoff(by_end, (role, end, band))
        independent = backoff(by_role, (role, band, "independent"))
        return edge, independent

    def generate_mixed(self, layout, weights, seed):
        out = []
        rng = random.Random(seed)
        for s in layout.slots:
            keys = []
            if s.previous >= 0:
                end = gen.last(out[s.previous])
                keep_edge = (
                    not s.band
                    or weights[s.band] == 1
                    or (weights[s.band] > 0 and rng.random() < weights[s.band])
                )
                if keep_edge:
                    if s.band:
                        keys.append((s.role, end, s.band))
                    keys.append((s.role, end, "end"))
                else:
                    keys.append((s.role, s.band, "independent"))
            if s.above >= 0:
                keys.append((s.role, gen.line_opening(out[s.above]), "above"))
            keys.extend([(s.register, s.role), (s.register,)])
            unit = self.sample(self.units, keys, rng)
            out.append(
                self.sample(
                    self.words, [(s.register, unit, s.right), (s.register, unit), (unit,)], rng
                )
            )
        return out


def calibrate(edition, train, rectangles):
    scores = {b: np.zeros(len(WEIGHTS)) for b in gen.WIDTHS}
    n = Counter()
    qs = defaultdict(set)
    cross_width_backoff = Counter()
    for q in sorted({p.quire for p in train}):
        fitpages = [p for p in train if p.quire != q]
        held = [p for p in train if p.quire == q]
        layout, truth = gen.layout_and_words(fitpages, rectangles)
        fit = WidthFit(layout, truth)
        validation, words = gen.layout_and_words(held, rectangles)
        for i, s in enumerate(validation.slots):
            if not s.band or s.previous < 0:
                continue
            end = gen.last(words[s.previous])
            cell_size = len(fit.units.get((s.role, end, s.band), ()))
            cross_width_backoff[s.band] += gen.PRIOR / (cell_size + gen.PRIOR)
            edge, ind = fit.probabilities(s, end, gen.first(words[i]))
            p = (1 - 1e-7) * (WEIGHTS * edge + (1 - WEIGHTS) * ind) + 1e-7 / 32
            scores[s.band] -= np.log2(p)
            n[s.band] += 1
            qs[s.band].add(q)
    result = []
    chosen = {}
    for b in gen.WIDTHS:
        best = int(np.argmin(scores[b]))
        chosen[b] = WEIGHTS[best]
        for i, w in enumerate(WEIGHTS):
            result.append(
                {
                    "edition": edition,
                    "editorial_band": b,
                    "weight_on_original_edge": common.fmt(w, 2),
                    "even_validation_pairs": n[b],
                    "even_validation_quires": len(qs[b]),
                    "validation_bits_per_opening": common.fmt(scores[b][i] / n[b], 7),
                    "selected": int(i == best),
                }
            )
    return chosen, result, {b: cross_width_backoff[b] / n[b] for b in gen.WIDTHS}


def placebo(layout, words, pages, seed):
    """Break only within-page wide-gap pairings; keep the empirical lexical sampler."""
    fit = gen.Model(layout, words)
    rng = random.Random(seed)
    cells = defaultdict(list)
    altered = {}
    for i, s in enumerate(layout.slots):
        if s.previous >= 0 and s.band == gen.WIDTHS[-1]:
            cells[pages[i], s.role].append(i)
    for locs in cells.values():
        starts = [gen.first(words[i]) for i in locs]
        rng.shuffle(starts)
        altered.update(zip(locs, starts))
    # Both the across-width prior and the width-specific step must see the
    # shuffled pairings. Leave all position marginals and complete words intact.
    for k in list(fit.units):
        if len(k) == 3 and k[-1] in ("end", *gen.WIDTHS):
            del fit.units[k]
    for i, s in enumerate(layout.slots):
        if s.previous < 0:
            continue
        end = gen.last(words[s.previous])
        start = altered.get(i, gen.first(words[i]))
        fit.units[s.role, end, "end"].append(start)
        if s.band:
            fit.units[s.role, end, s.band].append(start)
    return fit


def training_table_controls(cells):
    """Separate mixing of face margins from estimating a table on finite slots."""
    expected = Counter()
    ends, starts, strata = [], [], []
    for (page, role), pairs in cells.items():
        lc = Counter(l for l, r in pairs)
        rc = Counter(r for l, r in pairs)
        for l, nl in lc.items():
            for r, nr in rc.items():
                expected[l, r] += nl * nr / len(pairs)
        ends.extend(l for l, r in pairs)
        starts.extend(r for l, r in pairs)
        strata.extend([page + "." + role] * len(pairs))
    measured = common.coupling(ends, starts, strata, reps=199, seed=SEED)
    lc, rc = Counter(ends), Counter(starts)
    total = len(ends)
    expected_table_mi = sum(
        (v / total) * math.log2(v * total / (lc[l] * rc[r]))
        for (l, r), v in expected.items()
        if v > 0
    )
    return {
        "raw_training_pair_table_MI": num(measured["observed"]),
        "mean_MI_of_finite_shuffled_tables": num(measured["shuffled"]),
        "MI_of_exact_expected_shuffled_table": num(expected_table_mi),
    }


def mi(words, pairs):
    return common.coupling(
        [gen.last(words[i]) for i, j, page in pairs],
        [gen.first(words[j]) for i, j, page in pairs],
        [p for i, j, p in pairs],
        reps=gen.SHUFFLES,
        seed=gen.SEED,
    )["excess"]


def mi_interval(words, pairs):
    return common.excess_interval(
        [gen.last(words[i]) for i, j, page in pairs],
        [gen.first(words[j]) for i, j, page in pairs],
        [p for i, j, p in pairs],
        draws=199,
        inner=4,
        seed=SEED,
    )


def pct(vals):
    return [float(np.mean(vals)), *map(float, np.percentile(vals, [2.5, 97.5]))]


def num(x):
    return "" if x is None else common.fmt(x, 6)


def bin_direct(gap):
    return DIRECT[0] if gap <= 0.25 else DIRECT[1] if gap <= 0.50 else DIRECT[2]


def pair_key(row):
    loc = row["locus"].rsplit(".", 1)[-1]
    return row["folio"], int(loc), int(row["right_index"])


def get_groups(layout, lookup, truth, roster, widths, outputs):
    measurements = {pair_key(r): r for r in widths}
    keys = [pair_key(r) for r in roster]
    assert len(set(keys)) == len(roster) and set(keys) == set(measurements)
    groups = defaultdict(list)
    audit = []
    coverage = []
    phases = sorted({r["phase"] for r in roster})
    for phase in ["all", *phases]:
        for b in ("all accepted", *DIRECT):
            groups["ink", phase, b]
        for b in (*gen.WIDTHS, "no editorial band"):
            groups["registered editorial", phase, b]
    for row in roster:
        pg, l, j = key = pair_key(row)
        direct = measurements[key]
        eligible = row["it_eligible"] == "1"
        accepted = direct["accepted"] == "1"
        a = lookup.get((pg, l, j - 1))
        b = lookup.get(key)
        if accepted and (
            not eligible
            or a is None
            or b is None
            or layout.slots[b].previous != a
            or layout.slots[b].role != "clear"
        ):
            raise ValueError(
                f"Accepted position does not address a clean IT ordinary-space pair: {key}"
            )
        band = (
            layout.slots[b].band
            if b is not None and a is not None and layout.slots[b].previous == a
            else ""
        )
        gap = float(direct["gap_line_heights"]) if accepted else None
        if accepted and (not math.isfinite(gap) or gap < 0):
            raise ValueError(f"Invalid accepted width at {key}: {gap}")
        if accepted:
            pair = (a, b, pg)
            for phase in ["all", row["phase"]]:
                groups["ink", phase, "all accepted"].append(pair)
                groups["ink", phase, bin_direct(gap)].append(pair)
                groups["registered editorial", phase, band or "no editorial band"].append(pair)
        entry = {
            "folio": pg,
            "locus": l,
            "right_index": j,
            "phase": row["phase"],
            "it_eligible": int(eligible),
            "accepted": int(accepted),
            "direct_gap_line_heights": "" if gap is None else direct["gap_line_heights"],
            "direct_band": "" if gap is None else bin_direct(gap),
            "editorial_band": band,
            "left_IT": truth[a] if eligible and a is not None else "",
            "right_IT": truth[b] if eligible and b is not None else "",
        }
        for name in ["layout only", "edge and width", "training-calibrated independence"]:
            entry["replica1_" + name + "_pair"] = (
                "" if not accepted else outputs[name][0][a] + " " + outputs[name][0][b]
            )
            entry["yq_replicas_of_32_" + name] = (
                sum(gen.last(rep[a]) == "y" and gen.first(rep[b]) == "q" for rep in outputs[name])
                if accepted
                else ""
            )
        audit.append(entry)
    for phase in ["all", *phases]:
        for page in [
            "all",
            *sorted({r["folio"] for r in roster if phase == "all" or r["phase"] == phase}),
        ]:
            rows = [
                r
                for r in audit
                if (phase == "all" or phase == r["phase"]) and (page == "all" or page == r["folio"])
            ]
            accepted = [r for r in rows if r["accepted"]]
            coverage.append(
                {
                    "phase": phase,
                    "folio": page,
                    "roster_slots": len(rows),
                    "IT_eligible": sum(r["it_eligible"] for r in rows),
                    "accepted_direct": len(accepted),
                    "accepted_with_editorial_band": sum(
                        bool(r["editorial_band"]) for r in accepted
                    ),
                }
            )
    return groups, audit, coverage


def event_matrix(words, pairs):
    return np.array(
        [(gen.last(words[i]) == "y", gen.first(words[j]) == "q") for i, j, p in pairs], dtype=bool
    ).reshape(-1, 2)


def conditional_joint_null(pairs, events):
    if not pairs:
        return None, None, None
    by_page = defaultdict(list)
    for k, (_, _, page) in enumerate(pairs):
        by_page[page].append(k)
    mass = np.array([1.0])
    for ix in by_page.values():
        n = len(ix)
        ny, nq = map(int, events[ix].sum(0))
        local = np.zeros(min(ny, nq) + 1)
        for h in range(max(0, ny + nq - n), len(local)):
            local[h] = math.comb(ny, h) * math.comb(n - ny, nq - h) / math.comb(n, nq)
        mass = np.convolve(mass, local)
    assert np.isclose(mass.sum(), 1.0)
    mean = np.dot(np.arange(len(mass)), mass)
    lo, hi = np.searchsorted(mass.cumsum(), [0.025, 0.975])
    return mean, int(lo), int(hi)


def pair_ci(pairs, observed, sim):
    groups = defaultdict(list)
    for k, r in enumerate(pairs):
        groups[r[2]].append(k)
    totals = np.array([(len(ix), sum(observed[ix]) - sum(sim[ix])) for ix in groups.values()])
    rng = np.random.default_rng(SEED)
    sample = totals[rng.integers(0, len(totals), (999, len(totals)))].sum(1)
    return tuple(np.percentile(sample[:, 1] / sample[:, 0], [2.5, 97.5]))


def compare(edition, group, pairs, truth, outputs, placebo_here=False):
    source, phase, band = group
    n = len(pairs)
    pg = len({p for i, j, p in pairs})
    eligible_mi = n >= 100 and pg >= 5
    enough_ci = n >= 25 and pg >= 5
    events = event_matrix(truth, pairs)
    real = events.all(1).astype(int)
    null_mean, null_lo, null_hi = (
        conditional_joint_null(pairs, events)
        if source in ("ink", "registered editorial")
        else (None, None, None)
    )
    observed_mi = mi(truth, pairs) if eligible_mi else None
    milo, mihi = mi_interval(truth, pairs) if eligible_mi else (None, None)
    rows = []
    for name, replicas in outputs.items():
        if name == "wide-pair permutation" and not placebo_here:
            continue
        stats = np.stack([event_matrix(r, pairs) for r in replicas])
        sim = stats.all(2)
        rjoint = real.mean() if n else None
        mean, lo, hi = pct(sim.mean(1)) if n else (None,) * 3
        pclo, pchi = pair_ci(pairs, real, sim.mean(0)) if enough_ci else (None, None)
        gm, glo, ghi = pct([mi(r, pairs) for r in replicas]) if eligible_mi else (None,) * 3
        rows.append(
            {
                "edition": edition,
                "width_source_and_set": source,
                "phase": phase,
                "band": band,
                "model": name,
                "slots": n,
                "panels": pg,
                "real_end_y": int(events[:, 0].sum()),
                "real_start_q": int(events[:, 1].sum()),
                "real_yq": int(real.sum()),
                "fixed_margin_null_mean_yq": num(null_mean),
                "fixed_margin_null_yq_p025": "" if null_lo is None else null_lo,
                "fixed_margin_null_yq_p975": "" if null_hi is None else null_hi,
                "generated_mean_end_y": num(stats[:, :, 0].sum(1).mean()),
                "generated_mean_start_q": num(stats[:, :, 1].sum(1).mean()),
                "generated_mean_yq": num(sim.sum(1).mean()),
                "real_joint_rate": num(rjoint),
                "generated_joint_rate": num(mean),
                "generated_joint_p025": num(lo),
                "generated_joint_p975": num(hi),
                "paired_real_minus_mean_rate": num(None if n == 0 else rjoint - mean),
                "paired_page_boot_p025": num(pclo),
                "paired_page_boot_p975": num(pchi),
                "real_excess_bits": num(observed_mi),
                "real_page_boot_bits_p025": num(milo),
                "real_page_boot_bits_p975": num(mihi),
                "generated_mean_bits": num(gm),
                "generated_bits_p025": num(glo),
                "generated_bits_p975": num(ghi),
                "replicas": len(replicas),
            }
        )
    return rows


def ink_trend(train, boxes, rectangles, lookup, truth, replicas, audit):
    """Evaluate the frozen, width-blind line-width study score within ink-measured lines."""
    metric = importlib.import_module("line-width.compare")
    cells = Counter()
    for page in train:
        if page.name not in boxes:
            continue
        order = {id(box): i for i, box in enumerate(boxes[page.name])}
        for line in page.loci:
            if line.kind in common.PARAGRAPH:
                cells.update((j.end, j.start) for j in metric.junctions(line, rectangles, order))
    score = metric.learn(cells)

    @lru_cache(maxsize=None)
    def edge_score(ending, opening):
        return score(SimpleNamespace(end=ending, start=opening))

    lines = defaultdict(list)
    for row in audit:
        if not row["accepted"]:
            continue
        pg, loc, j = row["folio"], row["locus"], row["right_index"]
        a, b = lookup[pg, loc, j - 1], lookup[pg, loc, j]
        pair_scores = [
            edge_score(gen.last(text[a]), gen.first(text[b])) for text in [truth, *replicas]
        ]
        lines[row["phase"], pg, loc].append((float(row["direct_gap_line_heights"]), pair_scores))
        row["observed_training_enrichment_bits"] = num(pair_scores[0])
        row["edge_and_width_mean_training_enrichment_bits"] = num(np.mean(pair_scores[1:]))
    for row in audit:
        row.setdefault("observed_training_enrichment_bits", "")
        row.setdefault("edge_and_width_mean_training_enrichment_bits", "")

    # Each summary carries an additive numerator for the real score and all
    # 32 simulated scores. Intercepts specific to a line drop out.
    weighted_lines = {}
    for key, observations in lines.items():
        gaps = np.array([g for g, pair_scores in observations])
        scores = np.array([pair_scores for g, pair_scores in observations])
        x = gaps - gaps.mean()
        weighted_lines[key] = (len(gaps), x @ x, x @ (scores - scores.mean(axis=0)))

    def result(scope, phase, locus, keys):
        by_face = defaultdict(list)
        for key in keys:
            by_face[key[1]].append(weighted_lines[key])
        counts = sum(weighted_lines[k][0] for k in keys)
        informative = sum(weighted_lines[k][1] > 0 for k in keys)
        denominators = np.array([sum(den for _, den, _ in group) for group in by_face.values()])
        numerators = np.array([sum(ns for _, _, ns in group) for group in by_face.values()])
        denominator = denominators.sum()
        slopes = numerators.sum(axis=0) / denominator if denominator else None
        real, sim, low, high, difference = (None,) * 5
        limits = (None,) * 4
        if slopes is not None:
            real = slopes[0]
            sim, low, high = pct(slopes[1:])
            difference = real - sim
            if scope == "pooled":
                rng = np.random.default_rng(SEED)
                n = len(by_face)
                draw = rng.integers(n, size=(1999, n))
                valid = denominators[draw].sum(axis=1) > 0
                bootstrap = (
                    numerators[draw[valid]].sum(axis=1)
                    / denominators[draw[valid]].sum(axis=1)[:, None]
                )
                limits = (
                    *np.percentile(bootstrap[:, 0], [2.5, 97.5]),
                    *np.percentile(bootstrap[:, 0] - bootstrap[:, 1:].mean(axis=1), [2.5, 97.5]),
                )
        return dict(
            phase=phase,
            scope=scope,
            locus=locus,
            sites=counts,
            faces=len(by_face),
            lines=len(keys),
            lines_with_width_variation=informative,
            even_training_clear_pairs=cells.total(),
            sum_squared_centered_gap=num(denominator),
            real_bits_per_pitch=num(real),
            original_generator_mean_bits_per_pitch=num(sim),
            original_generator_p025=num(low),
            original_generator_p975=num(high),
            real_minus_generator_mean=num(difference),
            real_face_boot_p025=num(limits[0]),
            real_face_boot_p975=num(limits[1]),
            difference_face_boot_p025=num(limits[2]),
            difference_face_boot_p975=num(limits[3]),
            replicas=len(replicas),
        )

    results = [
        result("pooled", phase, "", [k for k in lines if phase == "all" or k[0] == phase])
        for phase in ("all", "validation")
    ]
    for key in sorted(lines):
        phase, pg, loc = key
        results.append(result("line", phase, pg + "." + str(loc), [key]))
    return results


def edition_data(edition, args):
    pages = ivtff.load(edition, args.inputs)
    boxes = distance.load_boxes()
    rectangles, _ = distance.align(pages, boxes)
    train = split(pages, True)
    test = split(pages, False)
    weights, grid, backoff = calibrate(edition, train, rectangles)
    tl, tw = gen.layout_and_words(train, rectangles)
    hl, truth = gen.layout_and_words(test, rectangles)
    _, check, training_ids = catalog(train)
    assert tw == check
    lookup, check, _ = catalog(test)
    assert truth == check
    fit = WidthFit(tl, tw)
    outputs = {
        name: []
        for name in [
            "layout only",
            "edge and width",
            "training-calibrated independence",
            "wide-pair permutation",
        ]
    }
    for rep in range(REPS):
        for name in ("layout only", "edge and width"):
            outputs[name].append(fit.generate(hl, name, gen.SEED + rep))
        outputs["training-calibrated independence"].append(
            fit.generate_mixed(hl, weights, gen.SEED + rep)
        )
        if rep % 4 == 0:
            permuted = placebo(tl, tw, training_ids, SEED + int(rep / 4))
        outputs["wide-pair permutation"].append(
            permuted.generate(hl, "edge and width", gen.SEED + rep)
        )
    assert fit.generate(hl, "edge and width", gen.SEED) == fit.generate_mixed(
        hl, dict.fromkeys(gen.WIDTHS, 1), gen.SEED
    )
    tables = defaultdict(list)
    tables["weights"] += grid
    for b in gen.WIDTHS:
        part = tl.pairs[b]
        low, high = mi_interval(tw, part)
        cells = defaultdict(list)
        for left, right, pg in part:
            cells[pg, tl.slots[right].role].append((gen.last(tw[left]), gen.first(tw[right])))
        variable_pairs = sum(
            len(g)
            for g in cells.values()
            if len({l for l, r in g}) > 1 and len({r for l, r in g}) > 1
        )
        tables["training"].append(
            {
                "edition": edition,
                "editorial_band": b,
                "even_training_pairs": len(part),
                "even_training_panels": len({pg for a, c, pg in part}),
                "even_pairs_in_variable_margin_placebo_cells": variable_pairs,
                **training_table_controls(cells),
                "inner_even_mean_probability_of_fallback_from_width": num(backoff[b]),
                "even_real_excess_bits": num(mi(tw, part)),
                "even_page_boot_bits_p025": num(low),
                "even_page_boot_bits_p975": num(high),
            }
        )
        group = "all odd editorial", "all", b
        tables["editorial"] += compare(
            edition, group, hl.pairs[b], truth, outputs, placebo_here=b == gen.WIDTHS[-1]
        )
    if edition == "IT":
        slots = read_csv(args.roster)
        six = {r["folio"] for r in slots}
        assert six <= {p.name for p in test}
        for b in gen.WIDTHS:
            part = [r for r in hl.pairs[b] if r[2] in six]
            tables["editorial"] += compare(
                edition, ("registered faces all lines editorial", "all", b), part, truth, outputs
            )
        if not args.editorial_only:
            groups, audit, cov = get_groups(
                hl, lookup, truth, slots, read_csv(args.direct), outputs
            )
            tables["trend"] += ink_trend(
                train, boxes, rectangles, lookup, truth, outputs["edge and width"], audit
            )
            tables["slots"] += audit
            tables["coverage"] += cov
            for group, part in groups.items():
                tables["direct"] += compare(edition, group, part, truth, outputs)
    return tables


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--inputs", type=Path)
    parser.add_argument("--output", type=Path, default=Path(__file__).parent)
    parser.add_argument("--roster", type=Path, default=BOUNDARY / "ink-width/slots.csv")
    parser.add_argument("--direct", type=Path, default=BOUNDARY / "ink-width/widths.csv")
    parser.add_argument("--editorial-only", action="store_true")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    all_tables = defaultdict(list)
    for edition in ivtff.EDITIONS:
        for name, rows in edition_data(edition, args).items():
            all_tables[name] += rows
        print("Completed " + edition, flush=True)
    for name, rows in all_tables.items():
        common.write_csv(args.output / ("width-model-" + name + ".csv"), rows)


if __name__ == "__main__":
    main()
