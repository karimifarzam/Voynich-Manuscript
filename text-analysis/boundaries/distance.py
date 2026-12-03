"""How does the link between neighbouring tokens change with the distance between them on the page?

The transliterations say whether two tokens are separated by a space or by a drawing.
They do not say how wide the space is. The voynichese.com project bound every
transcribed word to a rectangle on the page image (inputs/geometry/word-boxes.csv).
This program aligns those rectangles with the transliterations and measures

  1. the dependence between a token's last unit and the next token's first unit, for
     each measured gap width;
  2. whether pairs of edge units that occur together more often than chance are also
     written closer together than the shapes of the two units would predict.

Run from the repository root:
    python text-analysis/boundaries/distance.py --output build/distance
"""
import argparse
import csv
import difflib
import hashlib
import math
from pathlib import Path

import numpy as np

import ivtff
from common import SEED, Counter, coupling, defaultdict, fmt, rate_contrast, write_csv

ROOT = Path(__file__).resolve().parents[2]
BOXES = ROOT / "inputs" / "geometry" / "word-boxes.csv"
BOXES_SHA256 = "9998da2aafefc8e4c7688bbe10bd5c30f9305b05c353954acebd28e38d00c71a"
# Coordinates sit on a 3-pixel grid in a layout about 600 pixels wide.
SPACE_BINS = (("touching or overlapping", -60, -3), ("0", 0, 0), ("3", 3, 3), ("6", 6, 6),
              ("9", 9, 9), ("12", 12, 12), ("15 to 18", 15, 18), ("21 or more", 21, 400))


def load_boxes(path=BOXES):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != BOXES_SHA256:
        raise ValueError("Checksum differs for word-boxes.csv")
    pages = defaultdict(list)
    for row in csv.DictReader(raw.decode("ascii").splitlines()):
        pages[row["page"]].append((row["word"], int(row["x"]), int(row["y"]),
                                   int(row["width"]), int(row["height"])))
    return pages


def align(pages, boxes):
    """Attach a rectangle to every token that lies in an exactly matching run of words."""
    located, coverage = {}, []
    for page in pages:
        if page.name not in boxes:
            continue
        tokens = [t for locus in page.loci for t in locus.tokens]
        words = boxes[page.name]
        matcher = difflib.SequenceMatcher(None, [w[0] for w in words], [t.text for t in tokens],
                                          autojunk=False)
        matched = 0
        for block in matcher.get_matching_blocks():
            for k in range(block.size):
                located[id(tokens[block.b + k])] = words[block.a + k]
            matched += block.size
        coverage.append((page.name, len(tokens), matched))
    return located, coverage


def measured_pairs(pages, located):
    """Successive paragraph tokens of one line that both carry a rectangle."""
    rows = []
    for page in pages:
        for locus in page.loci:
            if locus.kind not in ("P0", "P1"):
                continue
            for left, right in zip(locus.tokens, locus.tokens[1:]):
                a, b = located.get(id(left)), located.get(id(right))
                if a is None or b is None or not (left.clean and right.clean):
                    continue
                rows.append({"left": ivtff.last_unit(left.text), "right": ivtff.first_unit(right.text),
                             "gap": b[1] - (a[1] + a[3]), "sep": right.sep, "page": page.name,
                             "language": page.language})
    return rows


def odds_ratio(part):
    yq = sum(1 for r in part if r["left"] == "y" and r["right"] == "q") + 0.5
    y_ = sum(1 for r in part if r["left"] == "y" and r["right"] != "q") + 0.5
    oq = sum(1 for r in part if r["left"] != "y" and r["right"] == "q") + 0.5
    o_ = sum(1 for r in part if r["left"] != "y" and r["right"] != "q") + 0.5
    return yq * o_ / (y_ * oq)


