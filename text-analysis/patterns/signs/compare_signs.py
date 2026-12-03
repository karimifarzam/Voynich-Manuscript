"""Check the ring, margin lists and positions of y and qo in IVTFF EVA editions.
Run: python compare_signs.py /folder/with/ZL3b-n.txt/and/IT2a-n.txt output_folder
"""
from pathlib import Path
from collections import Counter
from itertools import combinations
import argparse, csv, hashlib, re

FILES = {"ZL3b-n.txt":"bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc",
         "IT2a-n.txt":"7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5"}
LINES = re.compile(r"^<(\w+)\.(\d+),(.)([A-Z]\w)>\s*(.*)$")
def tokens(raw):
    raw=raw.replace('<->','.').replace('<~>','.')
    raw=re.sub(r'<[^>]*>', '', raw)
    return [w for w in re.split(r'[.,\s]+',raw) if w]
def longest_common(a,b):
    best=()
    for i in range(len(a)):
        for j in range(len(b)):
            k=0
            while i+k<len(a) and j+k<len(b) and a[i+k]==b[j+k] and a[i+k]!='?':
                k+=1
            if k>len(best):
                best=tuple(a[i:i+k])
    return best
def write(path, rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]); w.writeheader(); w.writerows(rows)
def run(inputs,out):
    counts=[]; rings=[]; lists=[]; matches=[]
    for file,sha in FILES.items():
        raw=(inputs/file).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==sha, file
        signs={}; prose=Counter(); kinds={}
        for line in raw.decode('ascii').splitlines():
            m=LINES.match(line)
            if not m: continue
            p,i,flag,kind,txt=m.groups()
            if flag=='!':continue
            t=tokens(txt); signs[p,int(i)]=t; kinds[p,int(i)]=kind
            if kind.startswith('P'):
                prose.update(w for w in t if w.isalpha() and w.islower())
        y=Counter();q=Counter()
        for w,n in prose.items():
            for j,ch in enumerate(w):
                if ch=='y':
                    slot='singleton' if len(w)==1 else 'initial' if j==0 else 'final' if j==len(w)-1 else 'interior'
                    y[slot]+=n
                if ch=='q':
                    q['all']+=n
                    if j==0:q['initial']+=n
                    if w[j:j+2]=='qo':q['followed_by_o']+=n
        counts.append(dict(edition=file,clean_paragraph_tokens=sum(prose.values()),y_initial=y['initial'],y_interior=y['interior'],y_final=y['final'],y_singleton=y['singleton'],q_all=q['all'],q_initial=q['initial'],q_followed_by_o=q['followed_by_o']))
        ring=signs['f57v',3]
        assert len(ring) in [68,69]
        for group in range(4):
            piece=ring[group*17:group*17+17]
            rings.append(dict(edition=file,quarter=group+1,slots_01_to_17=' '.join(piece),additional_final_element=' '.join(ring[68:]) if group==3 else ''))
        sequence={}
        for panel,start,end in [('f49v',1,51),('f66r',16,49),('f76r',1,56)]:
            items=[(i,signs[panel,i][0]) for i in range(start,end+1) if (panel,i) in signs and kinds[panel,i]=='L0']
            sequence[panel]=[v for i,v in items]
            for j,(i,v) in enumerate(items,1):lists.append(dict(edition=file,panel=panel,locus=i,list_position=j,form=v,adjacent_prose_first_token=signs[panel,i+1][0] if panel=='f49v' else ''))
        sequence['f57v']=ring
        for a,b in combinations(sequence,2):
            best=longest_common(sequence[a],sequence[b])
            matches.append(dict(edition=file,first=a,second=b,longest_contiguous_exact_run=len(best),one_example=' '.join(best)))
    out.mkdir(parents=True,exist_ok=True)
    for name,rows in [('sign-positions',counts),('circle',rings),('margin-lists',lists),('cross-list-runs',matches)]:
        write(out/(name+'.csv'),rows)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('inputs',type=Path);p.add_argument('output',type=Path)
    args=p.parse_args();run(args.inputs,args.output)
