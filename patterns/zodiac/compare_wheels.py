"""Reproduce all zodiac tables. Run with Python 3.10+; --inputs points to optional offline IVTFFs."""
import argparse
import itertools
import random
import re
import sys
from functools import lru_cache
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "corpus"))
from analyze import LOCUS, read_source, write_csv

SIGNS = dict(zip("f70v2 f70v1 f71r f71v f72r1 f72r2 f72r3 f72v3 f72v2 f72v1 f73r f73v".split(),
                 "Pisces Aries Aries Taurus Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius".split()))
SPLIT = ("f70v1", "f71r", "f71v", "f72r1")


def extract(raw, edition):
    rows = []
    blocks = {p: [] for p in SIGNS}
    circular = {p: [] for p in SIGNS}
    for line in raw.splitlines():
        m = LOCUS.match(line)
        if not m:
            continue
        page, locus, marker, kind, obj = m.groups()
        if page not in SIGNS or marker == "!":
            continue
        time = re.search(r"<!([0-9]{2}:[0-9]{2})>", obj)
        obj = re.sub(r"<[^>]*>", "", obj.replace("<->", ".").replace("<~>", "."))
        if kind == "Cc":
            circular[page] += [w for w in re.split(r"[.,]", obj) if re.fullmatch("[a-z]+", w)]
            continue
        if kind != "Lz":
            continue
        if marker == "@":
            blocks[page].append([])
        shape = obj.replace(",", "").replace(".", "")
        clean = shape if re.fullmatch("[a-z]+", shape) else ""
        word = obj if re.fullmatch("[a-z]+", obj) else ""
        blocks[page][-1].append(clean)
        rows.append(dict(edition=edition,panel=page,sign=SIGNS[page],group=len(blocks[page]),
                         slot=len(blocks[page][-1]),locus=locus,clock=time[1] if time else "",
                         label_as_transcribed=obj,joined_label=clean,single_token=word))
    return rows, blocks, circular


@lru_cache(maxsize=None)
def similarity(a,b):
    """Normalized edit similarity of EVA spellings, encoded as one integer in millionths."""
    if not a or not b:
        return None
    old = list(range(len(b)+1))
    for i, ca in enumerate(a, 1):
        new = [i]
        for j, cb in enumerate(b, 1):
            new.append(min(new[-1]+1, old[j]+1, old[j-1]+(ca!=cb)))
        old = new
    return round(1_000_000 * (1-old[-1]/max(len(a),len(b))))


def alignment(pair, blocks):
    totals = [[],[]]
    for first, second in zip(blocks[pair[0]], blocks[pair[1]]):
        assert len(first)==len(second)
        rotations = []
        for shift in range(len(second)):
            rotated = second[shift:] + second[:shift]
            vals = [similarity(x,y) for x,y in zip(first,rotated) if x and y]
            rotations.append(vals)
        totals[0] += rotations[0]
        totals[1] += max(rotations,key=mean)
    return [round(mean(values)/1e6,5) for values in totals]


def pairwise(edition, data, blocks):
    results = []
    for p,q in itertools.combinations(SIGNS,2):
        row = dict(edition=edition,panel_a=p,panel_b=q,sign_a=SIGNS[p],sign_b=SIGNS[q])
        for key in ('joined_label','single_token'):
            sets = [{r[key] for r in data if r['panel']==panel and r[key]} for panel in (p,q)]
            both=sets[0]&sets[1]
            row[key+'_shared']=' '.join(sorted(both))
            row[key+'_jaccard']=round(len(both)/len(sets[0]|sets[1]),5)
        row['aligned_similarity']=''
        row['rotation_optimized']=''
        if p in SPLIT and q in SPLIT:
            row['aligned_similarity'],row['rotation_optimized']=alignment((p,q),blocks)
        results.append(row)
    return results


def matchings(results):
    out=[]
    a,b,c,d = SPLIT
    look={(r['panel_a'],r['panel_b']):r for r in results}
    for x,y in [((a,b),(c,d)),((a,c),(b,d)),((a,d),(b,c))]:
        r,s=look[x],look[y]
        row={'edition':r['edition'],'pair_1':' + '.join(x),'pair_2':' + '.join(y),
             'pairing':'matching emblems' if x==(a,b) else 'crossed emblems'}
        for k in ('joined_label_jaccard','single_token_jaccard','aligned_similarity','rotation_optimized'):
            row['mean_'+k]=round((r[k]+s[k])/2,5)
        out.append(row)
    return out


