"""Index recurring neighbor sequences and test their predicted direction on odd quires."""

import argparse
from collections import Counter, defaultdict
import csv
import gzip
import io
import itertools
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "boundaries"))
import common
import ivtff


def records(pages):
    inventory = Counter()
    counts = [defaultdict(Counter), defaultdict(Counter)]
    train_panels = defaultdict(set)
    position_total, position_n = Counter(), Counter()
    held = []
    for page in pages:
        quire = ord(page.quire) - 64 if len(page.quire) == 1 else None
        for line in page.loci:
            tokens = line.tokens
            for a, b in zip(tokens, tokens[1:]):
                if a.clean and b.clean and b.sep in (".", ","):
                    inventory[a.text, b.text, b.sep] += 1
            if line.kind not in common.PARAGRAPH or quire is None:
                continue
            positions = set()
            for i in range(1, len(tokens) - 2):
                run = tokens[i - 1 : i + 3]
                if any(not t.clean for t in run) or any(t.sep != "." for t in run[1:]):
                    continue
                positions.update((i, i + 1))
                a, b = run[1].text, run[2].text
                if a == b:
                    continue
                key = tuple(sorted((a, b)))
                forward = (a, b) == key
                counts[quire % 2][key][forward] += 1
                if quire % 2:
                    held.append((key, forward, quire, page.name, line.ident, i))
                else:
                    train_panels[key].add(page.name)
            if quire % 2 == 0:
                for i in positions:
                    word = tokens[i].text
                    position_total[word] += i / (len(tokens) - 1)
                    position_n[word] += 1
    means = {w: position_total[w] / n for w, n in position_n.items()}
    return inventory, counts, train_panels, means, held


def credit(sign, forward):
    if abs(sign) < 1e-12:
        return 0.5
    return float((sign > 0) == forward)


def sign_p(values):
    total = sum(values)
    return sum(
        sum(x * s for x, s in zip(values, signs)) >= total - 1e-9
        for signs in itertools.product((-1, 1), repeat=len(values))
    ) / 2 ** len(values)


def evaluate(edition, inputs):
    inv, (train, test), panels, means, held = records(ivtff.load(edition, inputs))
    keys = [
        key
        for key, freq in train.items()
        if freq.total() >= 4 and len(panels[key]) >= 2
    ]
    keys.sort(
        key=lambda k: (-train[k].total(), -abs(train[k][True] - train[k][False]), k)
    )
    eligible = set(keys)
    examples, by_quire, by_pair, faces, quire_faces = (
        {},
        defaultdict(Counter),
        defaultdict(Counter),
        set(),
        defaultdict(set),
    )
    for key, forward, quire, face, locus, slot in held:
        if key not in eligible:
            continue
        dir_score = credit(train[key][True] - train[key][False], forward)
        pos_score = credit(means[key[1]] - means[key[0]], forward)
        examples.setdefault(key, (locus, slot, " ".join(key if forward else key[::-1])))
        for totals in (by_quire[quire], by_pair[key]):
            totals.update(
                dict(sites=1, pair_credit=dir_score, position_credit=pos_score)
            )
        faces.add(face)
        quire_faces[quire].add(face)
    pairs = []
    for rank, key in enumerate(keys, 1):
        fwd, rev = train[key][True], train[key][False]
        c = by_pair[key]
        loc, slot, example = examples.get(key, ("", "", ""))
        pairs.append(
            dict(
                edition=edition,
                training_rank=rank,
                word_a=key[0],
                word_b=key[1],
                training_ab=fwd,
                training_ba=rev,
                training_panels=len(panels[key]),
                predicted="ab" if fwd > rev else "ba" if rev > fwd else "tie",
                held_ab=test[key][True],
                held_ba=test[key][False],
                held_sites=c["sites"],
                pair_credit=c["pair_credit"],
                position_credit=c["position_credit"],
                first_held_locus=loc,
                first_held_slot=slot,
                first_held_sequence=example,
            )
        )
    qs = [
        dict(edition=edition, quire=q, panels=len(quire_faces[q]), **v)
        for q, v in sorted(by_quire.items())
    ]
    total = sum(by_quire.values(), Counter())
    n = total["sites"]
    assert n == sum(row["held_sites"] for row in pairs) == sum(v["sites"] for v in qs)
    summary = dict(
        edition=edition,
        training_eligible_types=len(keys),
        tested_types=len(examples),
        held_eligible_sites=n,
        held_candidate_sites=len(held),
        held_panels=len(faces),
        held_quires=len(qs),
        pair_accuracy=f"{total['pair_credit'] / n:.6f}",
        position_accuracy=f"{total['position_credit'] / n:.6f}",
        p_pair_vs_half=f"{sign_p([v['pair_credit'] - v['sites'] / 2 for v in qs]):.6f}",
        p_pair_vs_position=f"{sign_p([v['pair_credit'] - v['position_credit'] for v in qs]):.6f}",
    )
    return inv, pairs, qs, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, default=ivtff.DEFAULT_INPUTS)
    parser.add_argument("--output", type=Path, default=HERE)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    pair_rows, quire_rows, summaries = [], [], []
    with (
        (args.output / "observed-bigrams.csv.gz").open("wb") as raw,
        gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0) as zipped,
        io.TextIOWrapper(zipped, encoding="utf8", newline="") as text,
    ):
        out = csv.writer(text, lineterminator="\n")
        out.writerow(("edition", "left", "right", "separator", "count"))
        for ed in ("IT", "ZL"):
            inventory, pairs, quires, summary = evaluate(ed, args.inputs)
            for (left, right, sep), n in sorted(
                inventory.items(), key=lambda x: (-x[1], x[0])
            ):
                out.writerow((ed, left, right, sep, n))
            pair_rows.extend(pairs)
            quire_rows.extend(quires)
            summaries.append(summary)
    common.write_csv(args.output / "directions.csv", pair_rows)
    common.write_csv(args.output / "by-quire.csv", quire_rows)
    common.write_csv(args.output / "order-summary.csv", summaries)


if __name__ == "__main__":
    main()
