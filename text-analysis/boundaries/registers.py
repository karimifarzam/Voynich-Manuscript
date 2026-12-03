"""How does a token begin and end, depending on what stands next to it on the page?

Tabulates the first and last unit of tokens in each layout context: the start of a
paragraph, the start of a later line, directly after a drawing, after a doubtful or a
clear space, and standing alone as a label. Also counts how often an o+gallows
opening (ok-, ot-, op-, of-) carries an initial q in each context, and whether
successive lines avoid opening alike.

Run from the repository root:
    python text-analysis/boundaries/registers.py --output build/registers
"""
import argparse
import re
from pathlib import Path

import numpy as np

import ivtff
from common import GALLOWS, SEED, Counter, defaultdict, fmt, jensen_shannon, write_csv

OPENINGS = ("q", "o", "ch/sh", "gallows", "d", "y", "s", "a", "l")
CLOSINGS = ("y", "n", "l", "r", "s", "m", "d", "o", "g")
LABELS = {"Lz": "label: zodiac figure", "Lf": "label: plant fragment", "Lc": "label: container",
          "Ln": "label: bathing figure", "Lt": "label: tube or tub", "Ls": "label: star",
          "L0": "label: unattached", "La": "label: other diagram"}
ELIGIBLE = re.compile(r"q?o[ktpf]")
GROUPS = {"all": lambda p: True, "A": lambda p: p.language == "A", "B": lambda p: p.language == "B"}


def opening(token):
    unit = ivtff.first_unit(token.text)
    return "ch/sh" if unit in ("ch", "sh") else "gallows" if unit in GALLOWS else unit


def contexts(pages):
    """Yield (page, token, opening context, closing context) for clean tokens."""
    for page in pages:
        for locus in page.loci:
            tokens = locus.tokens
            if locus.kind in LABELS:
                for i, token in enumerate(tokens):
                    if token.clean:
                        yield page, token, LABELS[locus.kind] if i == 0 else None, None
                continue
            if locus.kind not in ("P0", "P1"):
                continue
            for i, token in enumerate(tokens):
                if not token.clean:
                    continue
                if i == 0:
                    before = "paragraph start" if token.para_start else "line start"
                elif token.sep == "-":
                    before = "after a drawing"
                elif token.sep == ",":
                    before = "after a doubtful space"
                elif not tokens[i - 1].clean:
                    before = None
                elif ivtff.last_unit(tokens[i - 1].text) == "y":
                    before = "after a clear space, previous ends in y"
                else:
                    before = "after a clear space, previous ends otherwise"
                if i == len(tokens) - 1:
                    after = "paragraph end" if token.para_end else "line end"
                else:
                    after = {"-": "before a drawing", ",": "before a doubtful space",
                             ".": "before a clear space"}[tokens[i + 1].sep]
                yield page, token, before, after


