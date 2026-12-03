"""Measure how a documented alternating-letter rule responds to editorial word spacing."""
import argparse
import csv
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "text-analysis"))
from boundaries import ivtff


def read_words(edition, join_uncertain):
    lines = {}
    for page in ivtff.load(edition):
        for line in page.loci:
            if line.kind not in {"P0", "P1"} or not line.tokens:
                continue
            if any(not token.clean or token.sep == "-" for token in line.tokens):
                continue
            words = []
            for token in line.tokens:
                if join_uncertain and token.sep == "," and words:
                    words[-1] += token.text
                else:
                    words.append(token.text)
            lines[(line.ident, line.kind)] = [ivtff.UNIT.findall(word) for word in words]
    return lines


def extraction(words, first_selected_word):
    positions = []
    sequence = []
    offset = 0
    for index, word in enumerate(words):
        if index % 2 == first_selected_word:
            positions.extend(range(offset + 1, offset + len(word), 2))
            sequence.extend(word[1::2])
        offset += len(word)
    return tuple(positions), tuple(sequence)


def check_controls():
    historic = "padiel aporsy mesarpon omeuas peludyn malpreaxo".split()
    assert "".join(extraction(historic, 1)[1]) == "prymusapex"
    assert extraction(["aa", "bcde", "ff"], 1)[1] == ("c", "e")
    assert extraction(["aa", "bc", "de", "ff"], 1)[1] == ("c", "f")


def compare(left, right, phase):
    counts = Counter()
    examples = []
    for key, left_words in left.items():
        if key not in right:
            continue
        right_words = right[key]
        signs = [sign for word in left_words for sign in word]
        if len(signs) < 6 or signs != [sign for word in right_words for sign in word]:
            continue
        counts["eligible"] += 1
        if left_words == right_words:
            continue
        counts["different_boundaries"] += 1
        left_pos, left_stream = extraction(left_words, phase)
        right_pos, right_stream = extraction(right_words, phase)
        counts["different_positions"] += left_pos != right_pos
        counts["different_streams"] += left_stream != right_stream
        examples.append({
            "locus": key[0], "kind": key[1],
            "ZL_words": " ".join("".join(word) for word in left_words),
            "IT_words": " ".join("".join(word) for word in right_words),
            "ZL_positions_1based": " ".join(str(i+1) for i in left_pos),
            "IT_positions_1based": " ".join(str(i+1) for i in right_pos),
            "ZL_extraction_grouped_EVA": " ".join(left_stream),
            "IT_extraction_grouped_EVA": " ".join(right_stream),
        })
    return counts, examples


def save(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE)
    out = parser.parse_args().output
    out.mkdir(parents=True, exist_ok=True)
    check_controls()
    right = read_words("IT", False)
    summary, examples = [], []
    for join in (False, True):
        left = read_words("ZL", join)
        for phase in (1, 0):
            config = {"ZL_doubtful": "joined" if join else "split", "starting_word": phase + 1}
            counts, records = compare(left, right, phase)
            summary.append({**config, **counts})
            examples.extend({**config, **record} for record in records)
    save(out / "summary.csv", summary)
    save(out / "changed-boundaries.csv", examples)


if __name__ == "__main__":
    main()
