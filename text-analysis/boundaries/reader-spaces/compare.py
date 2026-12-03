"""Match an independent reader study's hand-measured r·a gaps to word rectangles."""
import argparse
import csv
import difflib
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(HERE.parent))
import distance
import ivtff


def read(path):
    with path.open(newline='',encoding='utf-8') as stream:
        return list(csv.DictReader(stream))


def write(path,rows):
    with path.open('w',newline='',encoding='utf-8') as stream:
        w=csv.DictWriter(stream,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def occurrences(line,lefts):
    words=[t.text for t in line.tokens]
    return [(i,'joined') if word in {s+'aiin' for s in lefts} else (i,'space')
            for i,word in enumerate(words)
            if (word in {s+'aiin' for s in lefts} or
                (word in lefts and i+1<len(words) and words[i+1]=='aiin'))]


def match(item,z,it):
    """Match by occurrence among full target words AND by independent glyph alignment."""
    hint=re.fullmatch(r'w(\d+)(?::(\d+))?',item['spot'])
    i=int(hint[1])
    form='joined' if hint[2] else 'space'
    z_positions=occurrences(z,{'or'})
    if (i,form) not in z_positions or (hint[2] and hint[2]!='2'):
        return None,'ZL locator or spelling mismatch'
    if (form=='space' and {'space':'.','uncertain':','}.get(item['zl_class'])!=z.tokens[i+1].sep
            or form=='joined' and item['zl_class']!='joined'):
        return None,'ZL separator differs from study'
    allowed={'ar'} if item['folio']=='f31v' and item['line']=='5' else {'or'}
    it_positions=occurrences(it,allowed)
    if len(it_positions)!=len(z_positions):
        return None,'differing number of candidate sites'
    j,reading=it_positions[z_positions.index((i,form))]
    if reading!=item['takahashi']: return None,'IT disagrees with published crosswalk'
    zw=[t.text for t in z.tokens]
    iw=[t.text for t in it.tokens]
    zm=sum(map(len,zw[:i]))+2
    im=sum(map(len,iw[:j]))+2
    blocks=difflib.SequenceMatcher(None,''.join(zw),''.join(iw),autojunk=False).get_matching_blocks()
    if not any(a<=zm-1 and zm<a+n and a-b==zm-im for a,b,n in blocks):
        return None,'cross-edition glyph alignment ambiguous'
    return (j,reading),'located'


def register(inputs):
    pages=ivtff.load('IT',inputs)
    boxes=distance.load_boxes()
    positioned,_=distance.align(pages,boxes)
    order={id(b):i for page in boxes.values() for i,b in enumerate(page)}
    lines={e:{(p.name,str(l.number)):(l,p) for p in ps for l in p.loci}
           for e,ps in [('IT',pages),('ZL',ivtff.load('ZL',inputs))]}
    out=[]
    for item in read(ROOT/'inputs/reader-spaces/items.csv'):
        if item['case']!='or-aiin' or not item['gap_px']: continue
        key=item['folio'],item['line']
        z,page=lines['ZL'][key]
        it,_=lines['IT'][key]
        site,status=match(item,z,it)
        q=ord(page.quire)-ord('A')+1
        r=dict(clip=item['clip'],folio=item['folio'],line=item['line'],zl_spot=item['spot'],
               leaf=page.leaf,quire=q,zl_class=item['zl_class'],it_reading=item['takahashi'],
               it_left_index='',ink_px=item['gap_px'],reader_two_share=item['share_two'],
               box_gap='',status=status)
        if site:
            idx,form=site
            r['it_left_index']=idx
            a=positioned.get(id(it.tokens[idx]))
            if form=='joined':
                r['status']='joined in one inventory box' if a else 'IT joined, no aligned box'
            else:
                b=positioned.get(id(it.tokens[idx+1]))
                if a is None or b is None or order[id(b)]!=order[id(a)]+1:
                    r['status']='IT split, lacks consecutive boxes'
                else:
                    r.update(status='two consecutive boxes',box_gap=b[1]-a[1]-a[3])
        out.append(r)
    return out


def ranks(values):
    # The small samples have ties on the inventory's three-pixel grid.
    order=np.argsort(values,kind='stable')
    _,counts=np.unique(values,return_counts=True)
    ends=np.cumsum(counts)
    midpoint=(ends-counts+ends-1)/2
    r=np.empty(len(values))
    r[order]=np.repeat(midpoint,counts)
    return r


def rho(x,y):
    a,b=ranks(x),ranks(y)
    a-=a.mean()
    b-=b.mean()
    norm=math.sqrt(float(a@a)*float(b@b))
    return float(a@b)/norm if norm else np.nan


def summary(rows):
    out=[]
    for name,group in [('all',rows),('odd quires',[r for r in rows if r['quire']%2])]:
        group=[r for r in group if r['box_gap']!='']
        groups=defaultdict(list)
        for i,r in enumerate(group): groups[r['leaf']].append(i)
        clusters=list(groups.values())
        rng=np.random.default_rng(20261201)
        boot=[np.concatenate([clusters[k] for k in draw]) for draw in
              rng.integers(len(clusters),size=(4000,len(clusters)))]
        for a,b in [('ink_px','box_gap'),('ink_px','reader_two_share'),('box_gap','reader_two_share')]:
            x,y=[np.array([float(r[k]) for r in group]) for k in [a,b]]
            scores=np.array([rho(x[idx],y[idx]) for idx in boot])
            scores=scores[np.isfinite(scores)]
            lo,hi=np.quantile(scores,[.025,.975])
            out.append(dict(scope=name,x=a,y=b,items=len(group),leaves=len(clusters),
                rank_r=f'{rho(x,y):.5f}',low=f'{lo:.5f}',high=f'{hi:.5f}',valid_bootstraps=len(scores)))
    return out


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--inputs',type=Path,default=ivtff.DEFAULT_INPUTS)
    ap.add_argument('--output',type=Path,default=HERE)
    args=ap.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    rows=register(args.inputs)
    write(args.output/'crosswalk.csv',rows)
    write(args.output/'rank-comparisons.csv',summary(rows))
    out=[]
    for by in ['it_reading','box_gap']:
        groups=defaultdict(list)
        for r in rows:
            if r[by]!='': groups[r[by]].append(float(r['ink_px']))
        for k,v in sorted(groups.items()):
            out.append(dict(grouping=by,group=k,items=len(v),minimum=f'{min(v):.2f}',
                            median=f'{np.median(v):.2f}',maximum=f'{max(v):.2f}'))
    write(args.output/'ink-ranges.csv',out)


if __name__=='__main__':
    main()
