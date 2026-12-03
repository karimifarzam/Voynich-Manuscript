"""Are two-sign endings shared by neighboring zodiac figure labels inside a drawn band?"""

import argparse
import csv
import random
import statistics
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "text-analysis"))
from boundaries import ivtff

DRAWS = 9999
SEED = 20261201
HEADINGS = {
    "nymph labels, outer ring": "outer",
    "inner ring": "inner",
    "nymph labels, inner ring": "inner",
    "top row of nymphs": "top",
    "nymph labels, second ring": "middle",
    "outer band of labels": "outer",
    "middle band of labels": "middle",
    "inner band of labels": "inner",
    "top four nymphs with labels": "top",
    "outer full circle of labels": "outer",
    "inner full circle of labels": "inner",
    "central star": "central star",
}


def layout():
    """Map the source's named rings and the commented Gemini blank before its next entry."""
    bands = defaultdict(list)
    active = None
    for line in ivtff.read_bytes(ivtff.EDITIONS["ZL"]).splitlines():
        if ivtff.PAGE.match(line):
            active = None
        if line.startswith("#"):
            heading = line.removeprefix("#").strip().lower().rstrip(":")
            if heading in HEADINGS:
                active = HEADINGS[heading]
            if heading.startswith("there is a nymph without a name here"):
                assert active == "middle"
                bands[("f72r2", active)].append(None)
        match = ivtff.LOCUS.match(line)
        if match and match[4] == "Lz":
            assert active
            bands[match[1], active].append(f"{match[1]}.{match[2]}")
    assert bands.pop(("f70v2", "central star")) == ["f70v2.33"]
    assert sum(len(b) for b in bands.values()) == 299
    return bands


@dataclass(frozen=True)
class Reading:
    label: str
    suffix: tuple
    length_bin: int


def readings(edition, joined):
    result = {}
    for page in ivtff.load(edition):
        for line in page.loci:
            if line.kind != "Lz":
                continue
            locus = f"{page.name}.{line.number}"
            result[locus] = None
            if not line.tokens or any(not t.clean for t in line.tokens):
                continue
            words = []
            for token in line.tokens:
                if joined and token.sep == ",":
                    words[-1] += token.text
                else:
                    words.append(token.text)
            units = ivtff.UNIT.findall(words[-1])
            if len(units) >= 2:
                result[locus] = Reading(" ".join(words), tuple(units[-2:]),
                                        0 if len(units) <= 3 else 1 if len(units) <= 5 else 2)
    return result


def match(left, right):
    return left.label != right.label and left.suffix == right.suffix


def write(path, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)


def analyze(edition, joined, bands):
    mode = edition + (" joined" if joined else " split")
    rec = readings(edition, joined)
    assert {l for band in bands.values() for l in band if l} | {"f70v2.33"} == rec.keys()
    values, edges, pools = [], [], []
    singles, pairs = defaultdict(list), defaultdict(list)
    bandrows, detail = [], []
    for (face, band), loci in bands.items():
        base = len(values)
        local = [rec[l] if l else None for l in loci]
        values.extend(local)
        pools_by_length = defaultdict(list)
        for i, value in enumerate(local):
            if value:
                pools_by_length[value.length_bin].append(base + i)
                singles[value.label].append((face, band, loci[i]))
        pools.extend(pool for pool in pools_by_length.values() if len(pool) > 1)
        eligible = hits = 0
        for i, (left, right) in enumerate(zip(local, local[1:])):
            if left is None or right is None:
                continue
            eligible += 1
            hits += int(match(left, right))
            edges.append((base+i, base+i+1))
            pairs[left.label, right.label].append((face, band, loci[i] + " / " + loci[i+1]))
            detail.append(dict(mode=mode, face=face, band=band, left=loci[i], right=loci[i+1],
                               left_reading=left.label, right_reading=right.label,
                               left_suffix=" ".join(left.suffix), right_suffix=" ".join(right.suffix),
                               same_complete_label=int(left.label==right.label), distinct_same_suffix=int(match(left,right))))
        bandrows.append(dict(mode=mode, face=face, band=band, first_locus=loci[0], last_locus=loci[-1],
                             figure_positions=len(loci), inscribed_labels=sum(bool(l) for l in loci),
                             eligible_labels=sum(bool(v) for v in local), eligible_pairs=eligible,
                             distinct_label_suffix_matches=hits))

    def total(vals):
        return sum(match(vals[a], vals[b]) for a, b in edges)

    def arrange(vals, idx, order):
        for pos, value in zip(idx, order):
            vals[pos] = value

    observed = total(values)
    shuffled = values.copy()
    sorted_fixture = values.copy()
    grouped = [(idx, [values[i] for i in idx]) for idx in pools]
    for idx, group in grouped:
        arrange(sorted_fixture, idx, sorted(group, key=lambda v: (v.suffix, v.label)))
    fixture = total(sorted_fixture)
    rng = random.Random(SEED)
    null = []
    for _ in range(DRAWS):
        for idx, group in grouped:
            rng.shuffle(group)
            arrange(shuffled, idx, group)
        null.append(total(shuffled))
    null.sort()
    def p(value):
        return round((1+sum(s >= value for s in null))/(DRAWS+1), 4)

    repeated = []
    for kind, inventory in (("one label", singles), ("neighbor pair", pairs)):
        for key, addresses in sorted(inventory.items()):
            distinct_bands = len({(f,b) for f,b,_ in addresses})
            if distinct_bands < 2:
                continue
            repeated.append(dict(mode=mode, unit=kind, reading=key if kind=="one label" else " / ".join(key),
                                 bands=distinct_bands, occurrences=len(addresses),
                                 loci=" | ".join(a for _,_,a in addresses)))
    summary = dict(
        mode=mode, panels=len({f for f,_ in bands}), drawn_groups=len(bands),
        transcribed_figure_labels=sum(l is not None for loci in bands.values() for l in loci),
        explicit_blank_figures=1, excluded_central_star_loci=1,
        eligible_figure_labels=sum(v is not None for v in values),
        eligible_neighbor_pairs=len(edges), distinct_label_suffix_matches=observed,
        null_mean=round(statistics.mean(null), 3), null_central_95_low=null[249],
        null_central_95_high=null[9749], excess_p=p(observed),
        sorted_fixture_hits=fixture, fixture_excess_p=p(fixture),
        observed_complete_label_types=len(singles), types_multiple_groups=sum(r["unit"]=="one label" for r in repeated),
        observed_ordered_pair_types=len(pairs), pair_types_multiple_groups=sum(r["unit"]=="neighbor pair" for r in repeated),
        draws=DRAWS, seed=SEED)
    return summary, bandrows, detail, repeated


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE)
    output = parser.parse_args().output
    output.mkdir(exist_ok=True, parents=True)
    bands = layout()
    summaries, groups, edges, repeated = [], [], [], []
    for edition, joined in (("IT",False),("ZL",False),("ZL",True)):
        s, b, e, r = analyze(edition, joined, bands)
        summaries.append(s)
        groups.extend(b)
        edges.extend(e)
        repeated.extend(r)
    for name,rows in (("summary.csv",summaries),("groups.csv",groups),("neighbors.csv",edges),
                      ("shared.csv",repeated)):
        write(output / name, rows)


if __name__ == "__main__":
    main()
