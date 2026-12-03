"""Locate five of Hannig’s proposed readings in the original sign inventory and two EVA editions."""

import argparse
import csv
import hashlib
import re
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "text-analysis"))
from lexicon.index import connect

GC_DIGEST = "b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f"
# Spellings from the worked texts on printed pp. 20–21, 29 and 43.
TARGETS = (
    ("groaned", "fa19s", "fachys"),
    ("farmer", "9hae", "ykal"),
    ("times", "Akam", "ataiin"),
    ("Abolays or Abulafia?", "98ayai29", "ydaraishy"),
    ("Maimonides?", "81am", "dchaiin"),
)


def claston_matches(path, split):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != GC_DIGEST:
        raise ValueError("Expected the GC2a-n.txt revision of 25 June 2025")
    matches = defaultdict(list)
    targets = {gc for _, gc, _ in TARGETS}
    for line in raw.decode("ascii").splitlines():
        m = re.fullmatch(r"<(\w+\.\d+),[^>]+>\s*(.*)", line)
        if not m:
            continue
        locus, body = m.groups()
        body = re.sub(r"<[^>]*>", "", body)
        if not split:
            body = body.replace(",", "")
        for slot, word in enumerate(re.split(r"[.,-]", body), start=1):
            if word in targets:
                matches[word].append((locus, slot))
    return matches


def eva_matches(db, edition, split):
    if split:
        query = """SELECT locus, slot + 1 FROM occurrences
                   WHERE edition = ? AND clean = 1 AND word = ? ORDER BY edition_position"""
    else:
        query = """SELECT c.locus, c.first_slot + 1 FROM comma_joined c
                   JOIN lines l USING (edition,locus)
                   WHERE c.edition = ? AND c.clean = 1 AND c.word = ?
                   ORDER BY l.line_order, c.first_slot"""
    return {
        eva: [tuple(row) for row in db.execute(query, (edition, eva))]
        for _, _, eva in TARGETS
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gc", required=True, type=Path, help="Path to GC2a-n.txt")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    db = connect()
    with (
        (args.output / "matches.csv").open("w", newline="") as out,
        (args.output / "counts.csv").open("w", newline="") as totals,
    ):
        details, summary = (
            csv.writer(out, lineterminator="\n"),
            csv.writer(totals, lineterminator="\n"),
        )
        header = ["edition", "uncertain_spaces", "hannig_proposed", "exact_form"]
        details.writerow(header + ["locus", "slot_1_based"])
        summary.writerow(header + ["occurrences", "panels"])
        for edition in ("GC", "IT", "ZL"):
            for split in (True, False):
                if edition == "IT" and not split:
                    continue  # This edition does not mark doubtful word boundaries.
                matches = (
                    claston_matches(args.gc, split)
                    if edition == "GC"
                    else eva_matches(db, edition, split)
                )
                policy = (
                    ("split" if split else "join")
                    if edition != "IT"
                    else "as transcribed"
                )
                for gloss, gc, eva in TARGETS:
                    form = gc if edition == "GC" else eva
                    hits = matches[form]
                    key = [edition, policy, gloss, form]
                    summary.writerow(
                        key
                        + [len(hits), len({locus.split(".")[0] for locus, _ in hits})]
                    )
                    for locus, slot in hits:
                        details.writerow(key + [locus, slot])
    db.close()


if __name__ == "__main__":
    main()
