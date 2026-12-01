"""Sensitivity to crossing the editorial seams of real zodiac figure circles."""

import argparse
import csv
import random
import statistics
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import scan


MODELS = ("no seams", "figure seam allowed", "both seams allowed")
GAPS = ("strict", "up to one gap")


def retain(s):
    if s.domain != "zodiac figures":
        return False
    face, band = s.group.split()
    return band in ("outer", "inner") or (face, band) == ("f72r2", "middle")


@dataclass(frozen=True)
class Address:
    series: int
    sites: tuple
    reverse_sites: bool
    reverse_signs: bool
    figure_wrap: bool


class Index:
    def __init__(self, series):
        self.series = series
        self.cached = {}

    def lookup(self, n):
        if n in self.cached:
            return self.cached[n]
        masks = defaultdict(dict)
        details = defaultdict(lambda: defaultdict(list))
        for si, s in enumerate(self.series):
            size = len(s.loci)
            for width in (n, n + 1):
                if width > size:
                    continue
                for start in range(size):
                    for step in (1, -1):
                        sites = tuple((start + step * i) % size for i in range(width))
                        crosses = not 0 <= start + step * (width - 1) < size
                        block = [s.triples[i] for i in sites]
                        if (
                            scan.BLOCK in block
                            or not block[0]
                            or not block[-1]
                            or block.count(None) != width - n
                        ):
                            continue
                        hole = block.index(None) if None in block else -1
                        clean = [g for g in block if g is not None]
                        bit = 1 << (2 * s.view + int(crosses))
                        for flip in (False, True):
                            sig = scan.signature(g[::-1] if flip else g for g in clean)
                            masks[hole][sig] = masks[hole].get(sig, 0) | bit
                            details[hole][sig].append(
                                Address(si, sites, step < 0, flip, crosses)
                            )
        self.cached[n] = (masks, details)
        return self.cached[n]


def historical(names, n, hole):
    width = n + int(hole >= 0)
    if width > len(names):
        return
    for start in range(len(names)):
        crosses = start + width > len(names)
        if crosses:
            window = names[start:] + names[: start + width - len(names)]
        else:
            window = names[start : start + width]
        if hole >= 0:
            window = window[:hole] + window[hole + 1 :]
        yield start, crosses, scan.signature(window)


def models(figure_seam, name_seam):
    if name_seam:
        return (MODELS[2],)
    if figure_seam:
        return MODELS[1:]
    return MODELS


def evaluate(names, index, details=False):
    best = Counter()
    witnesses = defaultdict(list)
    n = 1
    while True:
        matched = False
        masks, addresses = index.lookup(n)
        for hole, lookup in masks.items():
            allowed_gaps = GAPS if hole == -1 else GAPS[1:]
            for start, name_seam, sig in historical(names, n, hole):
                bits = lookup.get(sig, 0)
                if not bits:
                    continue
                matched = True
                for vi in range(2):
                    for figure_seam in (False, True):
                        if not (bits & (1 << (2 * vi + int(figure_seam)))):
                            continue
                        for model in models(figure_seam, name_seam):
                            for gap in allowed_gaps:
                                best[vi, model, gap] = n
                if details:
                    for hit in addresses[hole][sig]:
                        vi = index.series[hit.series].view
                        for model in models(hit.figure_wrap, name_seam):
                            for gap in allowed_gaps:
                                key = vi, model, gap
                                if witnesses[key] and witnesses[key][0][0] < n:
                                    witnesses[key].clear()
                                witnesses[key].append((n, start, name_seam, hole, hit))
        if not matched:
            return best, witnesses
        n += 1


