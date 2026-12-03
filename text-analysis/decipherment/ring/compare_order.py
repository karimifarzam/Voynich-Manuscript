"""Compare the two 17-entry halves of f66r's isolated column with the f57v ring."""
import argparse
import csv
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'corpus'))
from analyze import LOCUS, SOURCES, read_source

N = 17


def material(raw):
    margin = {}
    ring = []
    for line in raw.splitlines():
        m = LOCUS.match(line)
        if not m or m[3] == '!':
            continue
        p, n, _, k, text = m.groups()
        text = re.sub(r'<[^>]*>', '', text.replace('<->', '.').replace('<~>', '.'))
        if p == 'f57v' and n == '3':
            ring = text.split('.')
        if p == 'f66r' and k == 'L0' and 16 <= int(n) <= 49:
            margin[int(n)] = text
    assert len(ring) in (68, 69) and len(margin) == 34
    # IT has an extra "n" at the end after four 17-slot runs.
    return ring[:68], [margin[i] for i in range(16, 50)]


def setup(ring, margin, lenient):
    if lenient:
        ring = ['@169;' if s == '@169;v' else s for s in ring]
    # Uncertain and unreadable entries never count as matches (even with each other).
    known = {s for s in ring + margin if s and '?' not in s and '[' not in s}
    vocabulary = {s:i for i,s in enumerate(sorted(known))}
    col = np.array([vocabulary.get(s, -1) for s in margin], dtype='int16')
    candidates = []
    for q in range(4):
        for direction in [1,-1]:
            for start in range(N):
                slots = [(start+direction*i) % N for i in range(N)]
                values = [vocabulary.get(ring[N*q+j], -2) for j in slots]
                candidates.append((q+1, direction, start+1, values))
    return col, np.array([x[3] for x in candidates]), candidates


def stats(draws, candidates):
    first = (draws[:,None,:N] == candidates[None,:,:]).sum(axis=2)
    second = (draws[:,None,N:] == candidates[None,:,:]).sum(axis=2)
    # Tie rule is fixed: first quarter, forward then backward, lowest starting slot.
    train_index = first.argmax(axis=1)
    joint = first + second
    joint_index = joint.argmax(axis=1)
    idx = np.arange(len(draws))
    return joint[idx,joint_index], second[idx,train_index], joint_index, train_index


def run(raw, edition, lenient, trials, seed):
    ring, margin = material(raw)
    col, arrangements, metadata = setup(ring, margin, lenient)
    full, held, joint_idx, train_idx = stats(col[None,:], arrangements)
    row = {'edition':edition, 'comparison':'strip_following_v' if lenient else 'exact',
           'tested_quarter_origins_directions':len(metadata), 'trials':trials, 'seed':seed}
    for how,idx in [('best34',int(joint_idx[0])),('fit17',int(train_idx[0]))]:
        q,d,s,_ = metadata[idx]
        row.update({f'{how}_quarter':q,f'{how}_direction':('forward' if d==1 else 'backward'),
                    f'{how}_origin_slot':s})
        for part, offset in [('first',0),('second',N)]:
            hits = np.flatnonzero(col[offset:offset+N]==arrangements[idx])
            row[f'{how}_{part}_hits'] = len(hits)
            row[f'{how}_{part}_matching_margin_loci'] = ' '.join(str(16+offset+x) for x in hits)
    row['joint_matches_of_34'] = int(full[0])
    for scheme in ['all_positions', 'paired_positions']:
        rng = np.random.default_rng(seed)
        nulls = []
        for batch_at in range(0,trials,256):
            size = min(256,trials-batch_at)
            width = 34 if scheme == 'all_positions' else N
            idx = rng.random((size,width)).argsort(axis=1)
            if width == N: idx=np.concatenate((idx,idx+N),axis=1)
            best, test, _, _ = stats(col[idx],arrangements)
            nulls.append(np.stack((best,test)))
        both = np.concatenate(nulls,axis=1)
        for pos, observed, method in [(0,full[0],'joint'),(1,held[0],'heldout')]:
            sample = both[pos]
            extreme = int((sample>=observed).sum())
            row[f'{scheme}_{method}_nullmean'] = round(sample.mean(),4)
            row[f'{scheme}_{method}_ge'] = extreme
            row[f'{scheme}_{method}_upper_p'] = round((extreme+1)/(trials+1),5)
    return row


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--inputs',type=Path)
    p.add_argument('--output',type=Path,default=Path(__file__).parent);p.add_argument('--trials',type=int,default=20000)
    args=p.parse_args();rows=[]
    for edition in SOURCES:
        raw=read_source(edition,args.inputs)
        for lenient in ([False,True] if edition=='ZL3b-n.txt' else [False]):
            rows.append(run(raw,edition,lenient,args.trials,20261130))
    args.output.mkdir(parents=True,exist_ok=True)
    with (args.output/'margin-order-test.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
