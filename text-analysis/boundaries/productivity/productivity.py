"""Test a productive spelling extension of the frozen page-layout generator."""

import argparse
import bisect
import csv
import random
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import accumulate
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common
import distance
import generator
import ivtff
import registers


SEED = 2026120106
MODES = ("unchanged", "shared unit", "unrestricted")
GAPS = ["edge information: " + band for band in generator.WIDTHS]
LINE = "successive line starts: same / shuffled"


@lru_cache(maxsize=100000)
def units(word):
    return tuple(ivtff.UNIT.findall(word))


def triples(word):
    padded = ("^",) + units(word) + ("$",)
    return zip(padded, padded[1:], padded[2:])


class SuffixInventory:
    def __init__(self, words, vocabulary):
        self.known = vocabulary
        self.table = defaultdict(Counter)
        self.trigrams = set()
        for word in words:
            self.trigrams.update(triples(word))
            symbols = units(word)
            length = len(symbols)
            if length < 4:
                continue
            cut = (length + 1) // 2
            for hinge in (None, symbols[cut - 1]):
                self.table[length, symbols[-1], hinge][symbols[cut:]] += 1

    @lru_cache(maxsize=None)
    def options(self, word, shared):
        symbols = units(word)
        if len(symbols) < 4:
            return (), ()
        cut = (len(symbols) + 1) // 2
        hinge = symbols[cut - 1] if shared else None
        suffixes = self.table[len(symbols), symbols[-1], hinge]
        candidates, counts = [], []
        for suffix, count in sorted(suffixes.items()):
            combined = symbols[:cut] + suffix
            candidate = "".join(combined)
            if candidate not in self.known and units(candidate) == combined:
                candidates.append(candidate)
                counts.append(count)
        return candidates, tuple(accumulate(counts))

    @staticmethod
    def choose(options, rng):
        candidates, cumulative = options
        return candidates[bisect.bisect_right(cumulative, rng.randrange(cumulative[-1]))]


def rewrite(prose, base, inventory, rate, seed):
    rng = random.Random(seed)
    eligible = [i for i in prose if inventory.options(base[i], True)[0]]
    selected = rng.sample(eligible, min(round(rate * len(prose)), len(eligible)))
    streams = {mode: list(base) for mode in MODES[1:]}
    for i in selected:
        before = units(base[i])
        for mode, words in streams.items():
            chosen = inventory.choose(inventory.options(base[i], mode == "shared unit"), rng)
            after = units(chosen)
            assert (before[0], before[-1], len(before)) == (after[0], after[-1], len(after))
            words[i] = chosen
    return streams, len(eligible), selected


def surface_metrics(words, known, inventory):
    counts = Counter(words)
    novel = counts.keys() - known
    return {
        "distinct paragraph types": len(counts),
        "distinct novel types": len(novel),
        "share of types occurring once": sum(n == 1 for n in counts.values()) / len(counts),
        "share of tokens unseen in training": sum(counts[w] for w in novel) / counts.total(),
        "novel types with all padded trigrams attested": (
            sum(all(t in inventory.trigrams for t in triples(w)) for w in novel) / len(novel)
            if novel else None
        ),
    }


def layout_scores(layout, words, known):
    scores = generator.scores(layout, words, known)
    return {key: scores[key][0] for key in (*GAPS, LINE)}


def context_groups(pages, layout, truth):
    by_slot = {}
    groups = defaultdict(Counter)
    idx = 0
    for page in pages:
        for locus in page.loci:
            if locus.kind not in common.PARAGRAPH and locus.kind not in registers.LABELS:
                continue
            for token in locus.tokens:
                if not token.clean:
                    continue
                assert truth[idx] == token.text
                if locus.kind in common.PARAGRAPH:
                    group = page.name, layout.slots[idx].role
                    by_slot[idx] = group
                    groups[group][token.text] += 1
                idx += 1
    assert idx == len(truth)
    return by_slot, {g: (counter, counter.total()) for g, counter in groups.items()}


def exact_scores(selected, words, truth, by_slot, groups):
    observed = sum(words[i] == truth[i] for i in selected)
    expected = 0.0
    for i in selected:
        counter, total = groups[by_slot[i]]
        expected += counter[words[i]] / total
    return observed, expected


def split_data(pages, boxes):
    located, _ = distance.align(pages, boxes)
    train = [p for p in pages if (ord(p.quire) - 64) % 2 == 0]
    test = [p for p in pages if (ord(p.quire) - 64) % 2 == 1]
    training, training_words = generator.layout_and_words(train, located)
    held, truth = generator.layout_and_words(test, located)
    return training, training_words, held, truth, test


