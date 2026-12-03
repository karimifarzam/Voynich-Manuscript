"""Check exact recurrence across nine independently selected visual correspondences.

Run with Python 3.8+ and the two source files specified in METHODS.md:
    python check_plant_labels.py PATH_TO_SOURCE_FILES > plant_label_checks.csv
"""
import argparse
import csv
import hashlib
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

# From Stolfi's nine strong Herbal/Pharma matches; the numbered fragments
# and the IVTFF panel/locus IDs use Zandbergen's descriptions, quires 15 and 19.
# None means that the corresponding fragment has no individual label.
PAIRS = [
    (54, 'f89v2', 'f48v', 6), (61, 'f89v2', 'f48r', 28),
    (203, 'f102r1', 'f37v', None), (204, 'f102r1', 'f1v', None),
    (205, 'f102r2', 'f47v', None), (206, 'f102r2', 'f32v', None),
    (212, 'f102r2', 'f18v', 21), (213, 'f102r2', 'f23r', 22),
    (240, 'f102v1', 'f19r', 17),
]
FILES = {
    'ZL3b-n.txt': 'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
    'IT2a-n.txt': '7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
}
FIELDS = ['source', 'fragment_number', 'panel', 'matching_herbal_page',
          'label_locus', 'label_EVA', 'first_herbal_prose_token_EVA',
          'matches_first', 'match_count_on_herbal_page', 'match_count_all_prose',
          'other_herbal_pages_containing_label']


def tokens(payload):
    payload = payload.replace('<->', '.')  # interruption by an illustration
    payload = re.sub(r'<[^>]*>', '', payload)
    payload = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', payload)
    payload = payload.replace('{', '').replace('}', '')
    return [part for part in re.split(r'[.,]', payload) if part]


def read_corpus(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != FILES[path.name]:
        raise ValueError(f'Unexpected version of {path.name}. See METHODS.md.')
    prose = defaultdict(list)
    labels = {}
    herbal = set()
    for line in path.read_text(encoding='utf-8').splitlines():
        metadata = re.match(r'^<(f\w+)>.*\$I=H\b', line)
        if metadata:
            herbal.add(metadata[1])
        reading = re.match(r'^<(f\w+)\.(\d+),.(\w\w)>\s*(.*)', line)
        if not reading:
            continue
        page, number, kind, payload = reading.groups()
        words = tokens(payload)
        if kind.startswith('P'):
            prose[page].extend(words)
        if kind == 'Lf':
            labels[(page, int(number))] = words
    return prose, labels, herbal


def write_checks(folder, output):
    writer = csv.writer(output, lineterminator='\n')
    writer.writerow(FIELDS)
    for filename in FILES:
        prose, labels, herbal = read_corpus(folder / filename)
        counts = Counter(word for words in prose.values() for word in words)
        for fragment, panel, twin, number in PAIRS:
            first = prose[twin][0]
            if number is None:
                writer.writerow([filename, fragment, panel, twin, '', '', first,
                                 '', '', '', ''])
                continue
            [label] = labels[(panel, number)]
            other_pages = [f for f, words in prose.items()
                           if f in herbal and f != twin and label in words]
            writer.writerow([filename, fragment, panel, twin, f'{panel}.{number}',
                             label, first, int(label == first),
                             prose[twin].count(label), counts[label],
                             ' '.join(other_pages)])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('corpus_folder', type=Path)
    write_checks(parser.parse_args().corpus_folder, sys.stdout)
