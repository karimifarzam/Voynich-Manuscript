"""Exact rotation search for an uninterrupted 22-place alphabet display on f57v.3."""

import argparse
import csv
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "text-analysis/corpus"))
from analyze import LOCUS, SOURCES, read_source


def read_ring(edition, source_dir):
    for line in read_source(edition, source_dir).splitlines():
        match = LOCUS.match(line)
        if match and match.groups()[:4] == ("f57v", "3", "+", "Cc"):
            line_text = match.group(5).replace("<->", ".").replace("<~>", ".")
            words = re.sub(r"<[^>]*>", "", line_text).split(".")
            assert all(words)
            return words
    raise ValueError(f"Missing f57v.3 in {edition}")


def distinct_bounds(readings):
    certain = {text for text in readings if text != "?" and not text.startswith("[")}
    # Admit a fresh private glyph for every uncertain position, even explicit [d:j].
    unknowns = sum(text == "?" or text.startswith("[") for text in readings)
    return len(certain), unknowns, len(certain) + unknowns


def layouts(size):
    for start in range(size):
        for step in (1, -1):

            def run(origin, sense, count):
                return [(origin + sense * n) % size for n in range(count)]

            yield "contiguous_22", start, step, "", run(start, step, 22)
            for offset in sorted({size // 2, (size + 1) // 2}):
                for other_step in (step, -step):
                    positions = run(start, step, 11) + run(
                        start + offset, other_step, 11
                    )
                    assert len(set(positions)) == 22
                    alignment = "same" if step == other_step else "opposed"
                    yield f"opposite_11s_{alignment}", start, step, offset, positions


def examine(edition, convention, ring):
    choices = {}
    for layout, start, step, offset, positions in layouts(len(ring)):
        readings = [ring[i] for i in positions]
        known, unknown, upper = distinct_bounds(readings)
        row = {
            "edition": edition,
            "ring": convention,
            "length": len(ring),
            "layout": layout,
            "start_1based": start + 1,
            "step": step,
            "opposite_offset": offset,
            "certain_types": known,
            "uncertain_slots": unknown,
            "max_distinct_if_all_uncertain_unique": upper,
            "slots_1based": " ".join(str(i + 1) for i in positions),
            "readings": " ".join(readings),
        }
        choices.setdefault(layout, []).append(row)
    summary = []
    for layout, rows in choices.items():
        winner = max(rows, key=lambda r: r["max_distinct_if_all_uncertain_unique"])
        maximum = winner["max_distinct_if_all_uncertain_unique"]
        summary.append(
            {
                "edition": edition,
                "ring": convention,
                "layout": layout,
                "candidates": len(rows),
                "candidates_reaching_22": sum(
                    r["max_distinct_if_all_uncertain_unique"] == 22 for r in rows
                ),
                "best_generous_bound": maximum,
                "candidates_at_best_bound": sum(
                    r["max_distinct_if_all_uncertain_unique"] == maximum for r in rows
                ),
                "first_best_start": winner["start_1based"],
                "first_best_step": winner["step"],
                "first_best_offset": winner["opposite_offset"],
                "certain_at_first_best": winner["certain_types"],
                "uncertain_at_first_best": winner["uncertain_slots"],
            }
        )
    return [row for rows in choices.values() for row in rows], summary


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as out:
        writer = csv.DictWriter(out, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, default=ROOT / "inputs/transcriptions")
    parser.add_argument("--output", type=Path, default=HERE)
    args = parser.parse_args()
    candidates, results = [], []
    for edition in SOURCES:
        raw = read_ring(edition, args.inputs)
        assert len(raw) == (68 if edition.startswith("ZL") else 69)
        readings = [("four_runs_of_17", raw[:68])]
        if edition.startswith("ZL"):
            assert raw.count("@169;v") == 4
            expanded = [
                unit
                for text in raw
                for unit in (["@169;", "v"] if text == "@169;v" else [text])
            ]
            readings.append(("split_compound_at169_v", expanded))
        if len(raw) == 69:
            assert raw[-1] == "n"
            readings.append(("include_trailing_n", raw))
        for convention, ring in readings:
            rows, summary = examine(edition, convention, ring)
            candidates.extend(rows)
            results.extend(summary)
    args.output.mkdir(parents=True, exist_ok=True)
    write_csv(args.output / "alignments.csv", candidates)
    write_csv(args.output / "summary.csv", results)


if __name__ == "__main__":
    main()
