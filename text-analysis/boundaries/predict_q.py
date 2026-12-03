"""Can the layout around a token predict its initial q on quires the model has never seen?

A token is eligible when it begins with o or qo and both spellings, with and without
the q, occur in the training quires (okeedy and qokeedy). For each quire in turn the
models are fitted on all other quires and scored on the held-out one.

  language   the q rate of the page's Currier language
  spelling   the q rate of this particular spelling (the baseline)
  +position  adds where the token stands: paragraph start, line start, after a
             drawing, after a doubtful space, after a clear space
  +neighbour adds the last unit of the token to its left
  +line above adds how the previous line of the paragraph opened

Run from the repository root:
    python text-analysis/boundaries/predict_q.py --output build/q
"""
import argparse
import math
from pathlib import Path

import numpy as np

import ivtff
from common import SEED, Counter, defaultdict, fmt, write_csv

POSITIONS = ("paragraph start", "line start", "after a drawing", "after a doubtful space",
             "after a clear space")
ENDINGS = ("y", "n", "l", "r", "s", "m", "d", "o", "other")
ABOVE = ("q", "o", "other", "none")
MODELS = ("language", "spelling", "+position", "+neighbour", "+line above")
PRIOR = 4.0      # pseudo-observations pulling a spelling's rate towards its language
RIDGE = 1.0
LABELS = ("Lz", "Lf", "Lc", "Ln", "Lt", "Ls", "L0", "La")


def base_of(text):
    return text[1:] if text.startswith("qo") else text if text.startswith("o") else None


def near(a, b):
    """True when the two strings are equal or one edit apart."""
    if a == b:
        return True
    if abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    short, long_ = sorted((a, b), key=len)
    return any(long_[:i] + long_[i + 1:] == short for i in range(len(long_)))


def collect(pages):
    """One record per clean o- or qo- paragraph token, with its layout context."""
    records = []
    for page in pages:
        above = "none"
        for locus in page.loci:
            if locus.kind not in ("P0", "P1") or not locus.tokens:
                continue
            first = locus.tokens[0]
            if first.para_start:
                above = "none"
            for i, token in enumerate(locus.tokens):
                base = base_of(token.text) if token.clean else None
                if base is None or len(ivtff.UNIT.findall(base)) < 2:
                    continue
                left = locus.tokens[i - 1] if i else None
                if i == 0:
                    position = "paragraph start" if token.para_start else "line start"
                else:
                    position = {"-": "after a drawing", ",": "after a doubtful space",
                                ".": "after a clear space"}[token.sep]
                ending = "none"
                if left is not None and position.endswith("space"):
                    unit = ivtff.last_unit(left.text) if left.clean else ""
                    ending = unit if unit in ENDINGS else "other"
                records.append({
                    "q": token.text.startswith("q"), "base": base, "position": position,
                    "ending": ending, "above": above if position == "line start" else "none",
                    "page": page.name, "quire": page.quire, "language": page.language or "none",
                    "hand": locus.hand or "none",
                    "repeat": bool(left is not None and left.clean
                                   and near(base_of(left.text) or left.text, base))})
            if first.clean:
                unit = ivtff.first_unit(first.text)
                above = unit if unit in ("q", "o") else "other"
            else:
                above = "other"
    return records


def features(record, level):
    """Indices of the active indicator columns for the given model level."""
    active = []
    if level >= 2:
        active.append(POSITIONS.index(record["position"]))
    if level >= 3 and record["ending"] != "none":
        block = 0 if record["position"] == "after a clear space" else 1
        active.append(len(POSITIONS) + block * len(ENDINGS) + ENDINGS.index(record["ending"]))
    if level >= 4 and record["position"] == "line start":
        active.append(len(POSITIONS) + 2 * len(ENDINGS) + ABOVE.index(record["above"]))
    return active


WIDTH = len(POSITIONS) + 2 * len(ENDINGS) + len(ABOVE)


def logit(p):
    return math.log(p / (1 - p))


