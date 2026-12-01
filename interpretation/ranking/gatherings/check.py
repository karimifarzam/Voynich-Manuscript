"""Compare changes in illustration category with present gathering boundaries."""
import argparse
import csv
from collections import Counter, defaultdict
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
PANELS = HERE.parents[2] / 'interpretation' / 'reader' / 'panels.csv'


def leaf_joins():
    faces = defaultdict(list)
    with PANELS.open(encoding='utf-8', newline='') as stream:
        for panel in csv.DictReader(stream):
            match = re.fullmatch(r'f(\d+)([rv])\d*', panel['panel'])
            if match:
                faces[int(match[1]), match[2]].append(panel)

    joins = []
    for n in range(1, max(leaf for leaf, _ in faces)):
        left, right = faces[n, 'v'], faces[n + 1, 'r']
        categories = [sorted({p['section'] for p in side}) for side in (left, right)]
        quires = [sorted({int(p['quire']) for p in side}) for side in (left, right)]
        for group in quires:
            assert len(group) <= 1
        excluded = ''
        if n in (84, 85, 86):
            excluded = 'complex Rosettes gathering'
        elif not left or not right:
            excluded = 'numbered leaf or face missing'
        elif any(len(group) > 1 for group in categories):
            excluded = 'mixed face'
        joins.append(dict(left_leaf=n, right_leaf=n + 1,
                          left_section='/'.join(categories[0]), right_section='/'.join(categories[1]),
                          left_quire=next(iter(quires[0]), ''), right_quire=next(iter(quires[1]), ''),
                          edge='' if excluded else int(quires[0] != quires[1]),
                          change='' if excluded else int(categories[0] != categories[1]), exclusion=excluded))
    return joins


def rotations(rows):
    """Joint-change count at each relative phase of two binary series."""
    changes = [j['change'] for j in rows]
    edges = [i for i, j in enumerate(rows) if j['edge']]
    return Counter(sum(changes[(i + offset) % len(rows)] for i in edges) for offset in range(len(rows)))


def summarize(joins, scope, split):
    n = len(joins)
    edges = sum(j['edge'] for j in joins)
    changes = sum(j['change'] for j in joins)
    both = sum(j['edge'] * j['change'] for j in joins)
    if split:
        front = rotations([j for j in joins if j['left_leaf'] <= 58])
        back = rotations([j for j in joins if j['left_leaf'] > 58])
        distribution = Counter()
        for a, count_a in front.items():
            for b, count_b in back.items():
                distribution[a + b] += count_a * count_b
    else:
        distribution = rotations(joins)
    total = sum(distribution.values())
    high = sum(count for overlap, count in distribution.items() if overlap >= both)
    return dict(scope=scope, rotation='separate halves' if split else 'whole sequence',
                joins=n, gathering_edges=edges, internal_joins=n-edges, changed_at_edge=both,
                unchanged_at_edge=edges-both, changed_inside=changes-both,
                unchanged_inside=n-edges-changes+both,
                null_mean_overlap=f'{sum(x * count for x, count in distribution.items()) / total:.4f}',
                offsets=total, offsets_at_least_observed=high, upper_fraction=f'{high / total:.6f}')


def write(path, rows):
    with path.open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, rows[0].keys(), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=HERE)
    out = parser.parse_args().output
    out.mkdir(exist_ok=True, parents=True)
    joins = leaf_joins()
    eligible = [j for j in joins if not j['exclusion']]
    pictured = [j for j in eligible if 'text' not in (j['left_section'], j['right_section'])]
    summary = [summarize(rows, scope, split) for scope, rows in
               [('all eligible', eligible), ('both faces illustrated', pictured)] for split in (False, True)]
    write(out/'joins.csv', joins)
    write(out/'summary.csv', summary)


if __name__ == '__main__':
    main()
