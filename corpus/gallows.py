"""Recount the post-gallows ch observation published by Nick Pelling on 29 Nov 2026.

Run: python gallows.py --output .
For offline use, supply --inputs DIRECTORY containing the same two byte-checked
IVTFF transcriptions used by analyze.py. See README.txt for interpretation.
"""
import argparse
from collections import Counter
from pathlib import Path
import re

from analyze import LOCUS, PAGE, SOURCES, read_source, write_csv

PATTERNS = [prefix + "ch" for prefix in ("k", "t", "p", "f", "ckh", "cth", "cph", "cfh")]


def paragraph_lines(raw):
    quire = None
    for line in raw.splitlines():
        match = PAGE.match(line)
        if match:
            quire = dict(re.findall(r"\$(\w)=(\S)", match[2]))["Q"]
            continue
        match = LOCUS.match(line)
        if not match or match[3] == "!" or not match[4].startswith("P"):
            continue
        page, number, _, _, data = match.groups()
        data = re.sub(r"<[^>]*>", "", data.replace("<->", ".").replace("<~>", "."))
        # In this specific substring test, ordinary letters inside editorial
        # ligature braces are retained. Alternatives and extended signs are omitted.
        data = data.replace("{", "").replace("}", "")
        words = [w for w in re.split(r"[.,\s]+", data) if re.fullmatch(r"[a-z]+", w)]
        yield quire, page, number, words


def count(raw, edition, only_q20):
    counts = Counter()
    panels = set()
    tokens = 0
    n_loci = 0
    exceptions = []
    for quire, page, number, words in paragraph_lines(raw):
        if only_q20 and quire != "T":
            continue
        panels.add(page)
        n_loci += 1
        tokens += len(words)
        for word in words:
            for pattern in PATTERNS:
                n = word.count(pattern)
                counts[pattern] += n
                if n and pattern in PATTERNS[4:]:
                    exceptions.append(f"{page}.{number} {word}")
    return {"edition": edition, "subset": "Q20" if only_q20 else "all paragraph loci",
            "panels": len(panels), "loci": n_loci, "clean_tokens": tokens,
            **{p: counts[p] for p in PATTERNS},
            "pedestalled_examples": " | ".join(exceptions)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path)
    parser.add_argument("--output", type=Path, default=Path("results"))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    rows = []
    for source in SOURCES:
        raw = read_source(source, args.inputs)
        for q20_only in [True, False]:
            rows.append(count(raw, source, q20_only))
    write_csv(args.output / "gallows-counts.csv", rows)


if __name__ == "__main__":
    main()
