"""Inspect the special EVA codes in f57v.3 and predict held-out positions."""
import argparse, re, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'corpus'))
from analyze import LOCUS, read_source, write_csv
def scan(inputs,output):
    output.mkdir(parents=True,exist_ok=True)
    rare=[];pred=[]
    for ed in ['ZL3b-n.txt','IT2a-n.txt']:
        raw=read_source(ed,inputs); allcodes=[];ring=None
        for line in raw.splitlines():
            m=LOCUS.match(line)
            if not m or m[3]=='!':continue
            txt=re.sub(r'<[^>]*>','',m[5].replace('<->','.').replace('<~>','.'))
            allcodes.extend((m[1],m[2],m[4],x) for x in re.findall(r'@\d+;',txt))
            if m[1]=='f57v' and m[2]=='3':
                ring=txt.split('.')
        assert ring is not None and len(ring) in [68,69]
        for g in range(4):
            for i in range(17):
                readings=[ring[17*h+i] for h in range(4) if h!=g]
                counts=Counter(v for v in readings if '?' not in v and '[' not in v)
                choices=[v for v in counts if counts[v]==max(counts.values())]
                best=choices[0] if len(choices)==1 else ''
                pred.append(dict(edition=ed,quarter=g+1,slot=i+1,other_quarters=' '.join(readings),unique_plurality=best,held_out=ring[g*17+i]))
        source_codes=set(re.findall(r'@\d+;','.'.join(ring)))
        for p,i,k,code in allcodes:
            if code in source_codes:
                rare.append(dict(edition=ed,code=code,panel=p,locus=i,location_type=k))
    write_csv(output/'rare-code-locations.csv',rare)
    write_csv(output/'masked-quarters.csv',pred)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--inputs',type=Path);p.add_argument('--output',type=Path,default=Path('.'))
    args=p.parse_args();scan(args.inputs,args.output)
