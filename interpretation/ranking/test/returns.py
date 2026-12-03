"""Compare word reappearances at lag two within and across explicitly marked paragraphs."""

import argparse
import csv
import random
import statistics
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "text-analysis"))
from boundaries import ivtff

SEED = 2026120102
SHIFTS = 4999
REPLICAS = 199
mean = statistics.mean


@dataclass
class Block:
    scope: str
    panel: str
    leaf: str
    lines: tuple
    words: tuple
    paragraph: tuple
    windows: tuple
    within: tuple


def build_block(scope, page, lines, census):
    openings = [i for i, l in enumerate(lines) if l.tokens[0].para_start]
    closings = [i for i, l in enumerate(lines) if l.tokens[-1].para_end]
    if not openings or not closings or openings[0] > closings[-1]:
        return
    lines = tuple(lines[openings[0] : closings[-1] + 1])
    words = tuple(tuple(t.text if t.clean else None for t in l.tokens) for l in lines)
    para = []
    p = 0
    for l in lines:
        if l.tokens[0].para_start:
            p += 1
        para.append(p)
    indexes = []
    within = []
    for i in range(len(lines) - 2):
        census["three_line_windows_in_complete_paragraph_blocks"] += 1
        if (
            min(
                sum(w is not None for w in row[1:-1])
                for row in (words[i], words[i + 2])
            )
            < 3
        ):
            continue
        diff = para[i + 2] - para[i]
        if diff > 1:
            continue
        indexes.append(i)
        within.append(diff == 0)
    census["usable_windows_before_mixed_block_requirement"] += len(indexes)
    if not any(within) or all(within):
        return
    census["informative_blocks"] += 1
    census["within_windows"] += sum(within)
    census["across_windows"] += len(within) - sum(within)
    return Block(
        scope,
        page.name,
        page.leaf,
        tuple(l.ident for l in lines),
        words,
        tuple(para),
        tuple(indexes),
        tuple(within),
    )


def corpus(edition):
    raw = ivtff.read_bytes(ivtff.EDITIONS[edition])
    drawings = set()
    for line in raw.splitlines():
        m = ivtff.LOCUS.match(line)
        if m and ("<->" in m[5] or "<~>" in m[5]):
            drawings.add(f"{m[1]}.{m[2]}")
    data = defaultdict(list)
    counts = defaultdict(Counter)
    for page in ivtff.parse(raw):
        scope = "quire 20" if page.quire == "T" else "other quires"
        run = []

        def emit():
            if run:
                b = build_block(scope, page, run, counts[scope])
                if b is not None:
                    data[scope].append(b)
            run.clear()

        for l in page.loci:
            if l.kind not in ("P0", "P1") or not l.tokens:
                emit()
                continue
            counts[scope]["source_prose_lines"] += 1
            if (
                l.ident in drawings
                or any(t.para_start for t in l.tokens[1:])
                or any(t.para_end for t in l.tokens[:-1])
            ):
                emit()
                continue
            if run and (
                run[-1].number + 1 != l.number
                or run[-1].hand != l.hand
                or run[-1].tokens[-1].para_end != l.tokens[0].para_start
            ):
                emit()
            run.append(l)
        emit()
    return data, counts


def scores(b, words, edition="", audit=None):
    inside = [Counter(w for w in l[1:-1] if w is not None) for l in words]
    anywhere = [set(l) for l in words]
    y = []
    for pos, within in zip(b.windows, b.within):
        left, right = inside[pos], inside[pos + 2]
        recover = (left.keys() & right.keys()) - anywhere[pos + 1]
        support = sum(left[w] * right[w] for w in recover)
        n = sum(left.values()) * sum(right.values())
        y.append(support / n)
        if audit is not None:
            audit.append(
                dict(
                    edition=edition,
                    scope=b.scope,
                    panel=b.panel,
                    leaf=b.leaf,
                    first=b.lines[pos],
                    intervening=b.lines[pos + 1],
                    third=b.lines[pos + 2],
                    within=int(within),
                    available_position_pairs=n,
                    matching_position_pairs=support,
                    returned_forms=" ".join(sorted(recover)),
                )
            )
    return y


def effect(y, flags):
    nw = sum(flags)
    inside = sum(v for v, f in zip(y, flags) if f)
    return inside / nw - (sum(y) - inside) / (len(y) - nw)


def leaf_effects(blocks, all_scores):
    grouped = defaultdict(list)
    for b, y in zip(blocks, all_scores):
        grouped[b.leaf].append(effect(y, b.within))
    return {leaf: mean(vals) for leaf, vals in grouped.items()}


def shifted(blocks, all_scores):
    grouped = defaultdict(list)
    for b, y in zip(blocks, all_scores):
        f = b.within
        offsets = [effect(y, f[k:] + f[:k]) for k in range(len(f))]
        grouped[b.leaf].append(offsets)
    rng = random.Random(SEED)
    samples = []
    for _ in range(SHIFTS):
        vals = []
        for blocks_by_leaf in grouped.values():
            q = rng.random()
            vals.append(
                sum(s[int(q * len(s))] for s in blocks_by_leaf) / len(blocks_by_leaf)
            )
        samples.append(sum(vals) / len(vals))
    return samples


