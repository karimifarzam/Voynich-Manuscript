"""Test exact Voynich dain and daiin against editorial paragraph boundaries."""
import argparse
import csv
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "text-analysis"))
sys.path.insert(0, str(ROOT / "interpretation" / "astromagia-ciphers" / "formula"))
from boundaries import ivtff
from lexicon.index import group_joined
from search import locate

FORMS = ("dain", "daiin")
PROSE = ("P0", "P1", "Pb")


def conditional_test(panel_counts):
    """Distribution of total endpoint hits under shuffling line-edge labels per panel."""
    distribution = [1.0]
    expected = 0.0
    for n, edges, hits in panel_counts:
        if not edges or not hits:
            continue
        expected += edges * hits / n
        low = max(0, edges + hits - n)
        high = min(edges, hits)
        denominator = math.comb(n, hits)
        weights = [(k, math.comb(edges, k) * math.comb(n - edges, hits - k) / denominator)
                   for k in range(low, high + 1)]
        updated = [0.0] * (len(distribution) + high)
        for i, p in enumerate(distribution):
            for k, w in weights:
                updated[i + k] += p * w
        distribution = updated
    assert math.isclose(sum(distribution), 1.0, abs_tol=1e-10)
    return expected, distribution


def paragraphs(edition, joined):
    for panel, lines, closed in locate(edition, joined, kinds=PROSE):
        by_id = defaultdict(list)
        for words, _ in lines:
            for i, word in enumerate(words):
                if word.paragraph in closed:
                    by_id[word.paragraph].append((word, i == 0, i == len(words) - 1))
        for par in by_id.values():
            assert par[0][0].start and par[-1][0].end
            yield panel, par


def all_layout_counts(pages, joined):
    counts = Counter()
    for page in pages:
        for line in page.loci:
            groups = group_joined(line.tokens) if joined else ([t] for t in line.tokens)
            for g in groups:
                if all(t.clean for t in g):
                    counts[''.join(t.text for t in g)] += 1
    return counts


def analyze(edition, joined):
    pages = ivtff.load(edition)
    page_class = {p.name: p.section for p in pages}
    whole = all_layout_counts(pages, joined)
    spans = list(paragraphs(edition, joined))
    summary, matched, hits = [], [], []
    for scope in ("all_prose", "bathing_prose"):
        selected = [(p, par) for p, par in spans if scope == "all_prose" or page_class[p] == "biological"]
        for form in FORMS:
            base = dict(edition=edition, doubtful="joined" if joined else "split",
                        scope=scope, form=form)
            counts = Counter()
            edges = defaultdict(lambda: defaultdict(Counter))
            for panel, par in selected:
                L = len(par)
                seen = set()
                for i, (word, first, last) in enumerate(par):
                    if not word.clean:
                        continue
                    hit = int(word.text == form)
                    bins = ["all"]
                    if i == 0:
                        bins.append("start")
                    if i + 1 == L:
                        bins.append("end")
                    if 0 < i < L - 1:
                        bins.append("interior")
                    if i < 3:
                        bins.append("first3")
                    if i >= L - 3:
                        bins.append("last3")
                    for key in bins:
                        counts[key + "_slots"] += 1
                        counts[key + "_hits"] += hit
                        if hit:
                            seen.add(key)
                    for name, at_line, at_par in (("start", first, i == 0), ("end", last, i + 1 == L)):
                        if not at_line:
                            continue
                        nums = edges[name][panel]
                        nums["n"] += 1
                        nums["edges"] += at_par
                        nums["hits"] += hit
                        nums["observed"] += at_par * hit
                        if at_par and hit and scope == "all_prose":
                            hits.append({**base, "position": name, "locus": word.ident,
                                         "zero_based_slot": word.slot})
                for key in seen:
                    counts[key + "_paragraphs"] += 1
            record = {**base, "whole_book_clean_occurrences": whole[form],
                      "whole_book_clean_slots": whole.total(), "paragraphs": len(selected)}
            for key in ("all", "start", "end", "interior", "first3", "last3"):
                for unit in ("slots", "hits", "paragraphs"):
                    name = key + "_" + unit
                    record[name] = counts[name]
            summary.append(record)
            for name, strata in edges.items():
                expected, dist = conditional_test((v["n"], v["edges"], v["hits"]) for v in strata.values())
                totals = sum(strata.values(), Counter())
                k = totals["observed"]
                matched.append({**base, "position": name, "panels": len(strata),
                                "clean_line_edge_slots": totals["n"], "form_on_line_edges": totals["hits"],
                                "clean_paragraph_edge_slots": totals["edges"], "observed": k,
                                "conditional_expected": f"{expected:.5f}", "p_at_least": f"{sum(dist[k:]):.7f}"})
    return summary, matched, hits


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE)
    out = parser.parse_args().output
    out.mkdir(parents=True, exist_ok=True)
    result = [analyze(e, join) for e, join in (("IT", False), ("ZL", False), ("ZL", True))]
    for name, chunks in zip(("positions", "line-controls", "edge-hits"), zip(*result)):
        rows = [r for chunk in chunks for r in chunk]
        with (out / (name + ".csv")).open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    main()
