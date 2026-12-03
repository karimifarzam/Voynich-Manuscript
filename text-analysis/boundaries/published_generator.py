"""Score the public Voynichizer v21 read-back fixture beside real running text."""
import argparse
from collections import defaultdict
import hashlib
from pathlib import Path
import re

from common import SEED, coupling, edge_rows, fmt, rate_contrast, write_csv
from ivtff import EDITIONS, ROOT, first_unit, last_unit, load

FIXTURE = ROOT / 'inputs' / 'voynichizer' / 'manoscritto_di_prova.txt'
DIGEST = 'a34167c3ef264a098f3359fca255bc707eef7adf4e0edffb3f7556e610b9f22b'
LINE = re.compile(r'(@?)<(f\w+)\.(\d+)> ([a-z]+(?:\.[a-z]+)*)')


def read_fixture():
    data = FIXTURE.read_bytes()
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError('Unexpected upstream test manuscript')
    rows, panels = [], set()
    previous = None
    for text in data.decode('utf-8').splitlines():
        if text.startswith('#') or not text.strip():
            continue
        match = LINE.fullmatch(text)
        if not match:
            raise ValueError(f'Unexpected fixture format: {text[:50]}')
        new_paragraph, panel, line, text_words = match.groups()
        words = text_words.split('.')
        number = int(line)
        if previous and previous[0] == panel:
            if number != previous[1] + 1:
                raise ValueError('Discontinuous line numbering')
            if not new_paragraph:
                rows.append(('line', last_unit(previous[2]), first_unit(words[0]), panel))
        for left, right in zip(words, words[1:]):
            rows.append(('within', last_unit(left), first_unit(right), panel))
        panels.add(panel)
        previous = panel, number, words[-1]
    return rows, panels


def summarize(edition, source, panels):
    groups = defaultdict(list)
    for role, left, right, panel in source:
        if panel not in panels:
            continue
        if role == 'line':
            groups['line within paragraph'].append((left, right, panel))
        if role == 'clear':
            groups['clear within line'].append((left, right, panel))
        if role in ('narrow', 'clear', 'gap', 'within'):
            groups['all within line'].append((left, right, panel))
    for name, items in sorted(groups.items()):
        lefts, rights, strata = zip(*items)
        mi = coupling(lefts, rights, strata, reps=199, seed=SEED)
        q = rate_contrast(items, draws=499, seed=SEED)
        yield dict(edition=edition, boundary=name, pairs=len(items), panels=len(set(strata)),
                   mi_observed=fmt(mi['observed']), mi_page_shuffle=fmt(mi['shuffled']),
                   mi_excess=fmt(mi['excess']), page_shuffle_p=fmt(mi['p']),
                   n_after_y=q['n_after'], n_other=q['n_other'],
                   q_after_y_pct=fmt(100*q['rate_after'],3), q_after_other_pct=fmt(100*q['rate_other'],3),
                   difference_pp=fmt(100*q['difference'],3), bootstrap_low_pp=fmt(100*q['low'],3),
                   bootstrap_high_pp=fmt(100*q['high'],3))


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('--inputs', type=Path)
    args.add_argument('--output', type=Path, required=True)
    opts = args.parse_args()
    fixture, panels = read_fixture()
    by_edition = {}
    for edition in EDITIONS:
        real = [row[:4] for row in edge_rows(load(edition, opts.inputs))]
        by_edition[edition] = real
        panels &= {row[3] for row in real if row[0] in ('clear','line','gap','narrow')}
    all_rows = list(summarize('Voynichizer v21 fixture', fixture, panels))
    for edition, rows in by_edition.items():
        all_rows.extend(summarize(edition, rows, panels))
    opts.output.mkdir(exist_ok=True, parents=True)
    write_csv(opts.output/'published-generator-edges.csv', all_rows)


if __name__ == '__main__':
    main()