def run(edition, pages, boxes):
    training, training_words, held, truth, test = split_data(pages, boxes)
    fit = generator.Model(training, training_words)
    known = fit.vocabulary
    training_paragraph = Counter(training_words[i] for i in training.prose)
    inventory = SuffixInventory(training_paragraph.elements(), known)
    singleton_tokens = sum(n == 1 for n in training_paragraph.values())
    rate = singleton_tokens / training_paragraph.total()
    actual_counts = Counter(truth[i] for i in held.prose)
    actual_novel = actual_counts.keys() - known
    observed = surface_metrics(actual_counts.elements(), known, inventory)
    observed.update(layout_scores(held, truth, known))
    by_slot, groups = context_groups(test, held, truth)
    odd_locations = {}
    for page in test:
        for locus in page.loci:
            if locus.kind in common.PARAGRAPH:
                for token in locus.tokens:
                    if token.clean:
                        odd_locations.setdefault(token.text, locus.ident)
    donors = {}
    for word in training_paragraph:
        symbols = units(word)
        if len(symbols) >= 4:
            cut = (len(symbols) + 1) // 2
            donors.setdefault((len(symbols), symbols[cut-1:]), word)
    draws, example_counts, bases = [], Counter(), {}
    for rep in range(generator.REPLICAS):
        base = fit.generate(held, "edge and width", generator.SEED + rep)
        frozen = layout_scores(held, base, known)
        generated, n_eligible, selected = rewrite(held.prose, base, inventory, rate, SEED + rep)
        by_mode = {"unchanged": base, **generated}
        ordering = list(selected)
        random.Random(SEED + 1000 + rep).shuffle(ordering)
        proposals = {mode: list(dict.fromkeys(words[i] for i in ordering))
                     for mode, words in generated.items()}
        budget = min(500, *(len(words) for words in proposals.values()))
        precision = {}
        for mode, words in by_mode.items():
            metrics = surface_metrics((words[i] for i in held.prose), known, inventory)
            # These two unit sequences are the complete inputs to all three edge
            # scores and the line-opening statistic. Reuse their single computation.
            if mode != "unchanged":
                assert all((generator.first(a), generator.last(a)) ==
                           (generator.first(b), generator.last(b)) for a, b in zip(base, words))
            metrics.update(frozen)
            metrics.update({"eligible productive slots": n_eligible,
                            "rewritten slots": 0 if mode == "unchanged" else len(selected)})
            if mode != "unchanged":
                prediction = proposals[mode]
                covered = set(prediction) & actual_novel
                exact, expected = exact_scores(selected, words, truth, by_slot, groups)
                precision[mode] = sum(w in actual_novel for w in prediction[:budget]) / budget
                metrics.update({
                    "equal-budget distinct proposals": budget,
                    "equal-budget type precision": precision[mode],
                    "hits in full novel inventory": len(covered),
                    "full novel type precision": len(covered) / len(prediction),
                    "full novel type recall": len(covered) / len(actual_novel),
                    "exact novel slot matches": exact,
                    "expected exact novel slot matches after local reassignment": expected,
                    "exact novel matches minus local expectation": exact - expected,
                })
                if mode == "shared unit":
                    example_counts.update(words[i] for i in selected)
                    for i in selected:
                        bases.setdefault(words[i], base[i])
            for name, value in metrics.items():
                if value is not None:
                    draws.append(dict(edition=edition, replica=rep + 1, model=mode, metric=name,
                                      value=value))
        draws.append(dict(edition=edition, replica=rep + 1, model="shared minus unrestricted",
                          metric="equal-budget type precision",
                          value=precision["shared unit"] - precision["unrestricted"]))
    grouped = defaultdict(list)
    for row in draws:
        grouped[row["model"], row["metric"]].append(row["value"])
    summary = []
    for (mode, metric), values in grouped.items():
        mean, low, high = generator.summarize(values)
        summary.append(dict(edition=edition, model=mode, metric=metric,
                            historical_value=observed.get(metric), replicas=len(values),
                            mean=mean, p025=low, p975=high))
    examples = []
    for word, count in sorted(example_counts.items(), key=lambda item: (-item[1], item[0]))[:20]:
        symbols = units(word)
        cut = (len(symbols) + 1) // 2
        examples.append(dict(edition=edition, proposal=word, total_proposals=count,
                             historical_odd_paragraph_tokens=actual_counts[word],
                             first_odd_paragraph_locus=odd_locations.get(word, ""),
                             example_training_base=bases[word],
                             example_compatible_donor=donors[len(symbols), symbols[cut-1:]]))

    splits = dict(edition=edition, known_even_types=len(known),
                  training_paragraph_tokens=training_paragraph.total(),
                  training_paragraph_singletons=singleton_tokens, target_novelty_rate=rate,
                  odd_paragraph_tokens=actual_counts.total(), odd_novel_types=len(actual_novel))
    return draws, summary, examples, splits


def write(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({key: round(value, 8) if isinstance(value, (np.floating, float)) else value
                             for key, value in row.items()})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, default=ivtff.DEFAULT_INPUTS)
    parser.add_argument("--output", type=Path, default=Path(__file__).parent)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    boxes = distance.load_boxes()
    outputs = defaultdict(list)
    for edition in ivtff.EDITIONS:
        draws, summary, examples, splits = run(edition, ivtff.load(edition, args.inputs), boxes)
        outputs["replicas"].extend(draws)
        outputs["metrics"].extend(summary)
        outputs["examples"].extend(examples)
        outputs["split"].append(splits)
    for name, rows in outputs.items():
        write(args.output / f"{name}.csv", rows)


if __name__ == "__main__":
    main()
