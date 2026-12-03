"""Does the earlier label lookup fail only because labels drop the initial q?

The corpus study looked up each plant-fragment label verbatim in the paragraphs of its
own panel and found 13 hits where 12 were expected. Labels almost never begin with q,
while the same spelling in running text often does (okeey, qokeey). A verbatim lookup
would miss such pairs. This program repeats the test after removing an initial q
before o from every word, using the same shuffle of paragraph vocabularies among the
panels of one leaf.

Run from the repository root:
    python text-analysis/boundaries/labels_revisited.py --output build/labels
"""
import argparse
import itertools
import sys
from collections import Counter, defaultdict
from pathlib import Path

from common import write_csv

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "corpus"))
from analyze import SOURCES, parse, read_source  # noqa: E402


def without_q(word):
    return word[1:] if word.startswith("qo") else word


def lookup(pages, edition, matching):
    change = without_q if matching == "initial q ignored" else (lambda w: w)
    prose, labels = {}, {}
    by_leaf = defaultdict(list)
    for name, page in pages.items():
        if page["vars"]["I"] == "P" and page["fragment_labels"] and page["prose"]:
            prose[name] = Counter(change(w) for w in page["prose"].elements())
            labels[name] = [change(w) for w in page["fragment_labels"]]
            by_leaf[page["leaf"]].append(name)
    outcomes, observed, count = [0], 0, 0
    for panels in by_leaf.values():
        def hits(source, target):
            return sum(w in prose[target] for w in labels[source])
        scores = [sum(hits(s, t) for s, t in zip(panels, order)) for order in itertools.permutations(panels)]
        outcomes = [x + y for x in outcomes for y in scores]
        observed += sum(hits(p, p) for p in panels)
        count += sum(len(labels[p]) for p in panels)
    return {"edition": edition, "matching": matching, "panels": len(prose), "leaves": len(by_leaf),
            "labels": count, "found_on_own_panel": observed,
            "expected_after_shuffling": f"{sum(outcomes) / len(outcomes):.2f}",
            "arrangements": len(outcomes),
            "one_sided_exact_p": f"{sum(x >= observed for x in outcomes) / len(outcomes):.4f}"}


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--inputs", type=Path)
    parser.add_argument("--output", type=Path, default=Path(__file__).parent)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    rows = []
    for name in SOURCES:
        pages = parse(read_source(name, args.inputs))
        for matching in ("verbatim", "initial q ignored"):
            rows.append(lookup(pages, name.split("-")[0], matching))
    write_csv(args.output / "labels-without-q.csv", rows)
    for row in rows:
        print(row)


if __name__ == "__main__":
    main()
