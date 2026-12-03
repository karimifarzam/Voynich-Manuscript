"""Test the ten retained Hebrew zodiac names against complete figure labels."""

import argparse
import csv
import itertools
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "text-analysis/patterns" / "zodiac"))
sys.path.insert(0, str(ROOT / "text-analysis"))
from boundaries import ivtff
from compare_wheels import extract

# Order of the extant Voynich sequence after collapsing the two doubled subjects.
NAMES = dict(
    zip(
        "Pisces Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius".split(),
        "דגים טלה שור תאומים סרטן אריה בתולה מאזנים עקרב קשת".split(),
    )
)
FINALS = str.maketrans("ךםןףץ", "כמנפצ")


def key_for(source, target):
    if len(source) != len(target):
        return None
    key = dict(zip(source, target))
    return (
        key
        if len(key) == len(set(target))
        and all(key[h] == v for h, v in zip(source, target))
        else None
    )


def merge(first, second):
    if any(h in first and first[h] != v for h, v in second.items()):
        return None
    joined = first | second
    return joined if len(set(joined.values())) == len(joined) else None


def maximum(pools):
    """Enumerate all subsets with one locus per sign, preserving a single injective key."""
    current = [({}, ())]
    for sign, choices in pools.items():
        additions = []
        for old_key, old_loci in current:
            for locus, new_key in choices:
                joined = merge(old_key, new_key)
                if joined is not None:
                    additions.append((joined, (*old_loci, (sign, locus))))
        current.extend(additions)
    longest = max(len(sites) for _, sites in current)
    return [(key, sites) for key, sites in current if len(sites) == longest]


def sweep(labels, direction):
    pools, matches = {}, []
    for sign, source in NAMES.items():
        word = source.translate(FINALS)
        if direction == "reverse":
            word = word[::-1]
        for panel_sign, loci in labels.items():
            hits = []
            for loc, spelling, target in loci:
                key = key_for(word, target)
                if key is not None:
                    hits.append((loc, key))
                    matches.append((sign, panel_sign, loc, spelling))
            if panel_sign == sign:
                pools[sign] = hits
    return pools, matches


def controls():
    assert key_for("abba", tuple("xyyx")) and key_for("abba", tuple("xyxx")) is None
    assert (
        merge({"a": "o"}, {"b": "o"}) is None and merge({"a": "o"}, {"a": "y"}) is None
    )
    alphabet = sorted(set("".join(NAMES.values()).translate(FINALS)))
    plaintext = {h: f"glyph{i}" for i, h in enumerate(alphabet)}
    scores = {}
    for direction in ("forward", "reverse"):
        labels = {}
        for sign, spelling in NAMES.items():
            symbols = [plaintext[h] for h in spelling.translate(FINALS)]
            if direction == "reverse":
                symbols.reverse()
            labels[sign] = [(sign, "", symbols)]
        pools, _ = sweep(labels, direction)
        best = maximum(pools)
        assert best == [(plaintext, tuple((s, s) for s in NAMES))]
        scores[direction] = len(best[0][1])
    return scores


def write(path, records):
    with path.open("w", encoding="utf-8", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE)
    output = parser.parse_args().output
    output.mkdir(parents=True, exist_ok=True)
    checked = controls()
    allcounts, allhits, joint, summary = [], [], [], []
    for edition, filename in ivtff.EDITIONS.items():
        rows, _, _ = extract(ivtff.read_bytes(filename), filename)
        figures = [r for r in rows if not (r["panel"] == "f70v2" and r["group"] == 3)]
        assert len(figures) == 298
        for parsing, direction in itertools.product(
            ("grouped", "constituent"), ("forward", "reverse")
        ):
            header = dict(edition=edition, parsing=parsing, direction=direction)
            labels = defaultdict(list)
            for row in figures:
                spelling = row["joined_label"]
                if spelling:
                    target = (
                        ivtff.UNIT.findall(spelling)
                        if parsing == "grouped"
                        else list(spelling)
                    )
                    labels[row["sign"]].append(
                        (f"{row['panel']}.{row['locus']}", spelling, target)
                    )
            pools, matches = sweep(labels, direction)
            for s, name in NAMES.items():
                allcounts.append(
                    dict(
                        **header,
                        sign=s,
                        hebrew=name,
                        eligible_loci=len(labels[s]),
                        matching_loci=len(pools[s]),
                        addresses=" | ".join(loc for loc, _ in pools[s]),
                    )
                )
            for name_sign, diagram_sign, addr, spelling in matches:
                allhits.append(
                    dict(
                        **header,
                        name_sign=name_sign,
                        diagram_sign=diagram_sign,
                        address=addr,
                        candidate=spelling,
                    )
                )
            best = maximum(pools)
            for key, sites in best:
                joint.append(
                    dict(
                        **header,
                        signs=len(sites),
                        sites=" | ".join(s + " " + loc for s, loc in sites),
                        partial_key=" | ".join(f"{h}={key[h]}" for h in sorted(key)),
                    )
                )
            positives = {(s, t) for s, t, _, _ in matches}
            summary.append(
                dict(
                    **header,
                    total_loci=len(figures),
                    eligible_loci=sum(map(len, labels.values())),
                    correct_sign_sets=sum(s == t for s, t in positives),
                    wrong_sign_sets=sum(s != t for s, t in positives),
                    max_joint_signs=len(best[0][1]),
                    maximizing_locus_sets=len(best),
                    synthetic_positive=checked[direction],
                )
            )
    for name, data in (
        ("summary", summary),
        ("counts", allcounts),
        ("matches", allhits),
        ("joint", joint),
    ):
        write(output / (name + ".csv"), data)


if __name__ == "__main__":
    main()
