"""Test whether leading EVA q in q+o pairs is exchangeable across matched contexts.
Run with Python 3.10+ and NumPy. Supply --inputs DIR for offline checks.
"""
import argparse
import csv
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "corpus"))
from analyze import LOCUS, SOURCES, read_source


@dataclass(frozen=True)
class Token:
    panel: str
    line: str
    position: int
    opening: bool
    base: str
    q: bool
    left: str
    right: str

    @property
    def word(self):
        return "q" + self.base if self.q else self.base


def read_tokens(source, join):
    tokens = []
    for line in source.splitlines():
        match = LOCUS.match(line)
        if not match:
            continue
        panel, number, relation, kind, raw = match.groups()
        if relation == "!" or kind != "P0":
            continue
        # Keep the original word index, including illegible tokens. Never take
        # neighbors from opposite sides of a drawing or a marked physical gap.
        opening = "<%>" in raw
        offset = 0
        for segment in re.split(r"<->|<~>", raw):
            text = re.sub(r"<[^>]*>", "", segment)
            text = text.replace(",", "" if join else ".")
            words = [w for w in text.split(".") if w]
            for j in range(1, len(words)-1):
                left, word, right = words[j-1:j+2]
                if not all(re.fullmatch("[a-z]+", w) for w in [left, word, right]):
                    continue
                if not word.startswith(("qo", "o")):
                    continue
                q = word.startswith("q")
                base = word[1:] if q else word
                if len(base) >= 2:
                    tokens.append(Token(panel, number, offset+j+1, opening, base, q, left, right))
            offset += len(words)
    return tokens


def form_sets(tokens, mode):
    sets = defaultdict(list)
    for t in tokens:
        if mode == "same line":
            key = (t.panel, t.line, t.base)
        else:
            key = (t.panel, t.base, t.position, t.opening)
            if mode == "longer bases" and len(t.base) < 4:
                continue
            if mode == "nonoverlapping triples" and t.position % 3 != 0:
                continue
            if mode == "no repeated neighbor base":
                neighbor_bases = [w[1:] if w.startswith("qo") else w for w in (t.left, t.right)]
                if t.base in neighbor_bases:
                    continue
        sets[key].append(t)
    return [items for items in sets.values() if len({t.q for t in items}) == 2]


def compare(sets, edition, mode, draws):
    # Conditional randomization. In each matched set, the count of q forms and
    # the marginal counts of each left/right edge are fixed.
    alphabet = "abcdefghijklmnopqrstuvwxyz"
    rng = np.random.default_rng(691637)
    expected = np.zeros((2, len(alphabet)))
    variance = np.zeros_like(expected)
    observed = np.zeros_like(expected)
    simulated = np.zeros((draws, 2, len(alphabet)), dtype=np.int16)
    marginal = np.zeros_like(observed, dtype=int)
    for items in sets:
        n = len(items)
        labels = np.array([t.q for t in items])
        qn = int(labels.sum())
        # One random choice per set per draw shared by the two directions.
        if qn == 1:
            picked = rng.integers(n, size=(draws, 1))
        else:
            ranks = rng.random((draws, n))
            picked = np.argpartition(ranks, qn - 1, axis=1)[:, :qn]
        for side, edges in enumerate(([t.left[-1] for t in items], [t.right[0] for t in items])):
            for char, count in Counter(edges).items():
                index = alphabet.index(char)
                is_edge = np.array([e == char for e in edges])
                p = count/n
                expected[side, index] += qn*p
                variance[side, index] += qn*(n-qn)/(n-1)*p*(1-p)
                observed[side, index] += np.count_nonzero(labels & is_edge)
                marginal[side, index] += count
                if count == n:
                    simulated[:, side, index] += qn
                else:
                    simulated[:, side, index] += is_edge[picked].sum(axis=1).astype(np.int16)

    all_tokens = [t for items in sets for t in items]
    n_q = sum(t.q for t in all_tokens)
    details = []
    summaries = []
    for side, side_name in enumerate(["preceding final character", "following initial character"]):
        # A single two-sided omnibus test of all character categories. The
        # randomization distribution accounts for the dependence among them.
        active = variance[side] > 0
        stat = (((observed[side,active]-expected[side,active])**2)/variance[side,active]).sum()
        null = (((simulated[:,side,active]-expected[side,active])**2)/variance[side,active]).sum(axis=1)
        pval = (1 + np.count_nonzero(null >= stat - 1e-10)) / (1 + draws)
        common = dict(edition=edition,match=mode,edge=side_name)
        summaries.append(dict(**common, sets=len(sets), panels=len({t.panel for t in all_tokens}),
                              base_forms=len({t.base for t in all_tokens}), q_forms=n_q,
                              bare_forms=len(all_tokens)-n_q, omnibus=round(stat,3), randomizations=draws,
                              one_omnibus_p=round(pval,6), bonferroni_two_edges=min(1,round(2*pval,6))))
        for ci, char in enumerate(alphabet):
            if not marginal[side, ci]:
                continue
            count = int(observed[side,ci])
            bare = int(marginal[side,ci])-count
            details.append(dict(**common,character=char, with_q=count, without_q=bare,
                                percentage_among_q=round(100*count/n_q,2),
                                percentage_among_bare=round(100*bare/(len(all_tokens)-n_q),2),
                                expected_with_q_under_matched_shuffle=round(expected[side,ci],3)))
    return summaries, details


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--inputs", type=Path)
    p.add_argument("--output", type=Path, default=Path(__file__).resolve().parent)
    p.add_argument("--draws", type=int, default=9999)
    args = p.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    if args.draws < 1:
        p.error("--draws must be positive")
    stats, details, cases = [], [], []
    loci = {("f78r","7",4), ("f78r","15",4), ("f75r","38",3),
            ("f75r","44",3), ("f108v","50",6), ("f108v","8",6)}
    for edition in SOURCES:
        for join in ([False, True] if edition.startswith("ZL") else [False]):
            desc = edition + (" joined uncertain spaces" if join else " split spaces")
            tokens = read_tokens(read_source(edition, args.inputs), join)
            for mode in ["same base/position/paragraph-opening", "longer bases", "nonoverlapping triples",
                         "no repeated neighbor base", "same line"]:
                groups = form_sets(tokens, mode)
                a, b = compare(groups, desc, mode, args.draws)
                stats.extend(a)
                details.extend(b)
            for t in tokens:
                if (t.panel, t.line, t.position) in loci:
                    cases.append(dict(edition=desc,locus=t.panel+"."+t.line,
                                      word_number=t.position, opening_line=t.opening,
                                      previous=t.left, target=t.word, following=t.right))
    write_csv(args.output / "matched-tests.csv", stats)
    write_csv(args.output / "character-counts.csv", details)
    write_csv(args.output / "cases.csv", cases)


if __name__ == "__main__":
    main()
