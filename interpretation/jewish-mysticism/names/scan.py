"""Test the fixed order of the 72 three-letter Names against ordered diagram captions."""

import argparse
import csv
import random
import statistics
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "text-analysis"))
sys.path.insert(0, str(ROOT / "interpretation/sefer-ha-razim/text"))
from boundaries import ivtff
from bands import layout

VIEWS = (
    ("ZL", False, True),
    ("IT", False, True),
    ("ZL", True, True),
    ("ZL", False, False),
    ("IT", False, False),
    ("ZL", True, False),
)
PLACEMENTS = ("whole", "prefix", "suffix")
BLOCK = ()  # a securely read but incompatible caption, distinct from None (missing).
SEED = 2026120172
FINAL = str.maketrans("ךםןףץ", "כמנפצ")


def view_name(view):
    edition, joined, grouped = view
    return f"{edition} {'joined' if joined else 'split'} {'grouped' if grouped else 'constituent'}"


def derive():
    with (HERE / "verses.csv").open() as f:
        verses = [
            r["hebrew_consonants_source_order"].translate(FINAL)
            for r in csv.DictReader(f)
        ]
    assert len(verses) == 3 and all(len(v) == 72 for v in verses)
    names = ["".join(t) for t in zip(verses[0], verses[1][::-1], verses[2])]
    assert names[:3] == ["והו", "ילי", "סיט"]
    return names


def project(words, placement):
    if words is None:
        return None
    if placement == "whole":
        return words[0] if len(words) == 1 and len(words[0]) == 3 else BLOCK
    if placement == "prefix":
        return words[0][:3] if len(words[0]) >= 3 else BLOCK
    return words[-1][-3:] if len(words[-1]) >= 3 else BLOCK


@dataclass
class Series:
    view: int
    domain: str
    group: str
    placement: str
    loci: tuple
    triples: tuple


def series_for_view(vi):
    edition, joined, grouped = VIEWS[vi]
    rings = layout()
    registers = [("zodiac figures", f"{p} {b}", loci) for (p, b), loci in rings.items()]
    readings = {}
    for p in ivtff.load(edition):
        astro = p.name in ("f68r1", "f68r2")
        loci = []
        for line in p.loci:
            if not (line.kind == "Lz" or (astro and line.kind == "Ls")):
                continue
            if astro and line.kind == "Ls":
                loci.append(line.ident)
            tokens = line.tokens
            readings[line.ident] = None
            if not tokens or any(not t.clean for t in tokens):
                continue
            words = []
            for tok in tokens:
                if joined and tok.sep == ",":
                    words[-1] += tok.text
                else:
                    words.append(tok.text)
            readings[line.ident] = [
                tuple(ivtff.UNIT.findall(w) if grouped else w) for w in words
            ]
        if astro:
            registers.append(("star fields", p.name, loci))
    for domain, group, loci in registers:
        for placement in PLACEMENTS:
            triples = tuple(
                project(readings[l] if l else None, placement) for l in loci
            )
            yield Series(
                vi,
                domain,
                group,
                placement,
                tuple(l or "(unlabeled figure)" for l in loci),
                triples,
            )


def signature(groups):
    # The canonical pattern of the entire string enforces a bijection on its observed alphabet.
    alphabet = {}
    return bytes(
        alphabet.setdefault(sign, len(alphabet)) for triple in groups for sign in triple
    )


class Indices:
    def __init__(self, series):
        self.series = series
        self.cache = {}

    def get(self, n):
        if n not in self.cache:
            masks = defaultdict(dict)
            records = defaultdict(lambda: defaultdict(list))
            for si, s in enumerate(self.series):
                for width in (n, n + 1):
                    for a in range(len(s.triples) - width + 1):
                        block = s.triples[a : a + width]
                        if (
                            BLOCK in block
                            or block[0] is None
                            or block[-1] is None
                            or block.count(None) != width - n
                        ):
                            continue
                        for backward in (False, True):
                            order = block[::-1] if backward else block
                            hole = order.index(None) if None in order else -1
                            clean = tuple(g for g in order if g is not None)
                            for flip in (False, True):
                                pat = signature((g[::-1] if flip else g) for g in clean)
                                lookup = masks[hole]
                                lookup[pat] = lookup.get(pat, 0) | (1 << s.view)
                                records[hole][pat].append(
                                    (si, a, width, backward, flip)
                                )
            self.cache[n] = (masks, records)
        return self.cache[n]


