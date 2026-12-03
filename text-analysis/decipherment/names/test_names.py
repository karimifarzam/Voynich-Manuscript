"""Test Latin zodiac names as single-token cribs. Python standard library only.
python test_names.py --inputs path/to/IVTFF --output path/to/results
"""
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
import argparse, csv, random, re, sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'corpus'))
from analyze import LOCUS, SOURCES, read_source, write_csv

PANELS = {'pisces':['f70v2'], 'aries':['f70v1','f71r'], 'taurus':['f71v','f72r1'],
          'gemini':['f72r2'],'cancer':['f72r3'],'leo':['f72v3'],'virgo':['f72v2'],
          'libra':['f72v1'],'scorpio':['f73r'],'sagittarius':['f73v']}
SIGNS=tuple(PANELS)
RAW_TO_PANEL={p:s for s,panels in PANELS.items() for p in panels}
def extraction(raw):
    data={p:[] for p in RAW_TO_PANEL}
    for line in raw.splitlines():
        m=LOCUS.match(line)
        if not m:continue
        p,num,flag,kind,txt=m.groups()
        if p not in data or flag=='!':continue
        txt=re.sub(r'<[^>]*>', '', txt.replace('<->','.').replace('<~>','.'))
        for w in re.split(r'[.,\s]+',txt):
            if re.fullmatch('[a-z]+',w):data[p].append((num,kind,w))
    return data
@lru_cache(None)
def symbols(w,mode):
    if mode=='characters':return tuple(w)
    return tuple(re.findall('ckh|cth|cph|cfh|ch|sh|.',w))
@lru_cache(None)
def pattern(word):
    d={}
    return tuple(d.setdefault(c,len(d)) for c in word)
def table(data,scope,mode,both):
    pools={}
    for sign,pp in PANELS.items():
        sets=[{w for _,kind,w in data[p] if scope=='all' or kind=='Lz'} for p in pp]
        words=set.intersection(*sets) if both else set.union(*sets)
        pools[sign]=defaultdict(list)
        for w in sorted(words):pools[sign][pattern(symbols(w,mode))].append(w)
    return pools
def options(name,pool,mode):
    return [(w,dict(zip(name,symbols(w,mode)))) for w in pool.get(pattern(tuple(name)),[])]
def best(options_for_names):
    """Exact maximum. Candidate lists are short after equality-pattern screening."""
    items=sorted(options_for_names.items(),key=lambda kv:(len(kv[1]),kv[0]))
    ans={}
    def visit(i,bound,rev,used):
        nonlocal ans
        if len(used)+len(items)-i<=len(ans):return
        if i==len(items):ans=used.copy();return
        key,opts=items[i]
        for w,mp in opts:
            if any(a in bound and bound[a]!=b or b in rev and rev[b]!=a for a,b in mp.items()):continue
            visit(i+1,{**bound,**mp},{**rev,**{b:a for a,b in mp.items()}},{**used,key:w})
        visit(i+1,bound,rev,used)
    visit(0,{},{},{})
    return ans
def compare(args):
    namesets={'usual nominatives':SIGNS, 'Sacrobosco verse':tuple({'scorpio':'scorpius','sagittarius':'architenens'}.get(s,s) for s in SIGNS)}
    metric=[]; candidates=[]; controls=[]; detail=[]
    rng=random.Random(1435)
    sham=[]
    for _ in range(args.shuffles):
        s=list(SIGNS);rng.shuffle(s);sham.append(s)
    for edition in SOURCES:
        data=extraction(read_source(edition,args.inputs))
        for mode in ['characters','bench units']:
            for nameset,names in namesets.items():
                for scope,both in [('all',False),('all',True),('figure labels',False)]:
                    pools=table(data,scope,mode,both)
                    combinations={(name,sign):options(name,pools[sign],mode) for name in names for sign in SIGNS}
                    byname={n:combinations[n,s] for n,s in zip(names,SIGNS)}
                    actual=best(byname);feasible=sum(bool(v) for v in byname.values())
                    metric.append(dict(edition=edition,unit=mode,names=nameset,scope=scope,duplicate_wheels='both' if both else 'either',individually_possible=feasible,max_under_one_key=len(actual),one_example=' | '.join(f'{n}={w}' for n,w in sorted(actual.items()))))
                    for n,sg in zip(names,SIGNS):
                        candidates.append(dict(edition=edition,unit=mode,names=nameset,scope=scope,duplicate_wheels='both' if both else 'either',sign=n,possible_words=len(byname[n]),examples=' '.join(w for w,_ in byname[n])))
                        if scope=='all' and not both and nameset=='usual nominatives' and mode=='characters':
                            for w,_ in byname[n]:
                                for p in PANELS[sg]:
                                    for idx,k,word in data[p]:
                                        if word==w:detail.append(dict(edition=edition,sign=n,candidate=w,locus=p+'.'+idx,kind=k))
                    if scope=='all' and not both and nameset=='usual nominatives':
                        vals=[len(best({n:combinations[n,s] for n,s in zip(names,swap)})) for swap in sham]
                        controls.append(dict(edition=edition,units=mode,trial='shuffled sign identities',replicates=len(vals),score=len(actual),mean=round(sum(vals)/len(vals),3),minimum=min(vals),maximum=max(vals),at_least_observed=sum(v>=len(actual) for v in vals),histogram=' '.join(f'{v}:{vals.count(v)}' for v in sorted(set(vals)))))
                # Inject one synthetic label per panel with a pre-specified one-to-one key.
                # Use distinct single EVA characters which remain distinct in both parsing modes.
                alphabet=sorted(set(''.join(names)))
                assert len(alphabet)<=19
                cipher=dict(zip(alphabet,'olrdvxyktpsaifmeghn'))
                injected={p:[*rows,('synthetic','Lz',''.join(cipher[a] for a in names[SIGNS.index(sg)]))] for p,rows in data.items() for sg in [RAW_TO_PANEL[p]]}
                testp=table(injected,'all',mode,True)
                recovery=best({n:options(n,testp[s],mode) for n,s in zip(names,SIGNS)})
                assert len(recovery)==10
                controls.append(dict(edition=edition,units=mode,trial='one inserted name per panel / '+nameset,replicates=1,score=len(recovery),mean='',minimum='',maximum='',at_least_observed='',histogram=''))
    args.output.mkdir(parents=True,exist_ok=True)
    for file,rows in [('name-test',metric),('individual-names',candidates),('controls',controls),('candidate-loci',detail)]:
        write_csv(args.output/(file+'.csv'),rows)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--inputs',type=Path);p.add_argument('--output',type=Path,default=Path('.'));p.add_argument('--shuffles',type=int,default=499)
    compare(p.parse_args())
