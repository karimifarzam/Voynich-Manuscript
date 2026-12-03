"""Are disputed spaces narrower than agreed spaces between the same two glyphs?

Second stage of research/protocols/matched-pairs.md, run after census.py froze the
inventory. Rectangle gaps come from the voynichese.com word boxes, which follow an
IT-based reading, so only disputes that IT writes as a space can be measured here.
A separate check uses the ink gaps that Koen Gheuens measured on one fixed pair, r–a.

Run from the repository root:
    python text-analysis/boundaries/matched-pairs/widths.py --output build/matched-pairs
"""
import argparse
import csv
import random
import statistics
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import census  # noqa: E402
from distance import align, load_boxes  # noqa: E402

SEED, DRAWS = 20261201, 4000
MEASURABLE = ("IT space, ZL doubtful", "IT space, ZL joined")


def gap(cut, located):
    a, b = located.get(id(cut["it_left"])), located.get(id(cut["it_right"]))
    if a is None or b is None or cut["it_left"] is cut["it_right"]:
        return None
    return b[1] - (a[1] + a[3])


def matched_sets(inputs=None):
    editions = census.load(inputs)
    cuts, _ = census.inventory(editions=editions)
    located, _ = align(list(editions["IT"].values()), load_boxes())
    for c in cuts:
        c["gap"] = gap(c, located)
    agreed = defaultdict(list)
    for c in cuts:
        if c["kind"] == "agreed space" and c["gap"] is not None:
            agreed[c["page"]].append(c)
    sets = []
    for d in cuts:
        if d["kind"] not in MEASURABLE or d["gap"] is None:
            continue
        page = agreed[d["page"]]
        exact = [c["gap"] for c in page if (c["left_unit"], c["right_unit"]) == (d["left_unit"], d["right_unit"])]
        sets.append(dict(id=d["id"], page=d["page"], leaf=d["leaf"], hand=d["hand"], section=d["section"],
                         kind=d["kind"], half=d["half"], pair=f"{d['left_unit']}|{d['right_unit']}",
                         gap=d["gap"], exact_controls=len(exact),
                         exact_mean=round(statistics.mean(exact), 3) if exact else "",
                         page_controls=len(page),
                         page_mean=round(statistics.mean(c["gap"] for c in page), 3) if page else ""))
    return sets, cuts


def interval(values, stat, rng):
    """Page-bootstrap 95% interval for stat over a list of (page, value) records."""
    pages = defaultdict(list)
    for page, value in values:
        pages[page].append(value)
    keys = sorted(pages)
    draws = []
    for _ in range(DRAWS):
        sample = [v for k in rng.choices(keys, k=len(keys)) for v in pages[k]]
        draws.append(stat(sample))
    draws.sort()
    return round(draws[int(.025 * DRAWS)], 3), round(draws[int(.975 * DRAWS) - 1], 3)


def summarize(scope, part, rng):
    both = [s for s in part if s["exact_controls"] and s["page_controls"]]
    if not both:
        return None
    exact = [(s["page"], s["gap"] - s["exact_mean"]) for s in both]
    blind = [(s["page"], s["gap"] - s["page_mean"]) for s in both]
    pairs = [(s["page"], (s["gap"] - s["exact_mean"], s["gap"] - s["page_mean"])) for s in both]

    def ratio(values):
        b = statistics.mean(v[1] for v in values)
        return statistics.mean(v[0] for v in values) / b if b else float("nan")

    lo, hi = interval(exact, statistics.mean, rng)
    blo, bhi = interval(blind, statistics.mean, rng)
    rlo, rhi = interval(pairs, ratio, rng)
    return dict(scope=scope, disputes=len(both), pages=len({s["page"] for s in both}),
                median_dispute_gap=statistics.median(s["gap"] for s in both),
                median_exact_control_gap=round(statistics.median(s["exact_mean"] for s in both), 2),
                mean_exact_difference=round(statistics.mean(v for _, v in exact), 3),
                exact_low=lo, exact_high=hi,
                median_exact_difference=round(statistics.median(v for _, v in exact), 3),
                share_narrower_than_exact=round(sum(v < 0 for _, v in exact) / len(exact), 3),
                mean_shape_blind_difference=round(statistics.mean(v for _, v in blind), 3),
                blind_low=blo, blind_high=bhi,
                share_surviving_exact_match=round(ratio([v for _, v in pairs]), 3),
                surviving_low=rlo, surviving_high=rhi)


def ink_check():
    rows = list(csv.DictReader((HERE.parent / "reader-spaces" / "crosswalk.csv").open(encoding="utf-8")))
    label = {("space", "space"): "agreed space", ("joined", "joined"): "agreed join"}
    groups = defaultdict(list)
    for r in rows:
        groups[label.get((r["zl_class"], r["it_reading"]), "disputed")].append(r)
    out = []
    for name in ("agreed space", "disputed", "agreed join"):
        part = groups[name]
        ink = sorted(float(r["ink_px"]) for r in part)
        out.append(dict(pair="r|a", group=name, clips=len(part), leaves=len({r["leaf"] for r in part}),
                        median_ink_px=round(statistics.median(ink), 2), min_ink_px=ink[0], max_ink_px=ink[-1],
                        median_share_choosing_two=round(statistics.median(float(r["reader_two_share"]) for r in part), 3)))
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--inputs", type=Path)
    parser.add_argument("--output", type=Path, default=HERE)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    sets, cuts = matched_sets(args.inputs)
    rng = random.Random(SEED)
    scopes = [("all measurable", sets)]
    scopes += [(k, [s for s in sets if s["kind"] == k]) for k in MEASURABLE]
    scopes += [(h, [s for s in sets if s["half"] == h]) for h in ("pilot", "validation")]
    scopes += [(f"hand {h}", [s for s in sets if s["hand"] == h]) for h in ("1", "2", "3")]
    summary = [row for scope, part in scopes if (row := summarize(scope, part, rng))]
    census.write(args.output / "rectangle-sets.csv", sets)
    census.write(args.output / "rectangle-test.csv", summary)
    census.write(args.output / "ink-check.csv", ink_check())
    agreed = [c["gap"] for c in cuts if c["kind"] == "agreed space" and c["gap"] is not None]
    print(f"agreed spaces with a rectangle gap: {len(agreed)}, median {statistics.median(agreed)}")
    print(f"measurable disputes: {len(sets)}")
    for row in summary:
        print(row)
    for row in ink_check():
        print(row)


if __name__ == "__main__":
    main()
