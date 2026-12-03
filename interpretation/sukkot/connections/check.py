"""Compare exact label reuse between each zodiac sign, plant fragments and bath figures."""
import argparse
import csv
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "text-analysis/boundaries"))
sys.path.insert(0, str(ROOT / "text-analysis/patterns" / "zodiac"))
from ivtff import load
from compare_wheels import SIGNS


def captions(edition):
    labels = {}
    for page in load(edition):
        for line in page.loci:
            if len(line.tokens) != 1 or not line.tokens[0].clean:
                continue
            if line.kind == "Lz" and page.name in SIGNS:
                role = SIGNS[page.name]
            elif line.kind == "Lf":
                role = "plant"
            elif line.kind == "Ln" and page.quire == "M" and 75 <= int(page.leaf) <= 84:
                role = "figure"
            else:
                continue
            labels[line.ident] = (role, line.tokens[0].text)
    return labels


def compare(reading, labels):
    index = defaultdict(lambda: defaultdict(list))
    for locus, (role, word) in labels.items():
        index[role][word].append(locus)
    counts, matches, rates = [], [], {}
    for sign in dict.fromkeys(SIGNS.values()):
        words = index[sign]
        overlap = words.keys() & index["plant"].keys()
        triple = overlap & index["figure"].keys()
        rates[sign] = Fraction(len(overlap), len(words))
        counts.append(dict(reading=reading, sign=sign, locations=sum(map(len, words.values())),
                           distinct=len(words), also_plant=len(overlap), also_plant_and_bather=len(triple),
                           percent=round(100 * float(rates[sign]), 2)))
        for word in sorted(overlap):
            matches.append(dict(reading=reading, sign=sign, eva=word, zodiac=" ".join(words[word]),
                                plant=" ".join(index["plant"][word]), bather=" ".join(index["figure"].get(word, []))))
    for row in counts:
        row["rank_by_plant_share"] = 1 + sum(rate > rates[row["sign"]] for rate in rates.values())
    inventory = [dict(reading=reading, role=role, distinct=len(words),
                      locations=sum(map(len, words.values()))) for role, words in index.items()]
    return counts, matches, inventory


def water_labels():
    """Follow-up after the visual survey identified f83r. Keep each source spelling."""
    rows = []
    for edition in ("ZL", "IT"):
        pages = load(edition)
        plants = defaultdict(list)
        occurrences = defaultdict(list)
        water = {}
        for page in pages:
            for line in page.loci:
                for token in line.tokens:
                    if token.clean:
                        occurrences[token.text].append(line.ident)
                if len(line.tokens) != 1 or not line.tokens[0].clean:
                    continue
                word = line.tokens[0].text
                if line.kind == "Lf":
                    plants[word].append(line.ident)
                if page.name == "f83r" and line.kind == "Lt":
                    water[line.ident] = word
        for locus, word in water.items():
            rows.append(dict(edition=edition, diagram_locus=locus, eva=word,
                             whole_plant_labels=" ".join(plants[word]),
                             clean_corpus_occurrences=len(occurrences[word]),
                             other_loci=" ".join(loc for loc in occurrences[word] if loc != locus)))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE)
    out = parser.parse_args().output
    out.mkdir(parents=True, exist_ok=True)
    zl, it = captions("ZL"), captions("IT")
    both = {locus: item for locus, item in zl.items() if it.get(locus) == item}
    tables = defaultdict(list)
    for name, labels in [("agreed", both), ("ZL", zl), ("IT", it)]:
        for filename, rows in zip(("scores.csv", "matches.csv", "inventory.csv"), compare(name, labels)):
            tables[filename].extend(rows)
    tables["water-labels.csv"] = water_labels()
    for filename, rows in tables.items():
        with (out / filename).open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=rows[0].keys(), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    main()
