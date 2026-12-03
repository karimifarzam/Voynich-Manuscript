"""Do ordered name lists fit the order of labels on the wheel diagrams?

A wheel with twelve labels might carry the twelve Hebrew months, or the twelve
Latin winds. Nobody can read the labels, but any letter-for-letter substitution
keeps three things: which names begin with the same letter, which end with the
same letter, and which names are long or short. For each wheel and each list
the script tries every starting point in both directions, scores the agreement
on those three counts, and then asks how often the same list in a random order
scores as well.

    python interpretation/celestial-lists/order.py --output /tmp/celestial-lists
"""
import argparse
import csv
import random
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "text-analysis/boundaries"))
import ivtff  # noqa: E402

SEED = 20261201
HERE = Path(__file__).parent
FINALS = str.maketrans("ךםןףץ", "כמנפצ")
# wheel: (page, locus kind, first locus number, how many)
SERIES = {
    "f67r1, twelve rays": ("f67r1", "Ri", 12),
    "f67r2, twelve outer labels": ("f67r2", "L0", 12),
    "f67r2, twelve sector labels": ("f67r2", "Ls", 12),
    "f67v1, twelve rim labels": ("f67v1", "L0", 12),
    "f68v2, twelve sector texts": ("f68v2", "Ro", 12),
    "f69r, twenty-two radial texts": ("f69r", "Ro", 22),
    "f69v, twenty-eight radial entries": ("f69v", "Ri", 28),
    "f67v1, seventeen rays": ("f67v1", "Ro", 17),
}
RING = "f57v, ring of seventeen single signs"


def labels(edition):
    pages = {p.name: p for p in ivtff.load(edition)}
    out = {}
    for name, (page, kind, count) in SERIES.items():
        loci = [l for l in pages[page].loci if l.kind == kind][:count]
        rows = []
        for locus in loci:
            units = [u for t in locus.tokens for u in ivtff.UNIT.findall(t.text)]
            rows.append((units[0], units[-1], len(units)) if units else None)
        if len(rows) == count and all(rows):
            out[name] = rows
    # f57v: the second ring is a run of single signs that repeats after seventeen places
    ring = [l for l in pages["f57v"].loci if l.kind == "Cc"][1].tokens[:17]
    # an unread sign ("?") is unknown, so it must not count as the same sign as another unread one
    signs = [t.text if t.text != "?" else f"unread {i}" for i, t in enumerate(ring)]
    out[RING] = [(s, s, 1) for s in signs]
    return out


def features(names):
    rows = []
    for name in names:
        letters = name.translate(FINALS).replace("-", "")
        rows.append((letters[0], letters[-1], len(letters)))
    return rows


def same(values):
    """Square table: do positions i and j carry the same value?"""
    array = np.array([hash(v) for v in values])
    table = (array[:, None] == array[None, :]).astype(float)
    np.fill_diagonal(table, 0)
    return table


def rank_vector(values):
    order = np.argsort(values, kind="stable")
    ranks = np.empty(len(values))
    ranks[order] = np.arange(len(values))
    for value in set(values):
        hit = np.array(values) == value
        ranks[hit] = ranks[hit].mean()
    ranks -= ranks.mean()
    norm = np.sqrt((ranks ** 2).sum())
    return ranks / norm if norm else ranks


def alignments(n):
    """Every starting point in both directions, as rows of position indices."""
    base = np.arange(n)
    return np.array([(start + direction * base) % n for direction in (1, -1) for start in range(n)])


def adjusted(both, sa, sb, total):
    """Adjusted Rand index from pair counts; 0 when either grouping has no repeat."""
    expected = sa * sb / total
    ceiling = (sa + sb) / 2
    return np.where(ceiling == expected, 0.0, (both - expected) / np.where(ceiling == expected, 1, ceiling - expected))


