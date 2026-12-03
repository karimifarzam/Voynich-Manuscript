"""Search prose and circular lines for the six-word prayer named in Tikkunei Zohar 14a."""
import argparse
import csv
import sys
from collections import Counter, deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "text-analysis"))
sys.path.insert(0, str(ROOT / 'interpretation/astromagia-ciphers/formula'))
from boundaries import ivtff
from search import locate, pattern, reverse

PRAYER = 'ברוך שם כבוד מלכותו לעולם ועד'.translate(str.maketrans('ךם', 'כמ')).split()
TARGETS = {'forward': PRAYER, 'reverse': reverse(PRAYER)}
LENGTHS = {k: tuple(map(len, v)) for k, v in TARGETS.items()}
SHAPES = {k: pattern(v) for k, v in TARGETS.items()}
COUNTS = ('eligible_windows', 'word_lengths_fit', 'each_word_pattern_fits', 'whole_phrase_fits')


def windows(rows, closed, prose):
    run = deque(maxlen=len(PRAYER))
    previous = None
    for words, edges in rows:
        first = words[0]
        can_continue = (prose and previous and first.paragraph in closed
                        and previous == (first.line - 1, first.paragraph, False))
        if not can_continue or edges[0]:
            run.clear()
        for word in words:
            if word.start or word.gap or not word.clean:
                run.clear()
            if word.clean:
                run.append(word)
                if len(run) == run.maxlen:
                    yield tuple(run)
            if word.end:
                run.clear()
        last = words[-1]
        previous = (last.line, last.paragraph, edges[1])


def checks():
    assert LENGTHS['forward'] == (4, 2, 4, 6, 5, 3)
    # Encode the Hebrew phrase into arbitrary single-letter tokens, preserving word shape.
    signs = iter('abcdefghijklmnopqrstuvwxyz')
    key = {c: next(signs) for c in dict.fromkeys(''.join(PRAYER))}
    example = [''.join(key[c] for c in word) for word in PRAYER]
    assert pattern(example) == SHAPES['forward']
    assert pattern(reverse(example)) == SHAPES['reverse']
    assert pattern(example[:-1] + ['zyx']) != SHAPES['forward']

    def n_windows(first, second):
        sample = '<f1r> <! $I=T>\n<f1r.1,@P0> ' + first + '\n<f1r.2,+P0> ' + second
        return sum(1 for _, rows, closed in locate('ZL', False, raw=sample)
                   for _ in windows(rows, closed, True))
    assert n_windows('<%>aa.aa.aa', 'aa.aa.aa<$>') == 1
    assert n_windows('<%>aa.aa.aa<->', 'aa.aa.aa<$>') == 0
    assert n_windows('<%>aa.aa.?', 'aa.aa.aa<$>') == 0
    assert n_windows('<%>aa.aa.aa<$>', '<%>aa.aa.aa<$>') == 0


def run(output):
    checks()
    result, candidates = [], []
    for edition, joined in [('IT', False), ('ZL', False), ('ZL', True)]:
        for region, kinds in [('prose', ('P0', 'P1')), ('circle', ('Cc',))]:
            counts = {(signs, direction): Counter() for signs in ('grouped', 'constituent')
                      for direction in TARGETS}
            base = {'edition': edition, 'doubtful_gaps': 'join' if joined else 'split', 'region': region}
            for _, rows, closed in locate(edition, joined, kinds=kinds):
                for window in windows(rows, closed, region == 'prose'):
                    spelling = tuple(w.text for w in window)
                    variants = (('constituent', spelling),
                                ('grouped', tuple(ivtff.UNIT.findall(w) for w in spelling)))
                    for style, words in variants:
                        lengths = tuple(map(len, words))
                        for direction, target in TARGETS.items():
                            tally = counts[style, direction]
                            tally['eligible_windows'] += 1
                            if lengths != LENGTHS[direction]:
                                continue
                            tally['word_lengths_fit'] += 1
                            individual = all(pattern([observed]) == pattern([expected])
                                             for observed, expected in zip(words, target))
                            whole = pattern(words) == SHAPES[direction]
                            tally['each_word_pattern_fits'] += individual
                            tally['whole_phrase_fits'] += whole
                            candidates.append(dict(**base, signs=style, direction=direction,
                                                   start=f'{window[0].ident}:{window[0].slot}',
                                                   end=f'{window[-1].ident}:{window[-1].slot}',
                                                   spelling=' '.join(spelling),
                                                   each_word_pattern_fits=int(individual),
                                                   whole_phrase_fits=int(whole)))
            for (style, direction), tally in counts.items():
                result.append(dict(**base, signs=style, direction=direction,
                                   **{metric: tally[metric] for metric in COUNTS}))
    output.mkdir(exist_ok=True, parents=True)
    for name, rows, fields in [
        ('results.csv', result, list(result[0])),
        ('candidates.csv', candidates, ['edition', 'doubtful_gaps', 'region', 'signs', 'direction',
                                        'start', 'end', 'spelling', 'each_word_pattern_fits', 'whole_phrase_fits'])
    ]:
        with (output / name).open('w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fields, lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=HERE)
    run(parser.parse_args().output)
