"""Fit four Hebrew ritual plant names to complete Voynich botanical captions."""

import argparse
import csv
import itertools
import random
import re
import statistics
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "text-analysis/corpus"))
from analyze import LOCUS, PAGE, SOURCES, read_source  # noqa: E402

FINALS = str.maketrans("ךםןףץ", "כמנפצ")
BENCH = "c[kptf]h|ch|sh"
SIGNS = {"EVA": "[a-z]", "benches": BENCH + "|[a-z]", "benches+runs": BENCH + "|e+|i+|[a-z]"}
ROW99 = [(2, 14), (20, 27), (33, 40), (46, 46)]


@dataclass
class Caption:
    panel: str
    quire: str
    number: int
    loc: str
    raw: str


@dataclass(frozen=True)
class Candidate:
    slot: int
    hebrew: str
    signs: tuple
    mapping: tuple


def inputs(text):
    caps = {}
    for line in text.splitlines():
        if header := PAGE.match(line):
            meta = dict(re.findall(r"\$(\w)=(\S)", header[2]))
        if not (m := LOCUS.match(line)) or meta["I"] not in "HP":
            continue
        page, number, marker, kind, raw = m.groups()
        if kind not in ("Lf", "Lp") or marker == "!":
            continue
        n = int(number)
        start = 6 if (page, n) == ("f99r", 7) else 16 if (page, n) == ("f100r", 18) else n
        if start != n:
            cap = caps[(page, start)]
            cap.raw += "." + raw
            cap.loc += "+" + number
        else:
            assert marker == "@"
            caps[page, n] = Caption(page, meta["Q"], n, f"{page}.{n}", raw)
    return list(caps.values())


def sign_options(raw, policy, admit_unknown=False):
    raw = re.sub(r"<![^>]*>", "", raw).replace("<->", ".").replace("<~>", ".")
    parts = re.split(r"\[([^\[\]]*)\]", raw)
    choices = [p.split(":") if i % 2 else [p] for i, p in enumerate(parts)]
    out = []
    unresolved = False
    for spelling in itertools.product(*choices):
        reading = "".join(spelling).replace("{", "").replace("}", "").replace(",", ".")
        if not re.fullmatch(r"[a-z?.]+" if admit_unknown else r"[a-z.]+", reading):
            unresolved = True
            continue
        tokens = []
        for word in reading.split("."):
            marks = re.findall(SIGNS[policy] + r"|\?", word)
            assert "".join(marks) == word
            tokens.extend(t[0] if policy == "benches+runs" and t[0] in "ei" else t for t in marks)
        if tokens and tuple(tokens) not in out:
            out.append(tuple(tokens))
    return out, unresolved


def vocabulary(rows, kind):
    words = []
    for row in rows:
        if kind == "flexible":
            forms = [row["singular"], row["leviticus"], *filter(None, row["other_forms"].split("|"))]
        else:
            forms = [row[kind]]
        words.append(forms)
    return words


def candidates(options, words, reverse, distinct):
    result = []
    for forms in words:
        choices = []
        for form in forms:
            letters = form.replace(" ", "")
            if not distinct:
                letters = letters.translate(FINALS)
            if reverse:
                letters = letters[::-1]
            for i, readings in enumerate(options):
                for signs in readings:
                    if len(signs) != len(letters):
                        continue
                    pairs = tuple(dict.fromkeys((s, h) for s, h in zip(signs, letters) if s != "?"))
                    if len(pairs) == len({p[0] for p in pairs}) == len({p[1] for p in pairs}):
                        choices.append(Candidate(i, form, signs, pairs))
        result.append(choices)
    return result


def assignments(choices):
    """Enumerate subsets under a shared bijection and save one witness per assignment."""
    found = {}

    def extend(start, chosen, slots, forward, backward):
        for species in range(start, len(choices)):
            for c in choices[species]:
                if c.slot in slots:
                    continue
                if any((a in forward and forward[a] != b) or (b in backward and backward[b] != a)
                       for a, b in c.mapping):
                    continue
                joined = [*chosen, (species, c)]
                assignment = tuple((s, v.slot) for s, v in joined)
                found.setdefault(assignment, joined)
                extend(species + 1, joined, slots | {c.slot},
                       {**forward, **dict(c.mapping)}, {**backward, **{b: a for a, b in c.mapping}})

    extend(0, [], set(), {}, {})
    return found


def groups_for(cap):
    groups = ["all_panels", cap.panel]
    if cap.panel == "f99r":
        for r, (start, end) in enumerate(ROW99, 1):
            if start <= cap.number <= end:
                groups.append("f99r_group_" + str(r))
    return groups