def source_windows(names, n, holes):
    for hole in holes:
        length = n + int(hole >= 0)
        for start in range(len(names) - length + 1):
            window = names[start : start + length]
            if hole >= 0:
                window = window[:hole] + window[hole + 1 :]
            yield hole, start, signature(window)


def search(names, ix, detail=False):
    maxima = defaultdict(int)
    ties = defaultdict(int)
    examples = defaultdict(list)
    n = 1
    while True:
        masks, records = ix.get(n)
        matched = False
        for hole, start, pat in source_windows(names, n, masks):
            bits = masks[hole].get(pat, 0)
            if not bits:
                continue
            matched = True
            missing_modes = (
                ("up to one gap",) if hole >= 0 else ("strict", "up to one gap")
            )
            for vi in range(len(VIEWS)):
                if bits & (1 << vi):
                    for mode in missing_modes:
                        maxima[vi, mode] = n
            if detail:
                for si, a, width, backward, flip in records[hole][pat]:
                    s = ix.series[si]
                    for mode in missing_modes:
                        k = (s.view, mode, s.domain, s.placement)
                        if n > maxima[k]:
                            maxima[k] = n
                            ties[k] = 0
                            examples[k] = []
                        ties[k] += 1
                        if len(examples[k]) < 3:
                            examples[k].append(
                                (si, a, width, backward, flip, hole, start)
                            )
        if not matched:
            return maxima, ties, examples
        n += 1


def fixtures(names):
    # Recode seven authentic names beginning at a fixed nonzero source index.
    original = names[9:16]
    key = {c: str(i) for i, c in enumerate(sorted(set("".join(original))))}
    encoded = [tuple(key[c] for c in name) for name in original]
    assert signature(("ABA", "BCD")) != signature(("xyx", "yxy"))
    results = []
    for title, placement, reverse, missing, expected in [
        ("whole", "whole", False, False, 7),
        ("fixed prefix", "prefix", False, False, 7),
        ("fixed suffix", "suffix", False, False, 7),
        ("reverse order and reverse each name", "whole", True, False, 7),
        ("one genuinely missing middle site", "whole", False, True, 6),
    ]:
        order = [g[::-1] for g in encoded[::-1]] if reverse else encoded[:]
        if missing:
            order[3] = None
        labels = []
        for g in order:
            if g is None:
                labels.append(None)
            else:
                word = (
                    g + ("extra",)
                    if placement == "prefix"
                    else ("extra",) + g
                    if placement == "suffix"
                    else g
                )
                labels.append(project([word], placement))
        seq = Series(
            0, "fixture", "fixture", placement, tuple(map(str, range(7))), tuple(labels)
        )
        m, _, _ = search(names, Indices([seq]))
        assert m[0, "up to one gap"] == expected
        if missing:
            assert m[0, "strict"] == 3
        results.append(
            dict(
                fixture=title,
                strict=m[0, "strict"],
                up_to_one_gap=m[0, "up to one gap"],
            )
        )
    assert signature(("ABA",)) == signature(("xyx",)) and signature(
        ("BCD",)
    ) == signature(("yzq",))
    assert signature(("ABA", "BCD")) != signature(("xyx", "xzq"))
    results.append(
        dict(
            fixture="same-shaped individual names, inconsistent shared key",
            strict="reject",
            up_to_one_gap="reject",
        )
    )
    return results


