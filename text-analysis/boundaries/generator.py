"""Generate blank odd-quire pages using a word inventory fitted on even quires.

Run from the repository root: python text-analysis/boundaries/generator.py --output build/generator
The four CSVs use deterministic seeds. See research/protocols/generator.md.
"""

import argparse
import random
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np

import common
import distance
import ivtff
import registers

SEED = 40861201
MODELS = ("layout only", "edge", "edge and width")
REPLICAS = 32
SHUFFLES = 16
PRIOR = 8
WIDTHS = ("up to 3 px", "6–9 px", "12–30 px")
first = lru_cache(maxsize=None)(ivtff.first_unit)
last = lru_cache(maxsize=None)(ivtff.last_unit)


def line_opening(word):
    unit = first(word)
    return "ch/sh" if unit in ("ch", "sh") else "gallows" if unit in common.GALLOWS else unit


def width_band(pixels):
    if pixels is None or not -6 <= pixels <= 30:
        return ""
    if pixels <= 3:
        return WIDTHS[0]
    return WIDTHS[1] if pixels <= 9 else WIDTHS[2]


@dataclass(frozen=True)
class Slot:
    register: str
    role: str
    right: str
    previous: int
    above: int
    band: str


@dataclass
class Layout:
    slots: list
    pairs: dict
    paragraphs: list
    labels: dict
    example: tuple
    prose: list


def layout_and_words(pages, boxes):
    """Extract a layout containing no words, and a separate list of actual words."""
    slots, words, ids = [], [], {}
    pairs, labels = defaultdict(list), defaultdict(list)
    paras, prose = [], []
    example = ("", [])
    for page in pages:
        above = -1
        current = []
        for locus in page.loci:
            tokens = locus.tokens
            is_label = locus.kind in registers.LABELS
            if not tokens or (not is_label and locus.kind not in common.PARAGRAPH):
                continue
            reg = "label" if is_label else "paragraph"
            first_idx, previous = -1, -1
            loc_indices = []
            for j, t in enumerate(tokens):
                if not t.clean:
                    previous = -1
                    continue
                idx = len(slots)
                ids[id(t)] = idx
                if is_label:
                    role = "label"
                    right = "label"
                elif j == 0:
                    role = "paragraph start" if t.para_start else "line start"
                else:
                    role = common.SEPARATOR[t.sep]
                if not is_label:
                    if j + 1 == len(tokens):
                        right = "paragraph end" if t.para_end else "line end"
                    else:
                        right = "before drawing" if tokens[j + 1].sep == "-" else "ordinary"
                left = previous if role in ("narrow", "clear") else -1
                band = ""
                if left >= 0:
                    a, b = boxes.get(id(tokens[j - 1])), boxes.get(id(t))
                    if a is not None and b is not None:
                        band = width_band(b[1] - (a[1] + a[3]))
                        if band:
                            pairs[band].append((left, idx, page.name))
                slots.append(
                    Slot(reg, role, right, left, above if role == "line start" else -1, band)
                )
                words.append(t.text)
                previous = idx
                if j == 0:
                    first_idx = idx
                    if is_label:
                        labels[page.name, locus.kind].append(idx)
                if not is_label:
                    prose.append(idx)
                loc_indices.append(idx)
            if not is_label:
                if tokens[0].para_start:
                    if len(current) > 2:
                        paras.append(current)
                    current = []
                else:
                    current.append(first_idx)
                above = -1 if tokens[0].para_start else first_idx
                if (
                    not example[1]
                    and locus.kind == "P0"
                    and len(tokens) >= 8
                    and all(t.clean and t.sep != "-" for t in tokens)
                ):
                    example = locus.ident, loc_indices
        if len(current) > 2:
            paras.append(current)
    # These are the exact pair exclusions and classes used by junction.py.
    for rec in common.adjacent(pages):
        pairs[rec["class"]].append((ids[id(rec["left"])], ids[id(rec["right"])], rec["page"].name))
    return Layout(slots, dict(pairs), paras, dict(labels), example, prose), words


class Model:
    """Empirical-unit sampler with hierarchical backoff and an attested-word lexicon."""

    def __init__(self, layout, words):
        self.units = defaultdict(list)
        self.words = defaultdict(list)
        self.vocabulary = set(words)
        for s, w in zip(layout.slots, words):
            unit = first(w)
            self.units[s.register,].append(unit)
            self.units[s.register, s.role].append(unit)
            if s.previous >= 0:
                end = last(words[s.previous])
                self.units[s.role, end, "end"].append(unit)
                if s.band:
                    self.units[s.role, end, s.band].append(unit)
            if s.above >= 0:
                self.units[s.role, line_opening(words[s.above]), "above"].append(unit)
            self.words[unit,].append(w)
            self.words[s.register, unit].append(w)
            self.words[s.register, unit, s.right].append(w)

    @staticmethod
    def sample(table, hierarchy, rng):
        for k in hierarchy[:-1]:
            bucket = table.get(k)
            if bucket and rng.randrange(len(bucket) + PRIOR) < len(bucket):
                return rng.choice(bucket)
        return rng.choice(table[hierarchy[-1]])

    def generate(self, layout, model, seed):
        rng = random.Random(seed)
        out = []
        for s in layout.slots:
            keys = []
            # Only out (this same replica), never the true held-out text,
            # supplies the previous ending or the previous line opening.
            if model != "layout only":
                if s.previous >= 0:
                    end = last(out[s.previous])
                    if model == "edge and width" and s.band:
                        keys.append((s.role, end, s.band))
                    keys.append((s.role, end, "end"))
                if s.above >= 0:
                    keys.append((s.role, line_opening(out[s.above]), "above"))
            keys.extend([(s.register, s.role), (s.register,)])
            unit = self.sample(self.units, keys, rng)
            choices = [(s.register, unit, s.right), (s.register, unit), (unit,)]
            out.append(self.sample(self.words, choices, rng))
        return out


