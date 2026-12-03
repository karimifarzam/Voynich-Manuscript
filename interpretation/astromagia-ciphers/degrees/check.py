"""Test the first three Barberini degree cells for Aries and Taurus against whole Lz labels."""

import argparse
import csv
import itertools
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "text-analysis"))
from boundaries import ivtff

PANELS = {"f70v1": "Aries", "f71r": "Aries", "f71v": "Taurus", "f72r1": "Taurus"}
SOURCE = {"Aries": ("a", "ab", "ac"), "Taurus": ("e", "eb", "ec")}
POLICIES = ("single-split-commas", "single-join-commas", "whole-join-all")
PARSINGS = ("grouped", "constituent")


def units(text, parsing):
    return tuple(ivtff.UNIT.findall(text) if parsing == "grouped" else text)


def audit_bound(raw, parsing):
    """Minimum whole length over explicit alternatives, granting a braced ligature just one unit."""
    text = raw.replace(".", "").replace(",", "")
    choices = re.split(r"(\[[a-z:]+\]|\{[a-z]+\})", text)
    strings = [""]
    for piece in choices:
        if piece.startswith("["):
            options = piece[1:-1].split(":")
        elif piece.startswith("{"):
            options = ["!"]
        else:
            if not re.fullmatch("[a-z]*", piece):
                raise ValueError(f"Unresolved IVTFF annotation in {raw!r}")
            options = [piece]
        strings = [s + opt for s in strings for opt in options]
    return min(sum(len(units(part, parsing)) for part in s.split("!")) + s.count("!") for s in strings)


def load(edition):
    results = []
    for line in ivtff.read_bytes(ivtff.EDITIONS[edition]).splitlines():
        m = ivtff.LOCUS.match(line)
        if not m:
            continue
        page, number, locator, kind, field = m.groups()
        if page not in PANELS or kind != "Lz" or locator == "!":
            continue
        raw = re.sub(r"<![^>]*>", "", field).strip()
        if re.search(r"[^a-z.,:\[\]{}]", raw):
            raise ValueError(f"Unrecognised mark in {raw!r}")
        results.append(dict(edition=edition, sign=PANELS[page], panel=page,
                            locus=f"{page}.{number}", raw=raw,
                            flagged=int(not re.fullmatch("[a-z.,]+", raw)),
                            clear_gaps=raw.count("."), doubtful_gaps=raw.count(","),
                            grouped_min=audit_bound(raw, "grouped"),
                            constituent_min=audit_bound(raw, "constituent")))
    assert Counter(row["panel"] for row in results) == dict.fromkeys(PANELS, 15)
    return results


def accepts(row, policy):
    if row["flagged"]:
        return False
    if policy == "whole-join-all":
        return True
    return not row["clear_gaps"] and (policy == "single-join-commas" or not row["doubtful_gaps"])


def shape_stats(labels):
    """Candidate initials with two endings; then oriented, injective three-letter keys."""
    singletons = {word[0] for word in labels if len(word) == 1}
    ends = defaultdict(set)
    for word in labels:
        if len(word) == 2:
            ends[word[0]].add(word[1])
    initials = {start for start, tails in ends.items() if len(tails) >= 2}
    triples = {(start, b, c) for start in singletons for b, c in itertools.permutations(ends[start], 2)
               if len({start, b, c}) == 3}
    return initials, triples


def cross_keys(first, second):
    """a/e and the common ordered b/c endings must be four distinct units."""
    return sum(1 for a, b, c in first for e, x, y in second
               if (b, c) == (x, y) and len({a, e, b, c}) == 4)


def summarize(rows, policy, parsing):
    eligible = [row for row in rows if accepts(row, policy)]
    labels = [units(re.sub("[.,]", "", row["raw"]), parsing) for row in eligible]
    shortest = min(map(len, labels))
    initials, triples = shape_stats(labels)
    # Pieces are reported as a diagnostic only. Both clear and uncertain spaces split here.
    subwords = [(row, part) for row in rows if not row["flagged"]
                for part in re.split(r"[.,]", row["raw"]) if part != row["raw"]]
    short_pieces = [f'{row["locus"]} {part}' for row, part in subwords if len(units(part, parsing)) <= 2]
    return dict(edition=rows[0]["edition"], sign=rows[0]["sign"], policy=policy, parsing=parsing,
                loci=len(rows), flagged=sum(row["flagged"] for row in rows), eligible=len(eligible),
                clean_excluded_spacing=len(rows) - sum(row["flagged"] for row in rows) - len(eligible),
                one_unit=sum(len(w) == 1 for w in labels), two_units=sum(len(w) == 2 for w in labels),
                two_unit_initials_with_two_distinct_endings=len(initials), matching_triple_keys=len(triples),
                min_units=shortest, shortest=" | ".join(f'{row["locus"]} {row["raw"]}'
                    for row, word in zip(eligible, labels) if len(word) == shortest),
                flagged_min=min((row[parsing + "_min"] for row in rows if row["flagged"]), default=""),
                short_component_count=len(short_pieces), short_components=" | ".join(short_pieces)), triples


def write(path, rows):
    with path.open("w", newline="", encoding="utf-8") as out:
        writer = csv.DictWriter(out, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE)
    out = parser.parse_args().output
    out.mkdir(parents=True, exist_ok=True)
    control = [shape_stats([tuple(w) for w in SOURCE[sign]])[1] for sign in SOURCE]
    # Unordered second and third positions admit the b/c swap in the source itself.
    control_count = cross_keys(*control)
    assert control_count == 2
    inventory, totals, joint = [], [], []
    for edition in ivtff.EDITIONS:
        rows = load(edition)
        inventory.extend(rows)
        for policy, parsing in itertools.product(POLICIES, PARSINGS):
            sets = []
            for sign in SOURCE:
                counts, triples = summarize([r for r in rows if r["sign"] == sign], policy, parsing)
                totals.append(counts)
                sets.append(triples)
            joint.append(dict(edition=edition, policy=policy, parsing=parsing,
                              matching_six_cell_keys=cross_keys(*sets), source_control_keys=control_count))
    write(out / "loci.csv", inventory)
    write(out / "counts.csv", totals)
    write(out / "shared-key.csv", joint)


if __name__ == "__main__":
    main()
