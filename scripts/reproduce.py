"""Run research analyses in scratch space and check their CSVs against the deposit."""
import argparse
import csv
import gzip
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
TRANSCRIPTIONS = ROOT / 'transcriptions'
# Describe each original analysis program’s command-line interface.
ANALYSES = {
    'mandaean-calendar': ('interpretation/mandaean-origin/wheels/count.py', 'output-only'),
    'mandaean-formulas': ('interpretation/mandaean-origin/formulas/check.py', 'output-only'),
    'mandaean-zodiac': ('interpretation/mandaean-origin/zodiac/test_names.py', 'output-only'),
    'sukkot-connections': ('interpretation/sukkot/connections/check.py', 'output-only'),
    'sukkot-plants': ('interpretation/sukkot/herbal/check.py', 'output-only'),
    'sukkot-names': ('interpretation/sukkot/names/check.py', 'output-only'),
    'bridal-counts': ('interpretation/bridal-ornaments/counts/count.py', 'output-only'),
    'bridal-names': ('interpretation/bridal-ornaments/books/compare.py', 'output-only'),
    'bridal-plant-phrases': ('interpretation/bridal-plants/phrases/check.py', 'output-only'),
    'bridal-prayer': ('interpretation/bridal-ornaments/prayer/check.py', 'output-only'),
    'feminine-labels': ('interpretation/feminine/test/columns.py', 'output-only'),
    'ranking-gatherings': ('interpretation/ranking/gatherings/check.py', 'output-only'),
    'ranking-entries': ('interpretation/ranking/test/returns.py', 'output-only'),
    'purpose-local': ('interpretation/purpose/test/local.py', 'output-only'),
    'hannig-prefix': ('interpretation/hannig/test/check.py', 'output-only'),
    'herbal-headings': ('interpretation/skinner-claim/headings/check.py', 'output-only'),
    'kabbalah-acrostic': ('interpretation/jewish-mysticism/acrostic/check.py', 'output-only'),
    'kabbalah-zodiac': ('interpretation/jewish-mysticism/zodiac/check.py', 'output-only'),
    'kabbalah-rose': ('interpretation/jewish-mysticism/rose/check.py', 'output-only'),
    'kabbalah-circles': ('interpretation/jewish-mysticism/names/cyclic/scan_circles.py', 'output-only'),
    'kabbalah-gates': ('interpretation/jewish-mysticism/gates/check.py', 'output-only'),
    'kabbalah-names': ('interpretation/jewish-mysticism/names/scan.py', 'output-only'),
    'celestial-lists': ('interpretation/celestial-lists/order.py', 'output-only'),
    'hebrew-ranking': ('interpretation/hebrew-ranking/rank.py', 'output-only'),
    'cipher-degree-prefix': ('interpretation/astromagia-ciphers/prefix/check.py', 'output-only'),
    'cipher-degrees': ('interpretation/astromagia-ciphers/degrees/check.py', 'output-only'),
    'cipher-formula': ('interpretation/astromagia-ciphers/formula/search.py', 'output-only'),
    'cipher-spacing': ('interpretation/astromagia-ciphers/spacing/check.py', 'output-only'),
    'cipher-fontana': ('interpretation/astromagia-ciphers/test/compare.py', 'output-only'),
    'razim-names': ('interpretation/sefer-ha-razim/month-names/check.py', 'csv:results.csv'),
    'razim-variants': ('interpretation/sefer-ha-razim/month-names/variants.py', 'csv:variants.csv'),
    'razim-bands': ('interpretation/sefer-ha-razim/text/bands.py', 'output-only'),
    'cluster-text': ('interpretation/pleiades/text/compare.py', 'output-only'),
    'cluster-shape': ('interpretation/pleiades/geometry/compare.py', 'output-only'),
    'lost-sections': ('interpretation/calibration/check.py', 'output-only'),
    'passage-register': ('interpretation/reader/passages.py', 'output-only'),
    'page-register': ('interpretation/reader/build.py', 'output-only'),
    'exact-spacing': ('lexicon/spacing/analyze.py', 'output-only'),
    'word-order': ('lexicon/order/compare.py', 'flags'),
    'lexical-roles': ('lexicon/role/probe.py', 'flags'),
    'planetary-bounds': ('lexicon/anchors/planetary_bounds.py', 'flags'),
    'visual-transfer': ('lexicon/transfer/transfer.py', 'output-only'),
    'inventory': ('corpus/analyze.py', 'flags'),
    'label-census': ('corpus/label_census.py', 'output-only'),
    'gallows': ('corpus/gallows.py', 'flags'),
    'plant-cribs': ('cribs/check_plant_labels.py', 'stdout'),
    'entries': ('patterns/entries/entries.py', 'flags'),
    'labels': ('patterns/labels/compare-labels.py', 'flags'),
    'phrases': ('patterns/phrases/repeated_passages.py', 'flags'),
    'plant-pairs': ('patterns/plant/test_plant_prose.py', 'positional'),
    'plant-repeats': ('patterns/plant/repeated_fragment_captions.py', 'positional'),
    'pools': ('patterns/pools/compare_pools.py', 'flags'),
    'signs': ('patterns/signs/compare_signs.py', 'positional'),
    'latin': ('patterns/transfer/test_transfer.py', 'latin'),
    'zodiac': ('patterns/zodiac/compare_wheels.py', 'flags'),
    'calendar': ('decipherment/calendar/positions.py', 'output-only'),
    'names': ('decipherment/names/test_names.py', 'flags'),
    'q': ('decipherment/nulls/q-prefix.py', 'flags'),
    'endings': ('decipherment/paradigms/ending_test.py', 'flags'),
    'ring': ('decipherment/ring/ring.py', 'flags'),
    'ring-order': ('decipherment/ring/compare_order.py', 'flags'),
    'body-column': ('decipherment/ring/f66-rows.py', 'column'),
    'outer-column': ('decipherment/ring/f66-left.py', 'column'),
    'objects': ('decipherment/objects/test_object_scores.py', 'objects'),
    'section-spelling': ('corpus/section_spelling.py', 'flags'),
    'published-generator': ('boundaries/published_generator.py', 'flags'),
    'layout-generator': ('boundaries/generator.py', 'flags'),
    'copying': ('boundaries/copying.py', 'flags'),
    'variants': ('boundaries/variants.py', 'flags'),
    'stroke-endpoints': ('boundaries/stroke-endpoints/score.py', 'output-only'),
    'shape-transfer': ('boundaries/shape-transfer/compare.py', 'flags'),
    'placement-transfer': ('boundaries/placement-transfer/compare.py', 'flags'),
    'line-width': ('boundaries/line-width/compare.py', 'flags'),
    'reader-spaces': ('boundaries/reader-spaces/compare.py', 'flags'),
    'message-controls': ('boundaries/message-controls/message_controls.py', 'output-only'),
    'productive-spellings': ('boundaries/productivity/productivity.py', 'flags'),
    'mixed-quire': ('corpus/mixed-quire/analyze.py', 'flags'),
    'ink-width': ('boundaries/ink-width/score.py', 'output-only'),
    'width-model': ('boundaries/width-model/compare.py', 'flags'),
    'ink-pilot': ('boundaries/ink/score.py', 'output-only'),
    'vertical': ('boundaries/vertical.py', 'flags'),
    'junction': ('boundaries/junction.py', 'flags'),
    'distance': ('boundaries/distance.py', 'flags'),
    'registers': ('boundaries/registers.py', 'flags'),
    'predict-q': ('boundaries/predict_q.py', 'flags'),
    'labels-q': ('boundaries/labels_revisited.py', 'flags'),
}
FIXTURES = {
    'body-column': ['f66-rows-register.csv'],
    'outer-column': ['f66-left-pairs.csv', 'f66-rows-register.csv'],
    'objects': ['blind-scores.csv', 'crop-key.csv'],
}


