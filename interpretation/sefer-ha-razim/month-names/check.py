"""Compare one published Hebrew list with complete f67r2 captions under one shared key."""
import argparse
import csv
import itertools
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "text-analysis"))
from boundaries import ivtff


def extend_key(current, source, target):
    if len(source) != len(target):
        return None
    updated = dict(current)
    for left, right in zip(source, target):
        if left in updated:
            if updated[left] != right:
                return None
        elif right in updated.values():
            return None
        else:
            updated[left] = right
    return updated


def compatible_subsets(names, captions):
    # Adding an aligned pair can only constrain the key. Incompatible pairs
    # never become possible later in the same subset.
    states = [((), {})]
    for index, (name, caption) in enumerate(zip(names, captions)):
        added = []
        for indices, key in states:
            extended = extend_key(key, name, caption)
            if extended is not None:
                added.append((indices + (index,), extended))
        states += added
    return [indices for indices, _ in states]


def circular_run(indices, size):
    chosen = set(indices)
    longest = current = 0
    for index in range(size * 2):
        current = current + 1 if index % size in chosen else 0
        longest = max(longest, current)
    return min(size, longest)


def alignments(names, captions):
    for step, reverse_caption, offset in itertools.product((1, -1), (False, True), range(len(names))):
        aligned_names = [names[(offset + step * i) % len(names)] for i in range(len(names))]
        targets = [caption[::-1] if reverse_caption else caption for caption in captions]
        subsets = compatible_subsets(aligned_names, targets)
        best = max(subsets, key=len)
        yield {
            "first_name_position_in_traversal": offset + 1,
            "order_step": step,
            "reverse_caption": int(reverse_caption),
            "most_compatible": len(best),
            "example_loci": " ".join(str(52 + index) for index in best),
            "longest_circular_run": max(circular_run(indices, len(names)) for indices in subsets),
        }


def get_labels(edition, grouping):
    page = next(page for page in ivtff.load(edition) if page.name == "f67r2")
    loci = [locus for locus in page.loci if locus.kind == "Ls"]
    assert [locus.number for locus in loci] == list(range(52, 64))
    labels = []
    for locus in loci:
        assert all(token.clean for token in locus.tokens)
        if grouping == "grouped":
            labels.append([unit for token in locus.tokens for unit in token.units])
        else:
            labels.append(list("".join(token.text for token in locus.tokens)))
    return labels


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE / "results.csv")
    args = parser.parse_args()
    with (HERE / "names.csv").open(encoding="utf-8") as source:
        names = [row["transliteration"] for row in csv.DictReader(source)]
    assert len(names) == 12
    # Encode with disjoint, arbitrary sign IDs, rotate, then reverse every name.
    code = {char: index for index, char in enumerate(sorted(set("".join(names))))}
    fixture = [[code[char] for char in name[::-1]] for name in names[3:] + names[:3]]
    assert any(row["most_compatible"] == row["longest_circular_run"] == 12
               for row in alignments(names, fixture))
    assert extend_key({"X": "a"}, "YX", "aa") is None
    assert extend_key({"X": "a"}, "XY", "ba") is None
    orders = {"printed": names, "column_first_sensitivity": [names[i] for column in range(4)
                                                               for i in range(column, 12, 4)]}
    with args.output.open("w", newline="", encoding="utf-8") as stream:
        writer = None
        for edition, grouping in itertools.product(ivtff.EDITIONS, ("grouped", "individual")):
            labels = get_labels(edition, grouping)
            for order, sequence in orders.items():
                for score in alignments(sequence, labels):
                    row = {"edition": edition, "EVA_units": grouping, "name_order": order, **score}
                    if writer is None:
                        writer = csv.DictWriter(stream, fieldnames=row, lineterminator="\n")
                        writer.writeheader()
                    writer.writerow(row)


if __name__ == "__main__":
    main()