def copy(b, rng):
    pool = [w for line in b.words for w in line if w is not None]
    prev = []
    generated = []
    for line in b.words:
        g = []
        for observed in line:
            if observed is None:
                g.append(None)
            elif prev and rng.getrandbits(1):
                g.append(rng.choice(prev))
            else:
                g.append(rng.choice(pool))
        generated.append(g)
        prev = [w for w in g if w is not None]
    return generated


def limits(samples):
    s = sorted(samples)
    return [
        round(100 * x, 6)
        for x in (s[int(0.025 * len(s))], mean(s), s[int(0.975 * len(s))])
    ]


def write(path, rows):
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)


def run(out):
    summary = []
    controls = []
    details = []
    leafrows = []
    coverage = []
    for edition in ("IT", "ZL"):
        data, counts = corpus(edition)
        for scope in ("quire 20", "other quires"):
            blocks = data[scope]
            count = counts[scope]
            coverage.append(dict(edition=edition, scope=scope, **count))
            all_y = [scores(b, b.words, edition, details) for b in blocks]
            by_leaf = leaf_effects(blocks, all_y)
            obs = mean(by_leaf.values())
            null = shifted(blocks, all_y)
            lo, mid, hi = limits(null)
            rng = random.Random(SEED + 1)
            vals = list(by_leaf.values())
            bootstrap = [
                sum(rng.choice(vals) for _ in vals) / len(vals) for _ in range(SHIFTS)
            ]
            blo, _, bhi = limits(bootstrap)
            for leaf, x in by_leaf.items():
                these = [b for b in blocks if b.leaf == leaf]
                leafrows.append(
                    dict(
                        edition=edition,
                        scope=scope,
                        leaf=leaf,
                        blocks=len(these),
                        panels=" ".join(dict.fromkeys(b.panel for b in these)),
                        effect_pp=round(100 * x, 6),
                    )
                )
            ge = sum(x >= obs - 1e-14 for x in null)
            group_rates = defaultdict(lambda: defaultdict(list))
            for b, y in zip(blocks, all_y):
                for flag in (True, False):
                    group_rates[flag][b.leaf].append(
                        mean(v for v, f in zip(y, b.within) if f == flag)
                    )
            rates = {
                f: round(100 * mean([mean(x) for x in per_leaf.values()]), 6)
                for f, per_leaf in group_rates.items()
            }
            summary.append(
                dict(
                    edition=edition,
                    scope=scope,
                    panels=len({b.panel for b in blocks}),
                    physical_leaves=len(by_leaf),
                    blocks=len(blocks),
                    within_windows=count["within_windows"],
                    across_windows=count["across_windows"],
                    within_pct=rates[True],
                    across_pct=rates[False],
                    within_minus_across_pp=round(100 * obs, 6),
                    positive_leaves=sum(x > 1e-14 for x in vals),
                    leaf_bootstrap_low_pp=blo,
                    leaf_bootstrap_high_pp=bhi,
                    shift_low_pp=lo,
                    shift_mean_pp=mid,
                    shift_high_pp=hi,
                    shifts=SHIFTS,
                    shift_at_least_observed=ge,
                    shift_upper_p=round((ge + 1) / (SHIFTS + 1), 6),
                )
            )
            if scope == "quire 20":
                planted = []
                for b in blocks:
                    synth = [
                        [
                            f"topic{b.paragraph[i]}-{i % 2}" if w is not None else None
                            for w in row
                        ]
                        for i, row in enumerate(b.words)
                    ]
                    planted.append(scores(b, synth))
                planted_effect = mean(leaf_effects(blocks, planted).values())
                assert abs(planted_effect - 1) < 1e-12
                rng = random.Random(SEED + 2)
                copies = [
                    mean(
                        leaf_effects(
                            blocks, [scores(b, copy(b, rng)) for b in blocks]
                        ).values()
                    )
                    for _ in range(REPLICAS)
                ]
                clo, cmid, chi = limits(copies)
                ge = sum(x >= obs - 1e-14 for x in copies)
                controls.append(
                    dict(
                        edition=edition,
                        scope=scope,
                        observed_pp=round(100 * obs, 6),
                        positive_fixture_pp=round(100 * planted_effect, 6),
                        copy_replicas=REPLICAS,
                        copy_low_pp=clo,
                        copy_mean_pp=cmid,
                        copy_high_pp=chi,
                        copy_at_least_observed=ge,
                        copy_upper_rank=round((1 + ge) / (1 + REPLICAS), 6),
                    )
                )
    for name, rows in (
        ("summary", summary),
        ("controls", controls),
        ("coverage", coverage),
        ("leaves", leafrows),
        ("windows", details),
    ):
        write(out / (name + ".csv"), rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE)
    out = parser.parse_args().output
    out.mkdir(parents=True, exist_ok=True)
    run(out)