class Rates:
    """q rates by language and by spelling, with the spelling pulled towards its language."""

    def __init__(self, records):
        self.language = defaultdict(lambda: [1.0, 2.0])
        self.spelling = defaultdict(lambda: [0, 0])
        for r in records:
            self.language[r["language"]][0] += r["q"]
            self.language[r["language"]][1] += 1
            self.spelling[r["base"]][0] += r["q"]
            self.spelling[r["base"]][1] += 1

    def eligible(self, base):
        with_q, total = self.spelling.get(base, (0, 0))
        return 0 < with_q < total

    def language_rate(self, record):
        with_q, total = self.language[record["language"]]
        return with_q / total

    def spelling_rate(self, record, leave_out=False):
        with_q, total = self.spelling.get(record["base"], (0, 0))
        if leave_out:
            with_q, total = with_q - record["q"], total - 1
        return (with_q + PRIOR * self.language_rate(record)) / (total + PRIOR)


def fit(records, rates, level):
    """Ridge logistic regression on indicator columns with the spelling rate as an offset."""
    offset = np.array([logit(rates.spelling_rate(r, leave_out=True)) for r in records])
    y = np.array([r["q"] for r in records], dtype=float)
    design = np.zeros((len(records), WIDTH))
    for i, r in enumerate(records):
        design[i, features(r, level)] = 1
    weights = np.zeros(WIDTH)
    for _ in range(25):
        p = 1 / (1 + np.exp(-(offset + design @ weights)))
        gradient = design.T @ (y - p) - RIDGE * weights
        hessian = (design * (p * (1 - p))[:, None]).T @ design + RIDGE * np.eye(WIDTH)
        step = np.linalg.solve(hessian, gradient)
        weights += step
        if np.abs(step).max() < 1e-8:
            break
    return weights


def loss(q, p):
    p = min(max(p, 1e-6), 1 - 1e-6)
    return -math.log2(p if q else 1 - p)


def predict(record, rates, weights, level):
    if level == 0:
        return rates.language_rate(record)
    p = rates.spelling_rate(record)
    if level == 1:
        return p
    return 1 / (1 + math.exp(-(logit(p) + sum(weights[level][j] for j in features(record, level)))))


def held_out(edition, records, draws=1000, seed=SEED):
    scored = []
    for quire in sorted({r["quire"] for r in records}):
        train = [r for r in records if r["quire"] != quire]
        rates = Rates(train)
        train = [r for r in train if rates.eligible(r["base"])]
        test = [r for r in records if r["quire"] == quire and rates.eligible(r["base"])]
        if len(test) < 30:
            continue
        weights = {level: fit(train, rates, level) for level in (2, 3, 4)}
        for r in test:
            scored.append((r, [loss(r["q"], predict(r, rates, weights, level)) for level in range(5)]))
    rng = np.random.default_rng(seed + 51)

    def summarise(rows, label, key):
        out = []
        losses = np.array([l for _, l in rows])
        pages = sorted({r["page"] for r, _ in rows})
        index = {p: i for i, p in enumerate(pages)}
        page_of = np.array([index[r["page"]] for r, _ in rows])
        sums = np.zeros((len(pages), 6))
        np.add.at(sums, page_of, np.column_stack([losses, np.ones(len(rows))]))
        picks = rng.integers(0, len(pages), (draws, len(pages)))
        boot = sums[picks].sum(1)
        for level, name in enumerate(MODELS):
            gain = losses[:, 1].mean() - losses[:, level].mean()
            gains = (boot[:, 1] - boot[:, level]) / boot[:, 5]
            out.append({"edition": edition, key: label, "model": name, "tokens": len(rows),
                        "pages": len(pages), "share_with_q": fmt(np.mean([r["q"] for r, _ in rows]), 3),
                        "bits_per_token": fmt(losses[:, level].mean()),
                        "gain_over_spelling": fmt(gain), "gain_low": fmt(float(np.percentile(gains, 2.5))),
                        "gain_high": fmt(float(np.percentile(gains, 97.5)))})
        return out

    pooled = summarise(scored, "all eligible tokens", "sample")
    pooled += summarise([s for s in scored if not s[0]["repeat"]],
                        "left neighbour is not the same or a one-edit spelling", "sample")
    pooled += summarise([s for s in scored if s[0]["position"] == "after a clear space"],
                        "after a clear space only", "sample")
    by_quire, by_hand = [], []
    for quire in sorted({r["quire"] for r, _ in scored}):
        rows = [s for s in scored if s[0]["quire"] == quire]
        hands = "+".join(sorted({r["hand"] for r, _ in rows}))
        languages = "+".join(sorted({r["language"] for r, _ in rows}))
        for row in summarise(rows, quire, "quire"):
            if row["model"] in ("+position", "+neighbour", "+line above"):
                by_quire.append({**row, "quire_number": ord(quire) - 64, "hands": hands, "languages": languages})
    for hand in sorted({r["hand"] for r, _ in scored}):
        rows = [s for s in scored if s[0]["hand"] == hand]
        if len(rows) >= 100:
            by_hand += [row for row in summarise(rows, hand, "hand") if row["model"] == "+line above"]
    return pooled, by_quire, by_hand


