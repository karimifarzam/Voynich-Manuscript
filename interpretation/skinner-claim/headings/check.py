"""Compare illustrated plant-fragment captions with consecutive paragraph openings."""

import argparse
import csv
import sys
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "text-analysis"))
from boundaries import ivtff


@dataclass(frozen=True)
class Entry:
    locus: str
    words: tuple


def read_words(tokens, join):
    """None preserves an uncertain word's slot. A drawing gap ends the usable span."""
    words = []
    for token in tokens:
        if token.sep == "-":
            words.append(None)
            break
        word = token.text if token.clean else None
        if join and token.sep == "," and words:
            words[-1] = words[-1] + word if words[-1] and word else None
        else:
            words.append(word)
        if token.para_end:
            break
    return tuple(words)


def registers(edition, join):
    labels, targets = {}, {"pharmaceutical": {}, "quire 20": {}}
    for page in ivtff.load(edition):
        if page.section == "pharmaceutical":
            labels[page.name] = [
                Entry(l.ident, read_words(l.tokens, join))
                for l in page.loci
                if l.kind == "Lf"
            ]
            area = "pharmaceutical"
        elif page.quire == "T":
            area = "quire 20"
        else:
            continue
        headings = []
        for line in page.loci:
            if line.kind not in ("P0", "P1"):
                continue
            starts = [t.index for t in line.tokens if t.para_start]
            for start, stop in zip(starts, starts[1:] + [len(line.tokens)]):
                headings.append(
                    Entry(
                        f"{line.ident}#{start}",
                        read_words(line.tokens[start:stop], join),
                    )
                )
        if headings:
            targets[area][page.name] = headings
    return labels, targets


def fits(label, heading):
    words = label.words
    return bool(words) and None not in words and words == heading.words[: len(words)]


def find(labels, targets):
    """Start at every matching pair and extend without skipping a slot on either side."""
    hits = []
    for source in labels.values():
        for headings in targets.values():
            for i, label in enumerate(source):
                for j, heading in enumerate(headings):
                    if not fits(label, heading):
                        continue
                    for step in (-1, 1):
                        n = 1
                        while (
                            0 <= i + n * step < len(source)
                            and j + n < len(headings)
                            and fits(source[i + n * step], headings[j + n])
                        ):
                            n += 1
                        hits.append(
                            (
                                step,
                                n,
                                source[i].locus,
                                source[i + (n - 1) * step].locus,
                                heading.locus,
                                headings[j + n - 1].locus,
                                " ".join(label.words),
                            )
                        )
    return hits


def check_reference():
    # The BnF curator has identified the caption and prose spellings across languages.
    # Feed the five catalogued identities in each physical order, preserving name boundaries.
    with (HERE / "paris.csv").open(encoding="utf8", newline="") as f:
        rows = list(csv.DictReader(f))
    source = [
        Entry(row["illustration_folio"], tuple(row["catalogue_caption"].split()))
        for row in rows
    ]
    targets = [
        Entry(
            "68r." + row["heading_position_f68r"],
            tuple(row["catalogue_caption"].split()) + ("...",),
        )
        for row in sorted(rows, key=lambda r: int(r["heading_position_f68r"]))
    ]
    assert len(rows) == 5 and len(set(r["hebrew_heading"] for r in rows)) == 5
    hits = find({"source": source}, {"target": targets})
    assert max(h[1] for h in hits) == 5
    assert [h[:6] for h in hits if h[1] == 5] == [
        (-1, 5, "30r", "28r", "68r.1", "68r.5")
    ]
    assert not fits(Entry("a", (None,)), Entry("b", (None,)))
    assert not fits(Entry("a", ("plant", "name")), Entry("b", ("plant", "other")))


def write_csv(path, header, rows):
    with path.open("w", encoding="utf8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def run(output):
    check_reference()
    counts, example_rows = [], []
    for edition, join in (("ZL", False), ("ZL", True), ("IT", False)):
        labels, targets = registers(edition, join)
        valid = [
            l
            for panel in labels.values()
            for l in panel
            if l.words and None not in l.words
        ]
        for area, headings in targets.items():
            hits = find(labels, headings)
            view = (edition, "joined" if join else "split", area)
            length = max((h[1] for h in hits), default=0)
            pairs = {(h[2], h[4]) for h in hits}
            counts.append(
                (
                    *view,
                    sum(map(len, labels.values())),
                    len(valid),
                    sum(map(len, headings.values())),
                    len(pairs),
                    sum(h[1] >= 2 for h in hits),
                    length,
                )
            )
            # The direction of a singleton is immaterial.
            example_rows.extend([(*view, *h) for h in hits if h[1] > 1 or h[0] == 1])
    write_csv(
        output / "counts.csv",
        (
            "edition",
            "uncertain_gaps",
            "entry_area",
            "all_labels",
            "clean_labels",
            "entry_starts",
            "matching_label_start_pairs",
            "runs_of_at_least_two",
            "max_run",
        ),
        counts,
    )
    write_csv(
        output / "matches.csv",
        (
            "edition",
            "uncertain_gaps",
            "entry_area",
            "direction_in_labels",
            "length",
            "first_label",
            "last_label",
            "first_entry",
            "last_entry",
            "first_label_text",
        ),
        example_rows,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    run(args.output)
