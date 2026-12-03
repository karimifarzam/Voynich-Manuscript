"""Match anonymous immediate-neighbor profiles to six held-out Latin word identities."""

import argparse
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "text-analysis/boundaries"))
import common
import ivtff

PROBES = ("et", "in", "non", "ad", "de", "est")
DRAWS = 999
SEED = 640298


def masked_sequences(sequences, salt):
    keys = {}
    encoded = []
    for seq in sequences:
        row = []
        for word in seq:
            if word not in keys:
                keys[word] = sha256(f"{salt}|{word}".encode()).hexdigest()[:20]
            row.append(keys[word])
        encoded.append(row)
    if len(set(keys.values())) != len(keys):
        raise ValueError("Duplicate opaque identity")
    return encoded, keys


def rank_bins(counts):
    frequency_sizes = Counter(counts.values())
    bins = {}
    preceding = 0
    for count, size in sorted(frequency_sizes.items(), reverse=True):
        rank = preceding + (size + 1) / 2
        bins[count] = 5 if count == 1 else sum(rank > limit for limit in (1, 4, 15, 50))
        preceding += size
    return {word: bins[count] for word, count in counts.items()}


@dataclass
class Corpus:
    counts: Counter
    candidates: list
    log_freq: dict
    profile: dict
    keys: dict
    name: str


def describe(sequences, name):
    rows, keys = masked_sequences(sequences, name)
    counts = Counter(w for row in rows for w in row)
    bins = rank_bins(counts)
    directions = {w: np.zeros((2, 6)) for w in counts}
    for row in rows:
        for left, right in zip(row, row[1:]):
            directions[left][1, bins[right]] += 1
            directions[right][0, bins[left]] += 1
    background = sum(directions.values())
    background /= background.sum(axis=1, keepdims=True)
    profiles = {}
    for word, observed in directions.items():
        smoothed = observed + 4 * background
        profiles[word] = np.sqrt(smoothed / smoothed.sum(axis=1, keepdims=True))
    candidates = sorted(
        (w for w in counts if counts[w] >= 4), key=lambda w: (-counts[w], w)
    )[:40]
    return Corpus(
        counts,
        candidates,
        {w: np.log(n / counts.total()) for w, n in counts.items()},
        profiles,
        keys,
        name,
    )


def manuscript(edition, inputs, parity):
    for page, locus, _ in ivtff.paragraph_lines(ivtff.load(edition, inputs)):
        if len(page.quire) != 1 or (ord(page.quire) - 64) % 2 != parity:
            continue
        run = []
        for token in locus.tokens:
            if not token.clean or token.sep == "-":
                if run:
                    yield run
                run = []
            if token.clean:
                run.append(token.text)
        if run:
            yield run


def scores(source, target, rule):
    distances = np.empty((len(PROBES), len(target.candidates)))
    for i, probe in enumerate(PROBES):
        key = source.keys[probe]
        for j, candidate in enumerate(target.candidates):
            if rule == "ordered context":
                difference = source.profile[key] - target.profile[candidate]
                distances[i, j] = (difference**2).sum() / 4
            else:
                distances[i, j] = abs(source.log_freq[key] - target.log_freq[candidate])
    return distances


def known_ranks(positions, ranks):
    return np.array(
        [ranks[i, j] if j >= 0 else np.inf for i, j in enumerate(positions)]
    )


def compare(source, target, known, rankings, summaries, details):
    decipher = {code: word for word, code in target.keys.items()}
    for rule in ("ordered context", "frequency only"):
        distance = scores(source, target, rule)
        # Compare every candidate with every other in the same row, including ties.
        less = distance[:, None, :] < distance[:, :, None]
        equal = distance[:, None, :] == distance[:, :, None]
        ranks = 1 + less.sum(axis=2) + (equal.sum(axis=2) - 1) / 2
        for i, probe in enumerate(PROBES):
            for k, j in enumerate(
                sorted(
                    range(len(target.candidates)),
                    key=lambda j: (distance[i, j], target.candidates[j]),
                )[:3],
                1,
            ):
                key = target.candidates[j]
                rankings.append(
                    dict(
                        corpus=target.name,
                        rule=rule,
                        probe=probe,
                        place=k,
                        candidate=decipher[key],
                        count=target.counts[key],
                        distance=f"{distance[i, j]:.6f}",
                    )
                )
        if not known:
            continue
        indexes = {code: i for i, code in enumerate(target.candidates)}
        truth = [indexes.get(target.keys.get(w), -1) for w in PROBES]
        observed = known_ranks(truth, ranks)
        for w, j, rank in zip(PROBES, truth, observed):
            details.append(
                dict(
                    corpus=target.name,
                    rule=rule,
                    probe=w,
                    count=target.counts[target.keys.get(w)],
                    rank=f"{rank:g}" if j >= 0 else "outside",
                    pool=len(indexes),
                )
            )
        mrr = np.mean(1 / observed)
        for block in [len(indexes), 10]:
            rng = np.random.default_rng(SEED)
            null = []
            for _ in range(DRAWS):
                idx = np.concatenate(
                    [
                        rng.permutation(np.arange(n, min(n + block, len(indexes))))
                        for n in range(0, len(indexes), block)
                    ]
                )
                permuted = known_ranks([idx[j] if j >= 0 else -1 for j in truth], ranks)
                null.append(np.mean(1 / permuted))
            summaries.append(
                dict(
                    corpus=target.name,
                    rule=rule,
                    ranks_per_shuffle_block=block,
                    total_tokens=target.counts.total(),
                    types=len(target.counts),
                    pool=len(indexes),
                    present=sum(j >= 0 for j in truth),
                    first=int((observed == 1).sum()),
                    top_five=int((observed <= 5).sum()),
                    mrr=f"{mrr:.5f}",
                    null_95th=f"{np.percentile(null, 95):.5f}",
                    p_ge=f"{(1 + sum(x >= mrr for x in null)) / (DRAWS + 1):.4f}",
                )
            )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE)
    parser.add_argument("--inputs", type=Path, default=ivtff.DEFAULT_INPUTS)
    args = parser.parse_args()
    texts = [
        json.loads(line)
        for line in (ROOT / "inputs/latin/sections.jsonl").read_text().splitlines()
    ]
    alberti = [r["words"].split() for r in texts if r["work"] == "De pictura"]
    peter = [r["words"].split() for r in texts if r["work"] == "De balneis Puteolanis"]
    source = describe(alberti[::2], "Alberti odd")
    targets = [
        (describe(alberti[1::2], "Alberti even"), True),
        (describe(peter, "De balneis"), True),
    ]
    for edition in ("IT", "ZL"):
        for parity in (0, 1):
            name = f"{edition} {'odd' if parity else 'even'}"
            targets.append(
                (describe(manuscript(edition, args.inputs, parity), name), False)
            )
    rankings, summaries, details = [], [], []
    for target, known in targets:
        compare(source, target, known, rankings, summaries, details)
    args.output.mkdir(parents=True, exist_ok=True)
    for filename, rows in (
        ("rankings.csv", rankings),
        ("calibration.csv", summaries),
        ("known-answers.csv", details),
    ):
        common.write_csv(args.output / filename, rows)


if __name__ == "__main__":
    main()
