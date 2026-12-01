"""Score the masked image judgments against row-matched controls. Python 3.10+.
Run: python test_object_scores.py RESULTS_DIRECTORY TRANSCRIPTION_DIRECTORY
"""
import argparse
import csv
import hashlib
import itertools
import re
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

SOURCES = {'ZL3b-n.txt':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
           'IT2a-n.txt':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'}
F = ('B','S','L')


def read(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def write(path,rows):
    with path.open('w',newline='') as f:
        out=csv.DictWriter(f,fieldnames=list(rows[0]))
        out.writeheader()
        out.writerows(rows)


def caption_forms(path):
    raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SOURCES[path.name]:
        raise ValueError(path)
    loci={}
    for line in raw.decode('ascii').splitlines():
        m=re.match(r'^<(f\w+\.\d+),[^!]Lf>\s*(.+)',line)
        if m:
            loci[m[1]]=re.sub('<![^>]*>', '', m[2])
    return loci


def agreement(a,b):
    if '?' in (a,b):
        return 0.5
    return float(a==b)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('results',type=Path)
    parser.add_argument('inputs',type=Path)
    args=parser.parse_args()
    truth=read(args.results/'crop-key.csv')
    forms=[caption_forms(args.inputs / s) for s in SOURCES]
    clean=lambda v: bool(re.fullmatch('[a-z]+',v))
    common={k:v for k,v in forms[0].items() if clean(v) and forms[1].get(k)==v}
    counts=Counter(common.values())
    census=[]
    for locus,word in common.items():
        distance=lambda w:sum(a!=b for a,b in zip(word,w)) if len(word)==len(w) else 100
        def indel(w):
            if len(w)==len(word)+1:
                return any(word==w[:i]+w[i+1:] for i in range(len(w)))
            if len(word)==len(w)+1:
                return any(w==word[:i]+word[i+1:] for i in range(len(word)))
            return False
        if counts[word]>1 or min(distance(w) for w in ('otaly','otoky'))<=1 or any(indel(w) for w in ('otaly','otoky')):
            census.append({'locus':locus,'consensus_EVA':word,'instances':counts[word],
                           'Hamming_1_from_otoky':int(distance('otoky')==1),
                           'Hamming_1_from_otaly':int(distance('otaly')==1),
                           'one_indel_from_otoky':int(indel('otoky')),
                           'one_indel_from_otaly':int(indel('otaly'))})
    write(args.results/'caption-census.csv',census)
    scores=read(args.results/'blind-scores.csv')
    raters=sorted({s['rater'] for s in scores})
    sheet={(s['rater'],s['id']):s for s in scores}
    feature=lambda r,a,b:mean(agreement(sheet[r,a][d],sheet[r,b][d]) for d in F)
    blocks=defaultdict(list)
    correct={}
    decoded=[]
    for t in truth:
        blocks[t['row']].append(t['id'])
        if t['category']=='exact':
            correct[t['row']]=t['id']
        decoded.append({**{k:v for k,v in t.items() if k!='polygon_preview_pixels'},
                        'ZL':forms[0][t['locus']], 'IT':forms[1][t['locus']],
                        **{r+d:sheet[r,t['id']][d] for r in raters for d in F}})
    write(args.results/'object-score-key.csv',decoded)
    # A/C carry oky and B/D/E otoldy. Give the two identity groups equal weight.
    def statistic(picks,rater):
        pair=feature(rater,picks['A'],picks['C'])
        triple=mean(feature(rater,picks[a],picks[b]) for a,b in itertools.combinations('BDE',2))
        return mean((pair,triple))
    def stat(picks,rater):
        return mean(statistic(picks,r) for r in raters) if rater=='combined' else statistic(picks,rater)
    rows=[]
    for r in raters+['combined']:
        observed=stat(correct,r)
        null=[stat(dict(zip('ABCDE',ids)),r) for ids in itertools.product(*(blocks[b] for b in 'ABCDE'))]
        exceed=sum(v>=observed-1e-12 for v in null)
        rows.append({'rater':r,'observed':round(observed,6),'null_mean':round(mean(null),6),
                     'upper_tail_count':exceed,'assignments':len(null),'one_sided_p':round(exceed/len(null),6)})
    write(args.results/'object-controls.csv',rows)
    agreement_rows=[]
    for d in F:
        complete=[i['id'] for i in truth if all(sheet[r,i['id']][d]!='?' for r in raters)]
        agreement_rows.append({'feature':d,'jointly_clear':len(complete),
                               'equal_clear':sum(len({sheet[r,i][d] for r in raters})==1 for i in complete),
                               'total':len(truth)})
    write(args.results/'rater-agreement.csv',agreement_rows)
    print(f'{len(common)} consensus labels, {len(counts)} distinct forms')
    print('All fragment loci per edition:', [len(d) for d in forms])
    print('Unambiguous single-token subset:', [sum(clean(v) for v in d.values()) for d in forms])


if __name__=='__main__':
    main()
