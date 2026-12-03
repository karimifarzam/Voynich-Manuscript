"""Rebuild the f69v station comparison using the two pinned manuscript transcriptions."""
import argparse
import csv
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
NAMES = (
    'al-Sharaṭain al-Buṭain al-Thurayya al-Dabarān al-Haq‘ah al-Han‘ah al-Dhirāh '
    'al-Nathrah al-Ṭarfah al-Jabhah al-Zubrah al-Ṣarfah al-‘Awwā al-Simāk al-Ghafr '
    'al-Zubānā al-Iklīl al-Qalb al-Shaula al-Na‘ā’im al-Baldah al-Dhābih al-Bula‘ '
    'al-Su‘ūd al-Akbiyyah al-Muqaddam al-Mu’akkhir Baṭn_al-Ḥūt'
).split()


def spokes(path):
    rows = []
    for line in path.read_text().splitlines():
        match = re.match(r'^<(f69v\.\d+),@Ri>\s*(.*)$', line)
        if match:
            locus, raw = match.groups()
            rows.append((locus, re.sub(r'<![^>]*>', '', raw).strip()))
    assert len(rows) == 28
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=HERE.parents[1])
    parser.add_argument('--output',type=Path,default=HERE/'lunar-stations.csv')
    args = parser.parse_args()
    assert len(set(NAMES)) == 28
    zl = spokes(args.root/'inputs/transcriptions/ZL3b-n.txt')
    it = spokes(args.root/'inputs/transcriptions/IT2a-n.txt')
    with args.output.open('w', newline='') as stream:
        writer = csv.writer(stream,lineterminator='\n')
        writer.writerow(('slot','locus','ZL','Takahashi','Oxford_standard_name_if_ascending_fixed_origin'))
        for slot, (a,b,name) in enumerate(zip(zl,it,NAMES),1):
            assert a[0] == b[0]
            writer.writerow((slot,a[0],a[1],b[1],name.replace('_',' ')))


if __name__ == '__main__':
    main()
