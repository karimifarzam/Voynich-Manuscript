"""Check a documented 42-initial Hebrew acrostic against the two deposited transcriptions."""

import argparse
import csv
import sys
from collections import Counter, defaultdict
from itertools import groupby
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "text-analysis"))
sys.path.insert(0, str(ROOT / "interpretation/astromagia-ciphers/formula"))
from boundaries import ivtff
from search import locate

FINAL_FORMS = str.maketrans("ךםןףץ", "כמנפצ")
LENGTHS = (6, 12, 18, 42)


def source():
    with (HERE / "prayer.csv").open(encoding="utf8") as rows:
        lines = list(csv.DictReader(rows))
    assert len(lines) == 7
    values = []
    for line in lines:
        words = line["consonantal_words"].split()
        initials = "".join(word[0] for word in words)
        assert len(words) == 6 and initials == line["initials"].translate(FINAL_FORMS)
        values.extend(initials)
    return values


def matched(target, observed):
    """Length of compatible prefix under any injective, consistent assignment."""
    forward, backward = {}, {}
    for i, (letter, sign) in enumerate(zip(target, observed)):
        if sign is None:
            continue
        if (
            forward.setdefault(letter, sign) != sign
            or backward.setdefault(sign, letter) != letter
        ):
            return i
    return len(observed)


def uninterrupted_lines(rows, closed):
    """Yield chunks of adjacent undamaged-by-layout lines within one closed paragraph."""
    chunks = []
    active = []
    previous = None
    for words, edges in rows:
        if any(edges) or any(word.gap for word in words):
            previous = None
            continue
        for para, segment in groupby(words, key=lambda w: w.paragraph):
            line = list(segment)
            if para not in closed:
                previous = None
                continue
            number = line[0].line
            if previous != (para, number - 1):
                active = []
                chunks.append(active)
            active.append(line)
            previous = (para, number)
    return chunks


def edge(word, units, right):
    if not word.clean:
        return None
    signs = word.text if units == "characters" else ivtff.UNIT.findall(word.text)
    return signs[-1] if right else signs[0]


def run(output):
    target = source()
    example = {letter: str(i) for i, letter in enumerate(dict.fromkeys(target))}
    encoded = [example[letter] for letter in target]
    assert matched(target, encoded) == 42
    assert matched(target, encoded[:12] + [encoded[0]] + encoded[13:]) == 12
    assert matched(target, [None] + encoded[1:]) == 42
    assert matched(target, [encoded[0], encoded[0]]) == 1
    counts = defaultdict(Counter)
    best = {}
    for edition in ("ZL", "IT"):
        quires = {page.name: page.quire for page in ivtff.load(edition)}
        gaps = ("split", "join") if edition == "ZL" else ("split",)
        for gap in gaps:
            for page, rows, closed in locate(edition, gap == "join"):
                section = "Q20" if quires[page] == "T" else "other quires"
                for lines in uninterrupted_lines(rows, closed):
                    for bottom in (False, True):
                        for right in (False, True):
                            ordered = [
                                w
                                for line in (reversed(lines) if bottom else lines)
                                for w in (reversed(line) if right else line)
                            ]
                            for units in ("grouped", "characters"):
                                key = (
                                    edition,
                                    gap,
                                    section,
                                    units,
                                    "up" if bottom else "down",
                                    "right" if right else "left",
                                )
                                stats = counts[key]
                                edges = [edge(w, units, right) for w in ordered]
                                for start in range(len(edges) - 41):
                                    observed = edges[start : start + 42]
                                    if observed.count(None) > 8:
                                        stats["excluded"] += 1
                                        continue
                                    stats["eligible"] += 1
                                    stats["all_known"] += int(None not in observed)
                                    n = matched(target, observed)
                                    for length in LENGTHS:
                                        if n >= length:
                                            stats[length] += 1
                                    if n > stats["maximum"]:
                                        stats["maximum"] = n
                                        first = ordered[start]
                                        last = ordered[start + 41]
                                        best[key] = (
                                            f"{first.ident}#{first.slot}",
                                            f"{last.ident}#{last.slot}",
                                            " ".join(
                                                "?" if c is None else c
                                                for c in observed
                                            ),
                                        )
    fields = [
        "edition",
        "uncertain_spaces",
        "area",
        "units",
        "line_order",
        "word_start_edge",
    ]
    with (output / "counts.csv").open("w", encoding="utf8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            fields
            + [
                "excluded",
                "eligible",
                "all_known",
                "match6",
                "match12",
                "match18",
                "match42",
                "maximum",
            ]
        )
        for key, stats in sorted(counts.items()):
            writer.writerow(
                [
                    *key,
                    stats["excluded"],
                    stats["eligible"],
                    stats["all_known"],
                    *(stats[n] for n in LENGTHS),
                    stats["maximum"],
                ]
            )
    with (output / "examples.csv").open("w", encoding="utf8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            fields
            + [
                "best_prefix",
                "start_zero_based_slot",
                "end_zero_based_slot",
                "window_edges",
            ]
        )
        for key, location in sorted(best.items()):
            writer.writerow([*key, counts[key]["maximum"], *location])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    run(args.output)
