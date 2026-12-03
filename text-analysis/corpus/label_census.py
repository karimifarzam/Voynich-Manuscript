"""Measure how much text consists of captions or of spellings confined to one panel."""
import argparse
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "text-analysis"))
from lexicon.index import group_joined, ivtff


def census(edition, joined):
    counters = defaultdict(Counter)
    panel_words = defaultdict(set)
    loci = defaultdict(set)
    for page in ivtff.load(edition):
        for line in page.loci:
            roles = ["all"]
            if line.kind.startswith("L"):
                roles.append("labels")
            if line.kind == "Lf":
                roles.append("plant_fragment_labels")
            if line.kind.startswith("P"):
                roles.append("paragraphs")
                if page.section == "herbal":
                    roles.append("herbal_paragraphs")
            for role in roles:
                loci[role].add(line.ident)
            groups = group_joined(line.tokens) if joined else ((token,) for token in line.tokens)
            for group in groups:
                if all(token.clean for token in group):
                    word = "".join(token.text for token in group)
                    panel_words[word].add(page.name)
                    for role in roles:
                        counters[role][word] += 1

    whole = counters["all"]
    paragraphs = counters["paragraphs"]
    for role in ("all", "labels", "plant_fragment_labels", "paragraphs", "herbal_paragraphs"):
        words = counters[role]
        confined = {w for w in words if len(panel_words[w]) == 1}
        yield dict(edition=edition, doubtful_spaces="join" if joined else "split", subset=role,
                   loci_including_unclear=len(loci[role]), clean_tokens=words.total(),
                   distinct_types=len(words), singletons_in_subset=sum(n == 1 for n in words.values()),
                   global_singletons_in_subset=sum(whole[w] == 1 for w in words),
                   types_on_one_panel_globally=len(confined),
                   tokens_on_one_panel_globally=sum(words[w] for w in confined),
                   types_in_paragraphs=len(words.keys() & paragraphs.keys()),
                   tokens_with_spelling_in_paragraphs=sum(n for w, n in words.items() if w in paragraphs))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parent)
    target = parser.parse_args().output
    target.mkdir(parents=True, exist_ok=True)
    rows = [row for edition, joined in (("ZL", False), ("IT", False), ("ZL", True))
            for row in census(edition, joined)]
    with (target / "label-census.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
