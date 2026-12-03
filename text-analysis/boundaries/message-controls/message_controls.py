"""Offline perturbation and edge analysis of the pinned Voynichizer test book."""
import argparse
from collections import Counter, defaultdict
import hashlib
from pathlib import Path
import random
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "text-analysis/boundaries"))
from common import edge_rows, write_csv
from ivtff import first_unit, last_unit, load
from published_generator import DIGEST, FIXTURE, LINE, summarize

ORIGINAL = "original"
WITHIN = "within page"
TWO = "two words across pages"
ALL = "all words across pages"
SEEDS = (20261201, 20261202, 20261203)
PLAINTEXT_SHA = "95dbacc866c2fe2643c9ccd7405030ea49051823f0cdd2c40cd1fca58960d7e6"
COMMIT = "4b1383c4320e7448e98f0d106bce4163374c4d7f"


def digest(data):
    return hashlib.sha256(data).hexdigest()


class Fixture:
    def __init__(self):
        data = FIXTURE.read_bytes()
        if digest(data) != DIGEST:
            raise ValueError("Unexpected source fixture")
        self.lines = data.decode("utf-8").splitlines()
        self.layout = []
        self.pages = defaultdict(list)
        self.words = []
        for line_index, line in enumerate(self.lines):
            if line.startswith("#") or not line:
                continue
            match = LINE.fullmatch(line)
            if not match:
                raise ValueError(f"Invalid line {line_index+1}")
            mark, page, number, content = match.groups()
            split = content.split(".")
            begin, end = len(self.words), len(self.words)+len(split)
            self.words.extend(split)
            self.pages[page].extend(range(begin, end))
            self.layout.append((line_index, mark, page, number, begin, end))
        if self.serialize(self.words) != data:
            raise ValueError("Source line serialization changed")

    def serialize(self, words):
        lines = self.lines.copy()
        for i, mark, page, number, begin, end in self.layout:
            lines[i] = f"{mark}<{page}.{number}> " + ".".join(words[begin:end])
        return ("\n".join(lines)+"\n").encode("utf-8")

    def interventions(self):
        yield ORIGINAL, "", self.words
        for seed in SEEDS:
            for method in (WITHIN, TWO, ALL):
                rng = random.Random(seed)
                words = self.words.copy()
                if method == WITHIN:
                    for slots in self.pages.values():
                        mixed = [words[i] for i in slots]
                        rng.shuffle(mixed)
                        for i, value in zip(slots, mixed):
                            words[i] = value
                elif method == TWO:
                    page_for = {i:k for k,v in self.pages.items() for i in v}
                    while True:
                        a, b = rng.sample(range(len(words)), 2)
                        if page_for[a] != page_for[b] and words[a] != words[b]:
                            words[a], words[b] = words[b], words[a]
                            break
                else:
                    rng.shuffle(words)
                yield method, seed, words

    def edges(self, words):
        rows, previous = [], None
        for _, mark, page, _, a, b in self.layout:
            if previous == page and not mark:
                rows.append(("line", last_unit(words[a-1]), first_unit(words[a]), page))
            for i in range(a+1, b):
                rows.append(("within", last_unit(words[i-1]), first_unit(words[i]), page))
            previous = page
        return rows

    def fingerprint(self, method, seed, words):
        assert Counter(words) == Counter(self.words)
        differences = []
        for slots in self.pages.values():
            new = Counter(words[i] for i in slots)
            old = Counter(self.words[i] for i in slots)
            differences.append((old-new).total())
        changed = sum(a != b for a,b in zip(self.words, words))
        altered_pages = sum(d > 0 for d in differences)
        if method in (ORIGINAL, WITHIN):
            assert not altered_pages
        elif method == TWO:
            assert changed == 2 and altered_pages == 2
        return dict(intervention=method, seed=seed, input_sha256=digest(self.serialize(words)),
                    whole_book_pages=len(self.pages), lines=len(self.layout), word_tokens=len(words),
                    changed_token_slots=changed, changed_page_histograms=altered_pages,
                    per_page_multiset_turnover_tokens=sum(differences))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    book = Fixture()
    panels = set(book.pages)
    for edition in ("ZL","IT"):
        panels &= {r[3] for r in edge_rows(load(edition)) if r[0] in ("clear","narrow","gap","line")}
    measurements, changes = [], []
    for method, seed, words in book.interventions():
        changes.append(book.fingerprint(method, seed, words))
        for row in summarize("Voynichizer v21 fixture", book.edges(words), panels):
            measurements.append(dict(intervention=method, seed=seed, **row))
    args.output.mkdir(exist_ok=True, parents=True)
    write_csv(args.output/"message-perturbations.csv", changes)
    write_csv(args.output/"message-edges.csv", measurements)


if __name__ == "__main__":
    main()