def by_distance(edition, rows, reps):
    out = []
    for language in ("all", "A", "B"):
        subset = [r for r in rows if language == "all" or r["language"] == language]
        spaces = [r for r in subset if r["sep"] != "-"]
        drawing = [r for r in subset if r["sep"] == "-"]
        groups = [("space", name, [r for r in spaces if lo <= r["gap"] <= hi]) for name, lo, hi in SPACE_BINS]
        if len(drawing) >= 200:
            middle = float(np.median([r["gap"] for r in drawing]))
            groups.append(("drawing", f"under {middle:.0f}", [r for r in drawing if r["gap"] < middle]))
            groups.append(("drawing", f"{middle:.0f} or more", [r for r in drawing if r["gap"] >= middle]))
        for kind, name, part in groups:
            if len(part) < 150:
                continue
            res = coupling([r["left"] for r in part], [r["right"] for r in part],
                           [r["page"] for r in part], reps)
            q = rate_contrast([(r["left"], r["right"], r["page"]) for r in part])
            out.append({"edition": edition, "language": language, "between": kind, "gap_pixels": name,
                        "pairs": len(part), "median_gap": fmt(float(np.median([r["gap"] for r in part])), 0),
                        "ends_in_y": fmt(q["n_after"] / len(part), 3),
                        "q_after_y": fmt(q["rate_after"], 3), "q_after_other": fmt(q["rate_other"], 3),
                        "q_difference": fmt(q["difference"], 3), "q_difference_low": fmt(q["low"], 3),
                        "q_difference_high": fmt(q["high"], 3), "odds_ratio": fmt(odds_ratio(part), 2),
                        "excess_bits": fmt(res["excess"]), "monte_carlo_p": fmt(res["p"])})
    return out


def weighted_correlation(x, y, w):
    mx, my = np.average(x, weights=w), np.average(y, weights=w)
    cov = np.average((x - mx) * (y - my), weights=w)
    return cov / math.sqrt(np.average((x - mx) ** 2, weights=w) * np.average((y - my) ** 2, weights=w))