def write(out, name, rows):
    with (out / name).open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)


def run(out, draws):
    names = derive()
    write(out, "names.csv", [dict(position=i, name=n) for i, n in enumerate(names, 1)])
    write(out, "fixtures.csv", fixtures(names))
    seqs = [s for i in range(len(VIEWS)) for s in series_for_view(i)]
    coverage = [
        dict(
            view=view_name(VIEWS[s.view]),
            domain=s.domain,
            register=s.group,
            placement=s.placement,
            sites=len(s.loci),
            available=sum(bool(g) for g in s.triples),
            incompatible=sum(g == BLOCK for g in s.triples),
            missing=s.triples.count(None),
        )
        for s in seqs
    ]
    write(out, "coverage.csv", coverage)
    ix = Indices(seqs)
    actual, ties, examples = search(names, ix, detail=True)
    details = []
    for (vi, mode, domain, place), ex in sorted(examples.items()):
        for si, a, width, backward, flip, hole, start in ex:
            s = seqs[si]
            loci = s.loci[a : a + width]
            tri = s.triples[a : a + width]
            if backward:
                loci, tri = loci[::-1], tri[::-1]
            target = " / ".join(
                "-" if g is None else ".".join(g[::-1] if flip else g) for g in tri
            )
            details.append(
                dict(
                    view=view_name(VIEWS[vi]),
                    missing_mode=mode,
                    domain=domain,
                    placement=place,
                    matched_names=actual[vi, mode, domain, place],
                    tied_alignments=ties[vi, mode, domain, place],
                    hebrew_start=start + 1,
                    hebrew_finish=start + width,
                    names=" ".join(names[start : start + width]),
                    register=s.group,
                    loci=" | ".join(loci),
                    oriented_eva=target,
                    opposite_register_direction=int(backward),
                    opposite_internal_direction=int(flip),
                    missing_source_position=start + hole + 1 if hole >= 0 else "",
                )
            )
    write(out, "examples.csv", details)
    rng = random.Random(SEED)
    null = defaultdict(list)
    for _ in range(draws):
        shuffled = names[:]
        rng.shuffle(shuffled)
        dist, _, _ = search(shuffled, ix)
        for i in range(len(VIEWS)):
            for mode in ("strict", "up to one gap"):
                null[i, mode].append(dist[i, mode])
    summary = []
    for (vi, mode), scores in null.items():
        scores.sort()
        obs = actual[vi, mode]
        summary.append(
            dict(
                view=view_name(VIEWS[vi]),
                missing_mode=mode,
                observed_max=obs,
                null_low=scores[int(0.025 * draws)],
                null_median=statistics.median(scores),
                null_high=scores[int(0.975 * draws)],
                shuffles_at_least_observed=sum(v >= obs for v in scores),
                upper_p=round((1 + sum(v >= obs for v in scores)) / (draws + 1), 4),
                shuffles=draws,
                null_histogram=" ".join(
                    f"{k}:{v}" for k, v in sorted(Counter(scores).items())
                ),
            )
        )
    write(out, "summary.csv", summary)
    strata = []
    for vi in range(len(VIEWS)):
        for mode in ("strict", "up to one gap"):
            for domain in ("star fields", "zodiac figures"):
                for place in PLACEMENTS:
                    k = (vi, mode, domain, place)
                    strata.append(
                        dict(
                            view=view_name(VIEWS[vi]),
                            missing_mode=mode,
                            domain=domain,
                            placement=place,
                            observed_max=actual[k],
                            alignments_at_max=ties[k],
                        )
                    )
    write(out, "strata.csv", strata)


if __name__ == "__main__":
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument("--output", type=Path, default=HERE)
    arg.add_argument("--draws", type=int, default=999)
    opts = arg.parse_args()
    if opts.draws < 1:
        arg.error("draws must be positive")
    opts.output.mkdir(parents=True, exist_ok=True)
    run(opts.output, opts.draws)