class Wheel:
    def __init__(self, rows):
        self.n = len(rows)
        self.first, self.last = same([r[0] for r in rows]), same([r[1] for r in rows])
        self.length = rank_vector([r[2] for r in rows])
        self.align = alignments(self.n)
        self.pairs = self.n * (self.n - 1) / 2

    def scores(self, feats, order):
        """Agreement of the list, taken in the given order, at every alignment."""
        first = same([feats[i][0] for i in order])
        last = same([feats[i][1] for i in order])
        length = rank_vector([feats[i][2] for i in order])
        a = self.align
        parts = []
        for mine, theirs in ((self.first, first), (self.last, last)):
            moved = theirs[a[:, :, None], a[:, None, :]]
            both = (mine[None] * moved).sum((1, 2)) / 2
            parts.append(adjusted(both, mine.sum() / 2, theirs.sum() / 2, self.pairs))
        parts.append(length[a] @ self.length)
        return np.array(parts)

    def best(self, feats, order):
        parts = self.scores(feats, order)
        total = parts.sum(0)
        k = int(total.argmax())
        return float(total[k]), parts[:, k], int(self.align[k][0]), 1 if k < self.n else -1


def encipher(names, rng):
    letters = sorted({c for n in names for c in n})
    key = dict(zip(letters, rng.sample(range(1000), len(letters))))
    return [(key[n[0]], key[n[-1]], len(n)) for n in names]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=HERE)
    parser.add_argument("--shuffles", type=int, default=1000)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    with (HERE / "lists.csv").open(encoding="utf-8") as stream:
        lists = list(csv.DictReader(stream))
    rng = random.Random(SEED)
    rows, power = [], []
    for edition in ("ZL", "IT"):
        for wheel_name, wheel_rows in labels(edition).items():
            wheel = Wheel(wheel_rows)
            for entry in lists:
                names = entry["names"].split()
                if len(names) != wheel.n:
                    continue
                feats = features(names)
                order = list(range(wheel.n))
                score, parts, start, direction = wheel.best(feats, order)
                as_good = 0
                for _ in range(args.shuffles):
                    rng.shuffle(order)
                    as_good += wheel.best(feats, order)[0] >= score - 1e-9
                rows.append({"edition": edition, "wheel": wheel_name, "list": entry["list"],
                             "tradition": entry["tradition"], "positions": wheel.n,
                             "score": f"{score:.3f}", "same_first_letter": f"{parts[0]:.3f}",
                             "same_last_letter": f"{parts[1]:.3f}", "length": f"{parts[2]:.3f}",
                             "starts_at": names[start], "direction": "forward" if direction == 1 else "reverse",
                             "shuffles": args.shuffles, "shuffles_as_good": as_good,
                             "p": f"{(as_good + 1) / (args.shuffles + 1):.4f}"})
    # If a wheel really carried a list under a one-to-one substitution, would the test see it?
    for entry in lists:
        names = [n.translate(FINALS).replace("-", "") for n in entry["names"].split()]
        feats = features(entry["names"].split())
        found, trials, inner = 0, 100, 199
        for _ in range(trials):
            shift = rng.randrange(len(names))
            wheel = Wheel(encipher(names[shift:] + names[:shift], rng))
            order = list(range(wheel.n))
            score = wheel.best(feats, order)[0]
            as_good = 0
            for _ in range(inner):
                rng.shuffle(order)
                as_good += wheel.best(feats, order)[0] >= score - 1e-9
            found += (as_good + 1) / (inner + 1) <= 0.05
        power.append({"list": entry["list"], "positions": len(names), "trials": trials,
                      "planted_lists_detected_at_0.05": found})
    for name, data in (("results.csv", rows), ("planted-check.csv", power)):
        with (args.output / name).open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(data[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(data)
    tested = len(rows)
    low = sum(float(r["p"]) <= 0.05 for r in rows)
    print(f"{tested} wheel-and-list comparisons; {low} with p <= 0.05 (about {tested * 0.05:.1f} expected by chance)")


if __name__ == "__main__":
    main()