def aligned_null(edition,blocks,trials):
    mates = [(SPLIT[0],SPLIT[1]),(SPLIT[2],SPLIT[3])]
    samples=[]
    for p,q in mates:
        sample=[]
        for a,b in zip(blocks[p],blocks[q]):
            matrix=[[similarity(x,y) for y in b] for x in a]
            fixed=[i for i,v in enumerate(b) if v]
            sample.append((matrix,fixed,list(fixed)))
        samples.append(sample)
    def score():
        pair_means=[]
        for rings in samples:
            vals=[]
            for mat,positions,order in rings:
                for i,j in zip(positions,order):
                    s=mat[i][j]
                    if s is not None:
                        vals.append(s)
            pair_means.append(mean(vals))
        return mean(pair_means)/1e6
    observed=score()
    rng=random.Random(8106)
    null=[]
    for _ in range(trials):
        for rings in samples:
            for _,_,order in rings:
                rng.shuffle(order)
        null.append(score())
    return dict(edition=edition,test="fixed-slot similarity, matching emblems",groups=4,
                observed=round(observed,5),shuffled_mean=round(mean(null),5),trials=trials,
                upper_tail_fraction=round((1+sum(s>=observed for s in null))/(1+trials),6))


def order_test(edition,blocks,trials,name="all wheels"):

    # Compare joined alphabetic label strings. A group may be
    # an arc above the wheel; join its ends only when clock annotations confirm a circle.
    # Use successive positions without a wrap for every group to avoid that assumption.
    chosen=[g for pp in blocks.values() for g in pp if len(g)>2]
    matrices=[]; idx=[]
    for lines in chosen:
        m=[[similarity(a,b) for b in lines] for a in lines]
        matrices.append(m);idx.append(list(range(len(lines))))
    def score():
        num=den=0
        for arr,m in zip(idx,matrices):
            for a,b in zip(arr,arr[1:]):
                s=m[a][b]
                if s is not None:
                    num+=s;den+=1
        return num/den/1e6
    observed=score()
    randomizer=random.Random(185001)
    null=[]
    valid=[[i for i,x in enumerate(group) if x] for group in chosen]
    movable=[list(v) for v in valid]
    for _ in range(trials):
        for arr,positions,order in zip(idx,valid,movable):
            randomizer.shuffle(order)
            for pos,val in zip(positions,order):
                arr[pos]=val
        null.append(score())
    return dict(edition=edition,test='adjacent normalized EVA edit similarity, '+name,groups=len(chosen),
                observed=round(observed,5),shuffled_mean=round(mean(null),5),trials=trials,
                upper_tail_fraction=round((1+sum(s>=observed for s in null))/(1+trials),6))


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--inputs',type=Path)
    ap.add_argument('--output',type=Path,default=HERE)
    ap.add_argument('--trials',type=int,default=9999)
    args=ap.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    tables={key:[] for key in ('labels','panel-pairs','split-matchings','order-test','panel-counts')}
    for name in ('ZL3b-n.txt','IT2a-n.txt'):
        rows,groups,circ=extract(read_source(name,args.inputs),name)
        assert len(rows)==299
        pairs=pairwise(name,rows,groups)
        tables['labels']+=rows
        tables['panel-pairs']+=pairs
        tables['split-matchings']+=matchings(pairs)
        tables['order-test'].append(order_test(name,groups,args.trials))
        others={p:g for p,g in groups.items() if p!='f72r2'}
        tables['order-test'].append(order_test(name,others,args.trials,'without Gemini'))
        tables['order-test'].append(aligned_null(name,groups,args.trials))
        for panel in SIGNS:
            rr=[r for r in rows if r['panel']==panel]
            rr1=[r['single_token'] for r in rr if r['single_token']]
            c=circ[panel]
            tables['panel-counts'].append(dict(edition=name,panel=panel,sign=SIGNS[panel],
                group_sizes='/'.join(str(len(x)) for x in groups[panel]),label_loci=len(rr),
                clean_single_token=len(rr1),starts_ot_or_ok=sum(x.startswith(('ot','ok')) for x in rr1),
                circular_clean_tokens=len(c),circular_starts_ot_or_ok=sum(x.startswith(('ot','ok')) for x in c),
                readable_two_letter_starts=sum(bool(re.match(r"^[a-z]{2}",r['label_as_transcribed'])) for r in rr),
                all_labels_starting_ot_or_ok=sum(r['label_as_transcribed'].startswith(('ot','ok')) for r in rr)))
    for title,rows in tables.items():
        write_csv(args.output/(title+'.csv'),rows)
if __name__=="__main__":
    main()
