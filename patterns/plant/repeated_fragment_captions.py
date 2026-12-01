"""Find repeated plant-fragment captions in agreement across two EVA editions.
Usage: python repeated_fragment_captions.py INPUT_DIRECTORY OUTPUT_DIRECTORY
"""
import argparse
import csv
import itertools
import random
import re
from collections import Counter, defaultdict

from test_plant_prose import SOURCES
from pathlib import Path
from hashlib import sha256


def labels(path):
    raw=path.read_bytes()
    if sha256(raw).hexdigest()!=SOURCES[path.name]:
        raise ValueError(f'Unexpected file version: {path.name}')
    found={}
    for line in raw.decode('ascii').splitlines():
        m=re.match(r'^<(f\w+)\.(\d+),[^!]Lf>\s*(.+)',line)
        if m:
            # Strip embedded annotations, retaining gaps or other ambiguities
            # so that only contiguous, fully legible single words are counted.
            value=re.sub(r'<![^>]*>', '', m[3])
            if re.fullmatch('[a-z]+',value):
                found[(m[1],int(m[2]))]=value
    return found


def shared(panels_by_type):
    overlaps=Counter()
    for places in panels_by_type:
        for x,y in itertools.combinations(sorted(set(places)),2):
            if re.match(r'f\d+',x)[0]!=re.match(r'f\d+',y)[0]:
                overlaps[x,y]+=1
    return overlaps


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    a,b=[labels(args.input / name) for name in SOURCES]
    stable={k:v for k,v in a.items() if b.get(k)==v}
    groups=defaultdict(list)
    for loc,value in stable.items():
        groups[value].append(loc)
    repeats={w:g for w,g in groups.items() if len(g)>1}
    observed=shared([[p for p,n in g] for g in repeats.values()])
    best=max(observed.values())
    slots=[p for p,n in stable]
    sizes=[len(g) for g in repeats.values()]
    # Only repeated types can contribute an overlap. Place their occurrences
    # without replacement in the complete set of physical label positions.
    rng=random.Random(33017)
    replicates=50000
    null=Counter()
    for _ in range(replicates):
        sample=rng.sample(slots,sum(sizes))
        allocated=[]
        offset=0
        for size in sizes:
            allocated.append(sample[offset:offset+size])
            offset+=size
        null[max(shared(allocated).values(),default=0)]+=1
    args.output.mkdir(parents=True,exist_ok=True)
    with (args.output/'fragment-caption-repeats.csv').open('w',newline='') as f:
        writer=csv.writer(f);writer.writerow(['consensus_EVA','locus','same_reading_in_both_editions'])
        for w,g in sorted(repeats.items()):
            for p,n in g:
                writer.writerow([w,f'{p}.{n}',1])
    with (args.output/'fragment-caption-control.csv').open('w',newline='') as f:
        writer=csv.writer(f);writer.writerow(['retained_loci','distinct_types','panels','observed_max_shared_types_between_two_panels_on_distinct_leaves','pairs_at_max','replicates','null_maximum_distribution','one_sided_p'])
        writer.writerow([len(stable),len(groups),len(set(slots)),best,' | '.join('/'.join(pair) for pair,count in observed.items() if count==best),replicates,str(sorted(null.items())),(1+sum(count for value,count in null.items() if value>=best))/(1+replicates)])


if __name__=='__main__':
    main()
