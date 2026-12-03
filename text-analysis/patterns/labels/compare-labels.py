"""Find exact twice-occurring forms shared by illustrated labels and test a panel-local null.

Run with Python 3.10+: python compare-labels.py [--inputs /path/to/transcriptions]
The shared corpus reader verifies the bytes against the project's pinned SHA256s.
"""

import argparse
import csv
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

CORPUS = Path(__file__).resolve().parents[2] / "corpus"
sys.dont_write_bytecode = True
sys.path.insert(0, str(CORPUS))
from analyze import LOCUS, PAGE, SECTIONS, SOURCES, read_source

VISUAL = {
    "f80r.4": "Upper row of standing figures, writing near the crowned figure.",
    "f99r.12": "Fragment 77, a brown tapering tuft with fine projecting strokes in row two.",
    "f67r2.62": "One of twelve interior sector labels next to moon-like faces.",
    "f77v.4": "Writing within the right-hand channel of the connected tub/tube drawing across the top.",
    "f72r1.8": "Star-bearing figure label, outer band of the red Taurus, near 3:30.",
    "f72r2.7": "Star-bearing figure label, second ring of Gemini, near 10:00.",
}
SCANS = {"f80r": 145, "f99r": 175, "f67r2": 121, "f77v": 140, "f72r1": 130, "f72r2": 130}


def load_tokens(name, inputs, join_uncertain):
    sections = {}
    records = []
    for line in read_source(name, inputs).splitlines():
        if header := PAGE.match(line):
            panel, attributes = header.groups()
            sections[panel] = re.search(r"\$I=(.)", attributes)[1]
        if not (locus := LOCUS.match(line)):
            continue
        panel, number, position, kind, raw = locus.groups()
        if position == "!":
            continue
        raw = raw.replace("<->", ".").replace("<~>", ".")
        raw = re.sub(r"<[^>]*>", "", raw)
        raw = raw.replace(",", "" if join_uncertain else ".")
        tokens = [token for token in raw.split(".") if token]
        for token in tokens:
            if re.fullmatch(r"[a-z]{4,}", token):
                label = kind.startswith("L") and len(tokens) == 1
                records.append((token, panel, f"{panel}.{number}", kind, label))
    return records, sections


def evaluate(records, sections, repetitions):
    # Form list is screened across the complete edition, before matching illustrations.
    occurrences = defaultdict(list)
    groups = defaultdict(list)
    flags = set()
    for index, (form, panel, locus, kind, label) in enumerate(records):
        occurrences[form].append(index)
        # Retain location, two-letter prefix, and exact written length.
        groups[panel, form[:2], len(form)].append(index)
        if label:
            flags.add(index)

    candidates = {}
    observed_labels = {}
    for form, indices in occurrences.items():
        if len(indices) != 2:
            continue
        a, b = indices
        panel_a, panel_b = records[a][1], records[b][1]
        if panel_a == panel_b:
            continue
        if a in flags and b in flags:
            observed_labels[form] = [records[a], records[b]]
        if sections[panel_a] != sections[panel_b]:
            candidates[form] = (a, b)

    observed = sum(a in flags and b in flags for a, b in candidates.values())
    # Sample the manuscript-wide screen, not a per-pair p-value. Retain rare
    # forms and the number of label positions per stratum. Only membership in
    # relevant strata affects the statistic.
    active = {i for indices in candidates.values() for i in indices}
    constants = set()
    pools = []
    for group in groups.values():
        marked = sum(index in flags for index in group)
        if marked == 0 or not any(index in active for index in group):
            continue
        if marked == len(group):
            constants.update(group)
        else:
            pools.append((group, marked))
    rng = random.Random(11402)
    null = []
    for _ in range(repetitions):
        test = constants.copy()
        for group, marked in pools:
            test.update(rng.sample(group, marked))
        null.append(sum(a in test and b in test for a, b in candidates.values()))
    summary = dict(clean_tokens_min_four=len(records), single_token_label_loci_min_four=len(flags),
                   doubletons_across_different_sections=len(candidates),
                   observed_cross_section_label_pairs=observed,
                   mean_shuffled_pairs=round(mean(null), 4), shuffled_min=min(null),
                   shuffled_max=max(null),
                   upper_tail_mc=round((1+sum(x >= observed for x in null))/(1+len(null)), 5),
                   shuffles=repetitions)
    return observed_labels, summary


def write(path, records):
    with path.open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inputs', type=Path)
    parser.add_argument('--output', type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument('--shuffles', type=int, default=10000)
    args = parser.parse_args()
    if args.shuffles < 1:
        parser.error('shuffles must be positive')
    args.output.mkdir(parents=True, exist_ok=True)
    catalogues = {}
    summaries = []
    for name in SOURCES:
        for join in ([False, True] if name.startswith("ZL") else [False]):
            condition = name + (" / join uncertain spaces" if join else " / split spaces")
            tokens, sections = load_tokens(name, args.inputs, join)
            hits, stats = evaluate(tokens, sections, args.shuffles)
            catalogues[condition] = hits
            summaries.append(dict(transcription_spacing=condition, **stats))
    rows = []
    all_forms = sorted(set.union(*(set(hits) for hits in catalogues.values())))
    for form in all_forms:
        for edition, hits in catalogues.items():
            for token, panel, locus, kind, label in hits.get(form, []):
                rows.append(dict(form=form, edition=edition, admissions="two clean corpus occurrences, each a one-token label locus, on different panels",
                                 locus=locus, locus_type=kind, illustration=SECTIONS[sections[panel]],
                                 scan=SCANS.get(panel,""), visual_check=VISUAL.get(locus,"")))
    write(args.output / 'doubletons.csv', rows)
    write(args.output / 'matched-control.csv', summaries)


if __name__ == '__main__':
    main()