def label_scores(layout, words, targets):
    slots = [i for group in layout.labels.values() for i in group]
    eligible = [words[i] for i in slots if registers.ELIGIBLE.match(words[i])]
    out = {}
    if eligible:
        out["initial q among eligible label openings"] = (
            sum(w.startswith("q") for w in eligible) / len(eligible),
            len(eligible),
        )
    if slots and targets is not None:
        same = sum(words[i] == targets[i] for i in slots)
        expected = 0.0
        for group in layout.labels.values():
            observed = Counter(targets[i] for i in group)
            produced = Counter(words[i] for i in group)
            expected += sum(produced[w] * n for w, n in observed.items()) / len(group)
        out["label exact match"] = (same / len(slots), len(slots))
        out["label match minus reassignment"] = ((same - expected) / len(slots), len(slots))
    return out


def scores(layout, words, vocabulary, targets=None):
    result = {}
    for cls in (*common.CLASSES, *WIDTHS):
        rows = layout.pairs.get(cls, ())
        if len(rows) < 100:
            continue
        xs = [last(words[i]) for i, j, p in rows]
        ys = [first(words[j]) for i, j, p in rows]
        ps = [p for i, j, p in rows]
        value = common.coupling(xs, ys, ps, reps=SHUFFLES, seed=SEED)["excess"]
        result["edge information: " + cls] = (value, len(rows))
    equal, expected, total = 0, 0.0, 0
    for seq in layout.paragraphs:
        opens = [line_opening(words[i]) if i >= 0 else "" for i in seq]
        equal += sum(a != "" and a == b for a, b in zip(opens, opens[1:]))
        counts = Counter(x for x in opens if x)
        expected += sum(n * (n - 1) for n in counts.values()) / len(seq)
        total += len(seq) - 1
    if expected:
        result["successive line starts: same / shuffled"] = (equal / expected, total)
    counts = Counter(words[i] for i in layout.prose)
    result["paragraph hapax types / all types"] = (
        sum(n == 1 for n in counts.values()) / len(counts),
        len(counts),
    )
    result["paragraph tokens unseen in training"] = (
        sum(n for w, n in counts.items() if w not in vocabulary) / counts.total(),
        counts.total(),
    )
    result.update(label_scores(layout, words, targets))
    label_slots = [i for g in layout.labels.values() for i in g]
    if label_slots:
        result["label tokens unseen in training"] = (
            sum(words[i] not in vocabulary for i in label_slots) / len(label_slots),
            len(label_slots),
        )
    return result


def summarize(values):
    return (
        float(np.mean(values)),
        float(np.percentile(values, 2.5)),
        float(np.percentile(values, 97.5)),
    )