def effects(edition, records):
    """Fitted log-odds shifts on the whole text, for reading the model."""
    rates = Rates(records)
    train = [r for r in records if rates.eligible(r["base"])]
    weights = fit(train, rates, 4)
    names = ([f"position: {p}" for p in POSITIONS]
             + [f"after a clear space, left neighbour ends in {e}" for e in ENDINGS]
             + [f"after a doubtful space, left neighbour ends in {e}" for e in ENDINGS]
             + [f"line start, line above opens with {a}" for a in ABOVE])
    counts = Counter(j for r in train for j in features(r, 4))
    table = [{"edition": edition, "term": name, "tokens": counts[j], "log_odds_shift": fmt(weights[j], 3)}
             for j, name in enumerate(names)]
    return table, rates, weights


def labels(edition, pages, rates, weights):
    """Score isolated labels as if they stood in each paragraph context."""
    tokens = []
    for page in pages:
        for locus in page.loci:
            if locus.kind in LABELS and locus.tokens and locus.tokens[0].clean:
                base = base_of(locus.tokens[0].text)
                if base and rates.eligible(base):
                    tokens.append({"q": locus.tokens[0].text.startswith("q"), "base": base,
                                   "language": page.language or "none"})
    out = []
    guesses = (("paragraph start", "none", "none"), ("line start", "none", "none"),
               ("after a drawing", "none", "none"), ("after a clear space", "n", "none"),
               ("after a clear space", "y", "none"))
    for position, ending, above in guesses:
        probs, losses = [], []
        for t in tokens:
            record = {**t, "position": position, "ending": ending, "above": above}
            p = predict(record, rates, {4: weights}, 4)
            probs.append(p)
            losses.append(loss(t["q"], p))
        name = position if ending == "none" else f"{position}, left neighbour ends in {ending}"
        out.append({"edition": edition, "labels_scored_as": name, "labels": len(tokens),
                    "observed_with_q": sum(t["q"] for t in tokens),
                    "expected_with_q": fmt(sum(probs), 1), "bits_per_label": fmt(float(np.mean(losses)))})
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--inputs", type=Path)
    parser.add_argument("--output", type=Path, default=Path(__file__).parent)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    pooled, quires, hands, terms, label_rows = [], [], [], [], []
    for edition in ("ZL", "IT"):
        pages = ivtff.load(edition, args.inputs)
        records = collect(pages)
        a, b, c = held_out(edition, records)
        pooled += a
        quires += b
        hands += c
        table, rates, weights = effects(edition, records)
        terms += table
        label_rows += labels(edition, pages, rates, weights)
    write_csv(args.output / "q-held-out.csv", pooled)
    write_csv(args.output / "q-held-out-by-quire.csv", quires)
    write_csv(args.output / "q-held-out-by-hand.csv", hands)
    write_csv(args.output / "q-context-effects.csv", terms)
    write_csv(args.output / "q-labels.csv", label_rows)
    for row in pooled:
        if row["sample"] == "all eligible tokens":
            print(f"{row['edition']} {row['model']:12s} tokens {row['tokens']} bits {row['bits_per_token']} "
                  f"gain {row['gain_over_spelling']} [{row['gain_low']}, {row['gain_high']}]")


if __name__ == "__main__":
    main()