def write(path, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def score(caps, options, uncertain, found, condition, species, summary, examples):
    groups = defaultdict(list)
    membership = [set(groups_for(c)) for c in caps]
    for i, gs in enumerate(membership):
        for g in sorted(gs):
            groups[g].append(i)
    counts, first = defaultdict(Counter), {}
    for assignment, witness in found.items():
        common = set.intersection(*(membership[slot] for _, slot in assignment))
        k = len(assignment)
        for group in common:
            counts[group][k] += 1
            first.setdefault((group, k), witness)
    for group in sorted(groups):
        indices = groups[group]
        best = max(counts[group], default=0)
        nonread = sum(not options[i] for i in indices)
        partial = sum(uncertain[i] for i in indices)
        summary.append(dict(**condition, group=group, captions=len(indices), unreadable=nonread,
                            includes_unreadable_alternative=partial, max_fitted=best,
                            upper_if_fully_unreadable_free=min(4, best + nonread),
                            upper_if_any_unresolved_free=min(4, best + partial),
                            singles=counts[group][1], pairs=counts[group][2],
                            triples=counts[group][3], quartets=counts[group][4]))
        illustrate = best >= 3 or group in ("all_panels", "f99r_group_3", "f102v2")
        if not best or not illustrate:
            continue
        witness = first[group, best]
        key = sorted({pair for _, c in witness for pair in c.mapping})
        examples.append(dict(
            **condition, group=group, size=best,
            species="|".join(species[s] for s, c in witness),
            loci="|".join(caps[c.slot].loc for s, c in witness),
            eva_signs="|".join(" ".join(c.signs) for s, c in witness),
            hebrew_forms="|".join(c.hebrew for s, c in witness),
            key=" ".join(f"{a}={b}" for a, b in key),
        ))


def shuffle_control(caps, options, assignments_set, repetitions, edition):
    # Collapse variants/orientations of the same species-slot tuple before shuffling.
    relevant = {k: [tuple(s for _, s in a) for a in sorted(assignments_set) if len(a) == k]
                for k in (2, 3, 4)}
    panels = [c.panel for c in caps]
    strata = defaultdict(list)
    for i, c in enumerate(caps):
        strata[c.quire, len(options[i][0]) if options[i] else -1].append(i)

    def counts(locations):
        return {k: sum(all(locations[i] == locations[slots[0]] for i in slots[1:])
                       for slots in tuples) for k, tuples in relevant.items()}

    observed = counts(panels)
    null = {k: [] for k in relevant}
    rng = random.Random(681067)
    for _ in range(repetitions):
        locations = panels.copy()
        for slots in strata.values():
            shuffled = [panels[i] for i in slots]
            rng.shuffle(shuffled)
            for i, panel in zip(slots, shuffled):
                locations[i] = panel
        for k, n in counts(locations).items():
            null[k].append(n)
    return [dict(edition=edition, matched_species=k, pooled_assignments=len(relevant[k]),
                 observed_one_panel=observed[k], shuffled_mean=f"{statistics.mean(null[k]):.3f}",
                 shuffled_min=min(null[k]), shuffled_max=max(null[k]),
                 upper_tail=f"{(1 + sum(n >= observed[k] for n in null[k])) / (1 + repetitions):.4f}",
                 shuffles=repetitions, seed=681067) for k in relevant]


def calibration():
    # Known substitution with the labels out of order.
    names = [["אתרוג"], ["לולב"], ["הדס"], ["ערבה"]]
    abc = dict(zip(dict.fromkeys("".join(x[0] for x in names)), "abcdefghijklmnop"))
    labels = [[tuple(abc[ch] for ch in names[i][0])] for i in (2, 0, 3, 1)]
    hits = assignments(candidates(labels, names, False, False))
    assert any(len(a) == 4 for a in hits)
    # Preserve the fourth word's local shape while making one shared-letter constraint fail.
    labels[2] = [("u", "v", "w", "x")]
    assert all(len(a) < 4 for a in assignments(candidates(labels, names, False, False)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE)
    parser.add_argument("--shuffles", type=int, default=999)
    args = parser.parse_args()
    if args.shuffles < 1:
        parser.error("shuffles must be positive")
    calibration()
    with (HERE / "names.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    species = [r["species"] for r in rows]
    assert len(set(species)) == len(species) == 4
    summary, examples, controls, inventory, damaged = [], [], [], [], []
    for filename in SOURCES:
        edition = filename.split("-")[0]
        caps = inputs(read_source(filename, ROOT / "inputs/transcriptions"))
        control_hits = set()
        for policy in SIGNS:
            parsed = [sign_options(c.raw, policy) for c in caps]
            options = [p[0] for p in parsed]
            uncertain = [p[1] for p in parsed]
            if policy == "benches":
                bench_options = options
                for c, (readings, unres) in zip(caps, parsed):
                    inventory.append(dict(edition=edition, panel=c.panel, locus=c.loc, raw=c.raw,
                        bench_readings="|".join(" ".join(x) for x in readings), unresolved=unres))
            for vocabulary_name in ("singular", "leviticus", "flexible"):
                words = vocabulary(rows, vocabulary_name)
                for reverse, distinct in itertools.product((False, True), repeat=2):
                    condition = dict(edition=edition, signs=policy, vocabulary=vocabulary_name,
                                     hebrew_order="reversed" if reverse else "as_spelled",
                                     final_forms="distinct" if distinct else "fold")
                    found = assignments(candidates(options, words, reverse, distinct))
                    score(caps, options, uncertain, found, condition, species, summary, examples)
                    if policy == "benches" and vocabulary_name == "flexible" and not distinct:
                        control_hits.update(a for a in found if len(a) >= 2)
                    if vocabulary_name == "flexible":
                        damaged_caps = [c for c in caps if c.panel == "f102v2"]
                        wildcard_options = [sign_options(c.raw, policy, True)[0] for c in damaged_caps]
                        hits = assignments(candidates(wildcard_options, words, reverse, distinct))
                        sizes = Counter(len(a) for a in hits)
                        damaged.append(dict(**condition, group="f102v2", captions=len(damaged_caps),
                            max_fitted=max(sizes, default=0), triples=sizes[3], quartets=sizes[4]))
        controls += shuffle_control(caps, bench_options, control_hits, args.shuffles, edition)
    args.output.mkdir(parents=True, exist_ok=True)
    for filename, table in [("captions.csv", inventory), ("fits.csv", summary),
                            ("examples.csv", examples), ("shuffle.csv", controls),
                            ("damaged-panel.csv", damaged)]:
        write(args.output / filename, table)


if __name__ == "__main__":
    main()
