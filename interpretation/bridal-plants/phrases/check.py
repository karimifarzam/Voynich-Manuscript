"""Check two short Song of Songs quotations against prose in the bathing gathering and elsewhere."""
import argparse
import csv
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "interpretation/astromagia-ciphers/formula"))
from search import ivtff, locate, pattern, reverse, windows

FINAL_FORMS = str.maketrans("ךםןףץ", "כמנפצ")
SOURCES = {"Song 2:2": "כשושנה בין החוחים", "Song 4:15": "באר מים חיים"}
METRICS = ["eligible", "lengths", "within_word_patterns", "whole_phrase"]
HIT_FIELDS = ["edition", "spaces", "region", "units", "direction", "verse",
              "first_locus", "first_slot", "last_locus", "last_slot", "eva"]


def targets():
    tests = {}
    for verse, text in SOURCES.items():
        hebrew = text.translate(FINAL_FORMS).split()
        for reading, words in [("forward", hebrew), ("reverse", reverse(hebrew))]:
            tests[verse, reading] = (tuple(map(len, words)), [pattern([w]) for w in words], pattern(words))
    return tests


def verify():
    for verse, text in SOURCES.items():
        words = text.translate(FINAL_FORMS).split()
        letters = dict(zip(dict.fromkeys("".join(words)), "abcdefghijklmnopqrstuv"))
        encoded = ["".join(letters[l] for l in word) for word in words]
        for direction, source in [("forward", encoded), ("reverse", reverse(encoded))]:
            assert pattern(source) == targets()[verse, direction][2]
        assert pattern([*encoded[:-1], "z" * len(encoded[-1])]) != pattern(words)


def analyze(out):
    verify()
    with (ROOT / "interpretation/baths-text/dimperio/figure-13.csv").open() as stream:
        bathing = {row["folio"] for row in csv.DictReader(stream)}
    assert len(bathing) == 19
    tests = targets()
    result, hits = [], []
    for edition, joined in [("IT", False), ("ZL", False), ("ZL", True)]:
        counts = {(region, unit, *test): Counter() for region in ("bathing", "other")
                  for unit in ("grouped", "constituent") for test in tests}
        for page, rows, closed in locate(edition, joined, kinds=("P0", "P1", "Pb")):
            region = "bathing" if page in bathing else "other"
            for _, window in windows(rows, closed):
                literal = [w.text for w in window]
                for unit, words in [("grouped", [ivtff.UNIT.findall(w) for w in literal]),
                                    ("constituent", literal)]:
                    observed_lengths = tuple(map(len, words))
                    for (verse, direction), (lengths, shapes, full) in tests.items():
                        tally = counts[region, unit, verse, direction]
                        tally["eligible"] += 1
                        if observed_lengths != lengths:
                            continue
                        tally["lengths"] += 1
                        if [pattern([w]) for w in words] != shapes:
                            continue
                        tally["within_word_patterns"] += 1
                        if pattern(words) == full:
                            tally["whole_phrase"] += 1
                            hits.append([edition, "join" if joined else "split", region, unit, direction,
                                         verse, window[0].ident, window[0].slot, window[-1].ident,
                                         window[-1].slot, " ".join(literal)])
        for (region, unit, verse, direction), tally in counts.items():
            result.append([edition, "join" if joined else "split", region, unit, direction, verse,
                           *[tally[k] for k in METRICS]])
    out.mkdir(parents=True, exist_ok=True)
    for name, fields, rows in [("results.csv", HIT_FIELDS[:6] + METRICS, result),
                               ("hits.csv", HIT_FIELDS, hits)]:
        with (out / name).open("w", newline="", encoding="utf-8") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(fields)
            writer.writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE)
    analyze(parser.parse_args().output)