def verify_inputs():
    for line in (ROOT / 'research/input-sha256.txt').read_text().splitlines():
        expected, name = line.split('  ', 1)
        with (ROOT / name).open('rb') as stream:
            digest = hashlib.sha256()
            for block in iter(lambda: stream.read(1024 * 1024), b''):
                digest.update(block)
        if digest.hexdigest() != expected:
            raise SystemExit(f'Input checksum mismatch: {name}')


def run(name, scratch):
    script_name, interface = ANALYSES[name]
    script = ROOT / script_name
    out = scratch / name
    out.mkdir()
    fixtures = FIXTURES.get(name, [])
    for file in fixtures:
        shutil.copyfile(script.parent / file, out / file)
    if interface == 'column':
        shutil.copyfile(script, out / script.name)
        command = [sys.executable, out / script.name]
    else:
        command = [sys.executable, script]
    if interface in ('flags', 'latin'):
        command += ['--inputs', TRANSCRIPTIONS, '--output', out]
    if interface == 'latin':
        command += ['--latin-snapshot', ROOT / 'inputs/latin/sections.jsonl']
    if interface.startswith('csv:'):
        command += ['--output', out / interface.removeprefix('csv:')]
    if interface == 'output-only':
        command += ['--output', out]
    if interface == 'positional':
        command += [TRANSCRIPTIONS, out]
    if interface == 'objects':
        command += [out, TRANSCRIPTIONS]
    print(f'Running {name}', flush=True)
    if interface == 'stdout':
        with (out / 'plant_label_checks.csv').open('wb') as stream:
            subprocess.run(command + [TRANSCRIPTIONS], stdout=stream, check=True)
    else:
        subprocess.run(command, check=True)
    files = sorted(p for p in out.iterdir()
                   if p.name.endswith(('.csv', '.csv.gz')) and p.name not in fixtures)
    with (ROOT / 'research/expected-tables.csv').open(newline='') as stream:
        expected = {row['table'] for row in csv.DictReader(stream) if row['analysis'] == name}
    if {p.name for p in files} != expected:
        raise SystemExit(f'Unexpected output set for {name}: {[p.name for p in files]}')
    for p in files:
        # Editors and Windows Git checkouts may use different line endings.
        opener = gzip.open if p.name.endswith('.gz') else open
        with opener(p, 'rt', encoding='utf-8', newline='') as a, opener(script.parent / p.name, 'rt', encoding='utf-8', newline='') as b:
            if list(csv.reader(a)) != list(csv.reader(b)):
                raise SystemExit(f'Reproduction mismatch: {script.parent.name}/{p.name}')
    print(f'  {len(files)} reference tables matched', flush=True)
    return len(files)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('selection', nargs='?', default='quick',
                        choices=['quick', 'all', *ANALYSES])
    args = parser.parse_args()
    verify_inputs()
    names = list(ANALYSES) if args.selection == 'all' else ['gallows', 'ring', 'names'] if args.selection == 'quick' else [args.selection]
    with TemporaryDirectory(prefix='voynich-replay-') as tmp:
        count = sum(run(name, Path(tmp)) for name in names)
    print(f'Verified {count} tables in {len(names)} analyses.')


if __name__ == '__main__':
    main()
