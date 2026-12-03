"""Check two proposed readings and the four inner f57v labels against both editions."""
from collections import defaultdict
import csv
import gzip
from os.path import commonprefix
from pathlib import Path
from re import fullmatch, sub

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "text-analysis/lexicon" / "index-data"


def read_index(name):
    with gzip.open(DATA / (name + ".csv.gz"), "rt", encoding="utf-8", newline="") as handle:
        yield from csv.DictReader(handle)


def check_edition(edition):
    loci = [r for r in read_index("loci") if r["edition"] == edition]
    selected = {r["locus"]: sub(r"<![^>]*>", "", r["raw"]) for r in loci if r["folio"] in {"f57v", "f68r3"}}
    print(edition)
    assignments = defaultdict(set)
    for locus, values in [("f68r3.11", list("taura")), ("f57v.1", ["th", "o", "u", "r", "a", "l"])]:
        written = selected[locus]
        print(f"  {locus} {written}  {'/'.join(values)}")
        for sign, value in zip(written, values, strict=True):
            assignments[sign].add(value)
    for sign, values in sorted(assignments.items()):
        if len(values) > 1:
            print(f"  conflicting assignments for {sign}: {', '.join(sorted(values))}")

    # A bracketed alternative in ZL f57v.6 is inside the last position.
    # The other three labels already disagree on their last character.
    labels = [selected[f"f57v.{i}"] for i in range(6, 10)]
    print("  inner L0 labels:", ", ".join(labels))
    print("  common prefix:", commonprefix(labels) or "(none)")
    print("  common suffix:", commonprefix([s[::-1] for s in labels])[::-1] or "(none)")
    print("  radial texts:", ", ".join(selected[f"f57v.{i}"] for i in range(10, 14)))

    # Compare the narrower L0 class and the broader label register. Requiring
    # five EVA characters excludes isolated letters. Filter each folio before
    # forming overlapping windows, so neighboring retained labels can skip loci.
    for kind in ["L0", "all labels"]:
        pages = defaultdict(list)
        for r in loci:
            if r["folio"] == "f57v" or r["register"] != "label":
                continue
            if kind == "L0" and r["kind"] != "L0":
                continue
            word = sub(r"<![^>]*>", "", r["raw"])
            if fullmatch("[a-z]{5,}", word):
                pages[r["folio"]].append(word)
        baseline = [word for words in pages.values() for word in words]
        windows = [words[i:i + 4] for words in pages.values() for i in range(len(words) - 3)]
        starts_o = sum(word.startswith("o") for word in baseline)
        groups_o = sum(all(word.startswith("o") for word in group) for group in windows)
        print(f"  {kind}, elsewhere, starting o: {starts_o}/{len(baseline)}")
        print(f"  {kind}, four-label windows all starting o: {groups_o}/{len(windows)}")

    for word in sorted({"doaro", "dairol", "dairal"}):
        hits = [r["folio"] for r in read_index("word-pages") if r["edition"] == edition and r["word"] == word]
        print(f"  {word} occurs on {', '.join(hits)}")


if __name__ == "__main__":
    for edition in ["IT", "ZL"]:
        check_edition(edition)