def pair_gaps(edition, rows, reps, seed=SEED):
    """Are favoured pairs written closer together than their two shapes predict?

    The width of a space depends on the shapes that flank it: a plume or a tall stem
    changes where a rectangle ends. An additive model gives each ending and each
    opening its own shift. What is left over for a particular pair is compared with
    how much more often than chance that pair occurs.
    """
    summary, table = [], []
    for language in ("all", "A", "B"):
        part = [r for r in rows if r["sep"] == "." and -6 <= r["gap"] <= 30
                and (language == "all" or r["language"] == language)]
        lefts, rights = Counter(r["left"] for r in part), Counter(r["right"] for r in part)
        part = [r for r in part if lefts[r["left"]] >= 100 and rights[r["right"]] >= 100]
        endings = sorted({r["left"] for r in part})
        openings = sorted({r["right"] for r in part})
        gap = np.array([r["gap"] for r in part], dtype=float)
        li = np.array([endings.index(r["left"]) for r in part])
        ri = np.array([openings.index(r["right"]) for r in part])
        design = np.zeros((len(part), len(endings) + len(openings)))
        design[np.arange(len(part)), li] = 1
        design[np.arange(len(part)), len(endings) + ri] = 1
        fitted = design @ np.linalg.lstsq(design, gap, rcond=None)[0]
        residual = gap - fitted
        pair_code = li * len(openings) + ri
        counts = np.bincount(pair_code, minlength=len(endings) * len(openings))
        keep = np.where(counts >= 30)[0]
        n = len(part)
        left_n, right_n = np.bincount(li), np.bincount(ri)
        pmi = np.array([math.log2(counts[k] * n / (left_n[k // len(openings)] * right_n[k % len(openings)]))
                        for k in keep])
        weight = counts[keep].astype(float)

        def pair_means(values):
            return (np.bincount(pair_code, weights=values, minlength=len(counts)) / np.maximum(counts, 1))[keep]

        means = pair_means(residual)
        observed = weighted_correlation(pmi, means, weight)
        slope = np.polyfit(pmi, means, 1, w=np.sqrt(weight))[0]
        rng = np.random.default_rng(seed + 31)
        order = np.argsort(li, kind="stable")
        sorted_li = li[order]
        below = 0
        for _ in range(reps):
            inner = np.lexsort((rng.random(len(li)), sorted_li))
            shuffled = np.empty_like(residual)
            shuffled[order] = residual[order][inner]
            below += weighted_correlation(pmi, pair_means(shuffled), weight) <= observed
        summary.append({"edition": edition, "language": language, "spaces": n, "pair_types": len(keep),
                        "weighted_correlation": fmt(observed, 3), "pixels_per_bit": fmt(slope, 3),
                        "permutation_p": fmt((1 + below) / (1 + reps)), "permutations": reps})
        if language == "all":
            raw_means = (np.bincount(pair_code, weights=gap, minlength=len(counts)) / np.maximum(counts, 1))[keep]
            for k, bits, mean, raw in zip(keep, pmi, means, raw_means):
                table.append({"edition": edition, "ending": endings[k // len(openings)],
                              "opening": openings[k % len(openings)], "count": int(counts[k]),
                              "log2_observed_over_expected": fmt(bits, 3),
                              "mean_gap_pixels": fmt(raw, 2), "gap_beyond_shapes_pixels": fmt(mean, 2)})
    table.sort(key=lambda r: (r["edition"], float(r["gap_beyond_shapes_pixels"])))
    return summary, table


def separator_widths(rows):
    """Measured width of the three separators that the ZL edition distinguishes."""
    out = []
    for sep, name in ((",", "doubtful space"), (".", "clear space"), ("-", "drawing gap")):
        gaps = np.array([r["gap"] for r in rows if r["sep"] == sep], dtype=float)
        out.append({"separator": name, "pairs": len(gaps), "mean_pixels": fmt(float(gaps.mean()), 2),
                    "median_pixels": fmt(float(np.median(gaps)), 0),
                    "share_under_3_pixels": fmt(float((gaps < 3).mean()), 3)})
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--inputs", type=Path)
    parser.add_argument("--output", type=Path, default=Path(__file__).parent)
    parser.add_argument("--reps", type=int, default=500)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    boxes = load_boxes()
    coverage, distance, summary, table, widths = [], [], [], [], []
    for edition in ("IT", "ZL"):
        pages = ivtff.load(edition, args.inputs)
        located, pages_covered = align(pages, boxes)
        tokens, matched = sum(c[1] for c in pages_covered), sum(c[2] for c in pages_covered)
        rows = measured_pairs(pages, located)
        widths_per_unit = [w[3] / len(w[0]) for w in located.values() if len(w[0]) >= 3]
        coverage.append({"edition": edition, "pages_with_boxes": len(pages_covered), "tokens": tokens,
                         "tokens_located": matched, "share_located": fmt(matched / tokens, 3),
                         "measured_pairs": len(rows),
                         "median_pixels_per_eva_character": fmt(float(np.median(widths_per_unit)), 1)})
        distance += by_distance(edition, rows, args.reps)
        s, t = pair_gaps(edition, rows, 2 * args.reps)
        summary += s
        table += t
        if edition == "ZL":
            widths = separator_widths(rows)
    write_csv(args.output / "distance-coverage.csv", coverage)
    write_csv(args.output / "junction-by-distance.csv", distance)
    write_csv(args.output / "pair-gap-summary.csv", summary)
    write_csv(args.output / "pair-gaps.csv", table)
    write_csv(args.output / "separator-widths.csv", widths)
    for row in distance:
        if row["language"] == "all" and row["edition"] == "IT":
            print(f"{row['between']:8s} {row['gap_pixels']:24s} pairs {row['pairs']:5d} "
                  f"excess {row['excess_bits']} p {row['monte_carlo_p']} odds ratio {row['odds_ratio']}")
    for row in summary:
        print(row)


if __name__ == "__main__":
    main()