def fixtures(names):
    rows = []

    def trial(label, source, trips, expected):
        words = tuple(tuple(g) for g in trips)
        s = scan.Series(
            0, "fixture", label, "whole", tuple(map(str, range(len(words)))), words
        )
        b, _ = evaluate(source, Index([s]))
        values = tuple(b[0, model, "strict"] for model in MODELS)
        assert all(
            (v == test if test >= 0 else v < -test) for v, test in zip(values, expected)
        )
        rows.append(
            dict(
                fixture=label,
                no_seams=values[0],
                figure_seam=values[1],
                both_seams=values[2],
            )
        )

    enc = lambda source: [tuple(str(ord(c)) for c in word) for word in source]
    part = enc(names[9:16])
    trial(
        "seven names split at arbitrary figure seam",
        names,
        part[3:] + part[:3],
        (-7, 7, 7),
    )
    part = enc(names[-3:] + names[:4])
    trial("names 70 through 4 across historical seam", names, part, (-7, -7, 7))
    trial("three sites cannot be reused", ["אבא"] * 72, enc(["אבא"] * 3), (3, 3, 3))
    return rows


def run(out, draws):
    names = scan.derive()
    series = [s for i in (0, 1) for s in scan.series_for_view(i) if retain(s)]
    register = []
    for s in series:
        if s.view == 0 and s.placement == "whole":
            register.append(
                dict(
                    register=s.group,
                    positions=len(s.loci),
                    first_locus=s.loci[0],
                    last_locus=s.loci[-1],
                )
            )
    assert len(register) == 24 and sum(r["positions"] for r in register) == 275
    scan.write(out, "rings.csv", register)
    scan.write(out, "fixtures.csv", fixtures(names))
    ix = Index(series)
    actual, witness = evaluate(names, ix, details=True)
    examples = []
    for (vi, model, gap), hits in witness.items():
        for n, start, name_seam, hole, h in hits:
            s = series[h.series]
            hnames = [names[(start + i) % len(names)] for i in range(len(h.sites))]
            oriented = []
            for i in h.sites:
                g = s.triples[i]
                oriented.append(
                    "-" if g is None else ".".join(g[::-1] if h.reverse_signs else g)
                )
            examples.append(
                dict(
                    view=scan.view_name(scan.VIEWS[vi]),
                    model=model,
                    missing_mode=gap,
                    maximum=n,
                    register=s.group,
                    placement=s.placement,
                    hebrew_start=start + 1,
                    hebrew_end=(start + len(h.sites) - 1) % len(names) + 1,
                    hebrew=" ".join(hnames),
                    loci=" | ".join(s.loci[i] for i in h.sites),
                    oriented_eva=" / ".join(oriented),
                    figure_seam=int(h.figure_wrap),
                    hebrew_seam=int(name_seam),
                    reverse_register=int(h.reverse_sites),
                    reverse_internal=int(h.reverse_signs),
                    missing_name=(start + hole) % len(names) + 1 if hole >= 0 else "",
                )
            )
    scan.write(out, "maxima.csv", examples)
    null = defaultdict(list)
    rng = random.Random(scan.SEED)
    for _ in range(draws):
        perm = names[:]
        rng.shuffle(perm)
        b, _ = evaluate(perm, ix)
        for key in actual:
            null[key].append(b[key])
    rows = []
    for vi in (0, 1):
        for model in MODELS:
            for gap in GAPS:
                key = vi, model, gap
                obs = actual[key]
                hits = witness[key]
                scores = sorted(null[key])
                ge = sum(x >= obs for x in scores)
                rows.append(
                    dict(
                        view=scan.view_name(scan.VIEWS[vi]),
                        model=model,
                        missing_mode=gap,
                        maximum=obs,
                        alignments_at_max=len(hits),
                        at_max_cross_figure_seam=sum(
                            h.figure_wrap for _, _, _, _, h in hits
                        ),
                        at_max_cross_hebrew_seam=sum(sm for _, _, sm, _, _ in hits),
                        shuffles=draws,
                        shuffles_at_least_observed=ge,
                        p_upper=round((1 + ge) / (1 + draws), 4),
                        null_median=statistics.median(scores),
                        null_95_low=scores[int(0.025 * draws)],
                        null_95_high=scores[int(0.975 * draws)],
                        histogram=" ".join(
                            f"{k}:{v}" for k, v in sorted(Counter(scores).items())
                        ),
                    )
                )
    scan.write(out, "summary.csv", rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE)
    parser.add_argument("--draws", type=int, default=999)
    args = parser.parse_args()
    if args.draws < 1:
        parser.error("draws must be positive")
    args.output.mkdir(parents=True, exist_ok=True)
    run(args.output, args.draws)
