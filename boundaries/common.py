"""Shared helpers for the boundary studies: adjacent-token rows, coupling statistics, CSV output."""
import csv
import math
from collections import Counter, defaultdict

import numpy as np

import ivtff

SEED = 20261201
PARAGRAPH = ("P0", "P1")
GALLOWS = ("k", "t", "p", "f", "cth", "ckh", "cph", "cfh")
# Boundary classes between two successive tokens of running paragraph text.
#   narrow  doubtful space (ZL comma)            clear  ordinary space
#   gap     drawing between the two tokens       line   next line of the same paragraph
#   para    paragraph break
CLASSES = ("narrow", "clear", "gap", "line", "para")
SEPARATOR = {",": "narrow", ".": "clear", "-": "gap"}


def write_csv(path, rows, fields=None):
    with open(path, "w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields or list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def fmt(value, digits=4):
    return f"{value:.{digits}f}"


def adjacent(pages, kinds=PARAGRAPH):
    """Yield one record per pair of successive paragraph tokens on a page.

    Both tokens must be plain lowercase EVA. Pairs inside a locus take the class of
    the separator between them. Pairs that bridge two successive paragraph loci are
    'line' when the second locus continues the paragraph on the next line, and 'para'
    when a paragraph mark stands between them. Other bridges (titles set to the
    right, free-floating blocks) are skipped.
    """
    for page in pages:
        previous = None
        for locus in page.loci:
            if locus.kind not in kinds or not locus.tokens:
                previous = None
                continue
            tokens = locus.tokens
            if previous is not None:
                left, right = previous.tokens[-1], tokens[0]
                if right.para_start or left.para_end:
                    cls = "para"
                elif locus.locator == "+":
                    cls = "line"
                else:
                    cls = None
                if cls and left.clean and right.clean:
                    yield {"class": cls, "left": left, "right": right, "page": page,
                           "locus": previous, "right_locus": locus}
            for left, right in zip(tokens, tokens[1:]):
                if left.clean and right.clean:
                    yield {"class": SEPARATOR[right.sep], "left": left, "right": right,
                           "page": page, "locus": locus, "right_locus": locus}
            previous = locus


def edge_rows(pages):
    """Adjacent pairs reduced to (class, last unit, first unit, page name, language)."""
    return [(r["class"], ivtff.last_unit(r["left"].text), ivtff.first_unit(r["right"].text),
             r["page"].name, r["page"].language) for r in adjacent(pages)]


def _codes(values):
    table = {v: i for i, v in enumerate(sorted(set(values)))}
    return np.array([table[v] for v in values], dtype=np.int64), len(table)


def _mi(a, b, ka, kb, weights=None):
    joint = np.bincount(a * kb + b, weights=weights, minlength=ka * kb).astype(float).reshape(ka, kb)
    n = joint.sum()
    expected = joint.sum(1, keepdims=True) * joint.sum(0, keepdims=True) / n
    mask = joint > 0
    return float((joint[mask] / n * np.log2(joint[mask] / expected[mask])).sum())


class _Shuffler:
    """Permute the right-hand values among pairs of the same stratum."""

    def __init__(self, strata, seed):
        self.codes, _ = _codes(strata)
        self.order = np.argsort(self.codes, kind="stable")
        self.sorted = self.codes[self.order]
        self.rng = np.random.default_rng(seed)

    def __call__(self, values):
        inner = np.lexsort((self.rng.random(len(values)), self.sorted))
        shuffled = np.empty_like(values)
        shuffled[self.order] = values[self.order][inner]
        return shuffled


def coupling(lefts, rights, strata, reps=500, seed=SEED):
    """Mutual information of two edge variables with a stratified shuffle baseline.

    The shuffle permutes the right-hand values among pairs of the same stratum
    (normally the page). It keeps every page's inventory of endings and openings and
    removes their pairing, so the excess is the part of the dependence that needs the
    two tokens to be neighbours. Returns observed bits, mean shuffled bits, excess,
    and the one-sided Monte Carlo p value (1 + exceedances) / (1 + reps).
    """
    a, ka = _codes(lefts)
    b, kb = _codes(rights)
    observed = _mi(a, b, ka, kb)
    shuffle = _Shuffler(strata, seed)
    nulls = np.array([_mi(a, shuffle(b), ka, kb) for _ in range(reps)])
    return {"observed": observed, "shuffled": float(nulls.mean()),
            "excess": observed - float(nulls.mean()),
            "p": (1 + int((nulls >= observed).sum())) / (1 + reps)}


def excess_interval(lefts, rights, strata, draws=200, inner=4, seed=SEED):
    """Percentile interval of the excess when whole pages are resampled with replacement.

    A page drawn twice counts twice in the observed table and in the shuffled tables
    alike, so duplicated pages cannot create a spurious dependence.
    """
    a, ka = _codes(lefts)
    b, kb = _codes(rights)
    shuffle = _Shuffler(strata, seed + 2)
    pages = shuffle.codes
    count = int(pages.max()) + 1
    rng = np.random.default_rng(seed + 1)
    values = []
    for _ in range(draws):
        weights = np.bincount(rng.integers(0, count, count), minlength=count)[pages].astype(float)
        observed = _mi(a, b, ka, kb, weights)
        null = np.mean([_mi(a, shuffle(b), ka, kb, weights) for _ in range(inner)])
        values.append(observed - null)
    return float(np.percentile(values, 2.5)), float(np.percentile(values, 97.5))


def rate_contrast(rows, left_value="y", right_value="q", draws=1000, seed=SEED):
    """P(right = q | left = y) minus P(right = q | left != y), with a page-bootstrap interval.

    rows are (left unit, right unit, page name).
    """
    by = defaultdict(lambda: [0, 0, 0, 0])      # n_y, yq, n_other, other_q
    for left, right, page in rows:
        cell = by[page]
        if left == left_value:
            cell[0] += 1
            cell[1] += right == right_value
        else:
            cell[2] += 1
            cell[3] += right == right_value
    table = np.array([by[k] for k in sorted(by)], dtype=float)
    total = table.sum(0)

    def stat(t):
        after = t[1] / t[0] if t[0] else float("nan")
        other = t[3] / t[2] if t[2] else float("nan")
        return after, other, after - other

    after, other, diff = stat(total)
    rng = np.random.default_rng(seed + 7)
    picks = rng.integers(0, len(table), (draws, len(table)))
    sums = table[picks].sum(1)
    with np.errstate(divide="ignore", invalid="ignore"):
        diffs = sums[:, 1] / sums[:, 0] - sums[:, 3] / sums[:, 2]
    diffs = diffs[np.isfinite(diffs)]
    lo, hi = (np.percentile(diffs, [2.5, 97.5]) if len(diffs) else (float("nan"),) * 2)
    return {"n_after": int(total[0]), "n_other": int(total[2]), "rate_after": after,
            "rate_other": other, "difference": diff, "low": float(lo), "high": float(hi)}


def jensen_shannon(p, q):
    """Jensen–Shannon divergence in bits between two Counters."""
    n1, n2 = sum(p.values()), sum(q.values())
    total = 0.0
    for key in set(p) | set(q):
        a, b = p.get(key, 0) / n1, q.get(key, 0) / n2
        m = (a + b) / 2
        if a:
            total += 0.5 * a * math.log2(a / m)
        if b:
            total += 0.5 * b * math.log2(b / m)
    return total


def language_filter(rows, language):
    return rows if language == "all" else [r for r in rows if r[4] == language]


__all__ = ["SEED", "PARAGRAPH", "GALLOWS", "CLASSES", "adjacent", "edge_rows", "coupling",
           "excess_interval", "rate_contrast", "jensen_shannon", "language_filter",
           "write_csv", "fmt", "Counter", "defaultdict"]