def tables(edition, pages):
    openings, closings, eligible, distances = [], [], [], []
    for group, keep in GROUPS.items():
        first, last, length = defaultdict(Counter), defaultdict(Counter), defaultdict(list)
        qo = defaultdict(lambda: defaultdict(lambda: [0, 0]))
        for page, token, before, after in contexts(pages):
            if not keep(page):
                continue
            if before:
                first[before][opening(token)] += 1
                if ELIGIBLE.match(token.text):
                    cell = qo[before][page.name]
                    cell[0] += 1
                    cell[1] += token.text.startswith("q")
            if after:
                last[after][ivtff.last_unit(token.text)] += 1
                length[after].append(len(token.units))
        for context, counts in first.items():
            n = sum(counts.values())
            if n >= 25:
                openings.append({"edition": edition, "language": group, "context": context, "tokens": n,
                                 **{k: fmt(counts[k] / n, 3) for k in OPENINGS}})
        for context, counts in last.items():
            n = sum(counts.values())
            if n >= 25:
                closings.append({"edition": edition, "language": group, "context": context, "tokens": n,
                                 "mean_units": fmt(float(np.mean(length[context])), 2),
                                 **{k: fmt(counts[k] / n, 3) for k in CLOSINGS}})
        rng = np.random.default_rng(SEED + 41)
        for context, per_page in qo.items():
            table = np.array(list(per_page.values()), dtype=float)
            n, with_q = table.sum(0)
            if n < 20:
                continue
            sums = table[rng.integers(0, len(table), (1000, len(table)))].sum(1)
            shares = sums[:, 1] / np.maximum(sums[:, 0], 1)
            eligible.append({"edition": edition, "language": group, "context": context,
                             "o_gallows_openings": int(n), "with_q": int(with_q),
                             "share_with_q": fmt(with_q / n, 3),
                             "share_low": fmt(float(np.percentile(shares, 2.5)), 3),
                             "share_high": fmt(float(np.percentile(shares, 97.5)), 3)})
        if group == "all":
            names = [c for c in first if sum(first[c].values()) >= 100]
            for a in names:
                for b in names:
                    if a < b:
                        distances.append({"edition": edition, "context_a": a, "context_b": b,
                                          "jensen_shannon_bits": fmt(jensen_shannon(first[a], first[b]))})
    return openings, closings, eligible, distances


def line_starts(edition, pages, draws=2000, seed=SEED):
    """Do successive lines of a paragraph open with the same unit less often than chance?"""
    paragraphs, current = [], []
    for page in pages:
        for locus in page.loci:
            if locus.kind not in ("P0", "P1") or not locus.tokens:
                continue
            token = locus.tokens[0]
            if token.para_start:
                if len(current) > 2:
                    paragraphs.append(current)
                current = []
            elif token.clean:
                current.append(opening(token))
            else:
                current.append(None)
        if len(current) > 2:
            paragraphs.append(current)
        current = []

    def repeats(lines, unit=None):
        return sum(1 for a, b in zip(lines, lines[1:]) if a and a == b and (unit is None or a == unit))

    rng = np.random.default_rng(seed + 43)
    out = []
    for unit in (None, "q", "o", "d", "y", "s", "ch/sh"):
        observed = sum(repeats(p, unit) for p in paragraphs)
        shuffled = np.array([sum(repeats([p[i] for i in np.argsort(rng.random(len(p)))], unit)
                                 for p in paragraphs) for _ in range(draws if unit is None else draws // 4)])
        out.append({"edition": edition, "opening": unit or "any", "paragraphs": len(paragraphs),
                    "same_opening_on_next_line": observed, "shuffled_mean": fmt(float(shuffled.mean()), 1),
                    "ratio": fmt(observed / shuffled.mean(), 3),
                    "shuffles_at_or_below": int((shuffled <= observed).sum()), "shuffles": len(shuffled)})
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--inputs", type=Path)
    parser.add_argument("--output", type=Path, default=Path(__file__).parent)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    openings, closings, eligible, distances, starts = [], [], [], [], []
    for edition in ("ZL", "IT"):
        pages = ivtff.load(edition, args.inputs)
        a, b, c, d = tables(edition, pages)
        openings += a
        closings += b
        eligible += c
        distances += d
        starts += line_starts(edition, pages)
    write_csv(args.output / "openings-by-context.csv", openings)
    write_csv(args.output / "closings-by-context.csv", closings)
    write_csv(args.output / "q-share-by-context.csv", eligible)
    write_csv(args.output / "opening-distances.csv", distances)
    write_csv(args.output / "line-start-repeats.csv", starts)
    for row in eligible:
        if row["edition"] == "ZL" and row["language"] == "all":
            print(f"{row['context']:46s} {row['with_q']:>5}/{row['o_gallows_openings']:<5} "
                  f"{row['share_with_q']} [{row['share_low']}, {row['share_high']}]")


if __name__ == "__main__":
    main()