def test_real(edition, pages, located):
    train = [p for p in pages if (ord(p.quire) - 64) % 2 == 0]
    test = [p for p in pages if (ord(p.quire) - 64) % 2 == 1]
    assert {p.quire for p in train}.isdisjoint(p.quire for p in test)
    training, tw = layout_and_words(train, located)
    blank, truth = layout_and_words(test, located)
    fit = Model(training, tw)
    actual = scores(blank, truth, fit.vocabulary, truth)
    for key in ("label exact match", "label match minus reassignment"):
        # This is a prediction score, not a property of a sample. Use chance
        # as the reference, not the tautological self-match of the source.
        if key in actual:
            actual[key] = (None, actual[key][1])
    example_locus, ex = blank.example
    examples = [
        {
            "edition": edition,
            "replica": "",
            "locus": example_locus,
            "model": "observed",
            "EVA": " ".join(truth[i] for i in ex),
        }
    ]
    # Replacing every clean word before layout extraction must leave the compiled
    # skeleton identical. Located boxes stay fixed, as on the public data split.
    saved = [(t, t.text) for p in test for l in p.loci for t in l.tokens if t.clean]
    for t, _ in saved:
        t.text = "dummy"
    reblank, dummies = layout_and_words(test, located)
    for t, text in saved:
        t.text = text
    assert blank == reblank and len(set(dummies)) == 1
    rows = []
    for version in MODELS:
        values = defaultdict(list)
        denoms = defaultdict(list)
        for rep in range(REPLICAS):
            generated = fit.generate(blank, version, SEED + rep)
            if rep == 0:
                assert generated == fit.generate(reblank, version, SEED + rep)
                examples.append(
                    {
                        "edition": edition,
                        "replica": 1,
                        "locus": example_locus,
                        "model": version,
                        "EVA": " ".join(generated[i] for i in ex),
                    }
                )
            sim = scores(blank, generated, fit.vocabulary, truth)
            for key, (value, n) in sim.items():
                values[key].append(value)
                denoms[key].append(n)
        for key, (value, n) in actual.items():
            mean, lo, hi = summarize(values[key])
            rows.append(
                {
                    "edition": edition,
                    "model": version,
                    "statistic": key,
                    "real_n": n,
                    "real": "" if value is None else common.fmt(value, 6),
                    "replicas": len(values[key]),
                    "generated_mean_n": common.fmt(np.mean(denoms[key]), 1),
                    "generated_mean": common.fmt(mean, 6),
                    "generated_p025": common.fmt(lo, 6),
                    "generated_p975": common.fmt(hi, 6),
                    "absolute_error": "" if value is None else common.fmt(abs(value - mean), 6),
                    "inside_interval": "" if value is None else int(lo <= value <= hi),
                }
            )
    sp = []
    for tag, subset, layout, ws in [("train", train, training, tw), ("test", test, blank, truth)]:
        sp.append(
            {
                "edition": edition,
                "split": tag,
                "physical_quires": " ".join(
                    str(ord(q) - 64) for q in sorted({p.quire for p in subset})
                ),
                "page_or_panel_headers": len(subset),
                "clean_generated_slots": len(ws),
                "paragraph_slots": len(layout.prose),
                "distinct_attested_words": len(set(ws)),
                "first_label_slots": sum(len(g) for g in layout.labels.values()),
                "measured_ordinary_pairs": sum(len(layout.pairs.get(c, ())) for c in WIDTHS),
            }
        )
    return rows, examples, sp


def artificial(prefix, planted, seed):
    rng = random.Random(seed)
    pages = []
    for n in range(20):
        name = f"{prefix}{n}"
        p = ivtff.Page(name, {"Q": "B" if prefix == "train" else "C"})
        for line in range(15):
            tokens = []
            for j in range(14):
                sep = "^" if j == 0 else "-" if j == 7 else "."
                prob = 0.5
                if planted and sep == ".":
                    prob = 0.85 if tokens[-1].text.endswith("y") else 0.15
                word = ("q" if rng.random() < prob else "o") + rng.choice(["y", "r"])
                tokens.append(
                    ivtff.Token(
                        word, sep, "", j, line % 5 == 0 and j == 0, line % 5 == 4 and j == 13
                    )
                )
            p.loci.append(ivtff.Locus(name, line + 1, "+", "P0", tokens))
        pages.append(p)
    return layout_and_words(pages, {})


def controls():
    rows = []
    for planted in (True, False):
        training, tw = artificial("train", planted, SEED + 765)
        test, truth = artificial("test", planted, SEED + 766)
        fit = Model(training, tw)

        def measure(words):
            metrics = {}
            for cls in ("clear", "gap"):
                part = test.pairs[cls]
                metrics[cls] = common.coupling(
                    [last(words[i]) for i, j, p in part],
                    [first(words[j]) for i, j, p in part],
                    [p for i, j, p in part],
                    reps=SHUFFLES,
                    seed=SEED,
                )["excess"]
            return metrics

        actual = measure(truth)
        for version in ("layout only", "edge"):
            vals = defaultdict(list)
            for rep in range(REPLICAS):
                result = measure(fit.generate(test, version, SEED + rep))
                for cls, v in result.items():
                    vals[cls].append(v)
            for cls in actual:
                avg, lo, hi = summarize(vals[cls])
                rows.append(
                    {
                        "fixture": (
                            "planted clear-space link" if planted else "independent openings"
                        ),
                        "model": version,
                        "boundary": cls,
                        "training_pairs": len(training.pairs[cls]),
                        "held_out_pairs": len(test.pairs[cls]),
                        "held_out_bits": common.fmt(actual[cls], 6),
                        "generated_mean": common.fmt(avg, 6),
                        "generated_p025": common.fmt(lo, 6),
                        "generated_p975": common.fmt(hi, 6),
                        "replicas": REPLICAS,
                    }
                )
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--inputs", type=Path)
    parser.add_argument("--output", type=Path, default=Path(__file__).parent)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    boxes = distance.load_boxes()
    metrics = []
    examples = []
    splits = []
    for edition in ivtff.EDITIONS:
        pages = ivtff.load(edition, args.inputs)
        located, _ = distance.align(pages, boxes)
        r, e, s = test_real(edition, pages, located)
        metrics.extend(r)
        examples.extend(e)
        splits.extend(s)
        print(f"Finished {edition}", flush=True)
    for name, table in (
        ("metrics", metrics),
        ("examples", examples),
        ("split", splits),
        ("controls", controls()),
    ):
        common.write_csv(args.output / f"generator-{name}.csv", table)


if __name__ == "__main__":
    main()
