"""Fit a two-donor copying mixture and test it on the original reserved ending families."""
import argparse
import csv
import random
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import accumulate
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "text-analysis/decipherment" / "paradigms"))
import ending_test as prior

SEED = 20261201
IDENTITY = ("identity", "", "")


def allowed(word):
    return len(word) < 4 or prior.is_train_stem(word[:-2])


@lru_cache(maxsize=150_000)
def rules_between(source, target):
    if not source or source == target or abs(len(source) - len(target)) > 2:
        return ()
    rules = set()
    for remove in range(3):
        keep = len(source) - remove
        add = len(target) - keep
        if keep < 2 or not 0 <= add <= 2:
            continue
        if source[remove:] == target[add:]:
            rules.add(("prefix", source[:remove], target[:add]))
        if source[:keep] == target[:keep]:
            rules.add(("suffix", source[keep:], target[keep:]))
    if len(source) == len(target) and len(source) >= 3:
        differences = [i for i,(a,b) in enumerate(zip(source,target)) if a != b]
        if len(differences) == 1:
            i = differences[0]
            if 0 < i < len(source)-1 and source.index(source[i]) == i:
                rules.add(("internal", source[i], target[i]))
    return tuple(sorted(rules))


def apply(source, rule):
    if not source:
        return None
    kind, old, new = rule
    if kind == "identity":
        return source
    if kind == "internal":
        i = source.find(old)
        return source[:i]+new+source[i+1:] if 0 < i < len(source)-1 else None
    if len(source)-len(old) < 2:
        return None
    if kind == "prefix":
        return new+source[len(old):] if source.startswith(old) else None
    return source[:len(source)-len(old)]+new if source.endswith(old) else None


def transitions(loci, parity):
    items = []
    for words, _, meta, kind in loci.values():
        if kind not in ("P0","P1") or (ord(meta["Q"])-64)%2 != parity:
            continue
        for i in range(1,len(words)):
            source, target = words[i-1:i+1]
            if prior.BARRIER in (source,target) or not allowed(source):
                continue
            earlier = words[i-2] if i >= 2 else ""
            if earlier == prior.BARRIER or not allowed(earlier):
                earlier = ""
            items.append((meta["I"], source, earlier, target))
    return items


class Background:
    def __init__(self, items):
        self.counts = defaultdict(Counter)
        self.all = Counter()
        for section, _, _, word in items:
            self.counts[section][word] += 1
            self.all[word] += 1
        self.n = self.all.total()
        self.ns = {sec:c.total() for sec,c in self.counts.items()}
        self.lex = {}
        for sec,c in [("*",self.all),*self.counts.items()]:
            words,counts = zip(*sorted(c.items()))
            self.lex[sec] = words, list(accumulate(counts))

    def prob(self, section, word):
        n = self.ns.get(section,0)
        return (self.counts.get(section,{}).get(word,0)+64*self.all[word]/self.n)/(n+64)

    def draw(self, section, rng):
        n = self.ns.get(section,0)
        sec = section if rng.random()*(n+64)<n else "*"
        words,cum = self.lex[sec]
        return words[bisect_right(cum,rng.randrange(cum[-1]))]


def refine_map(matrix, weights):
    """Damped Newton sensitivity for the *same* mixture posterior and simplex."""
    prior_mass = .5
    size = len(weights)

    def objective(values):
        probabilities = np.einsum("ij,j->i", matrix, values)
        return np.log(probabilities).sum() + prior_mass*np.log(values).sum()

    previous = objective(weights)
    for iteration in range(1, 61):
        prob = np.einsum("ij,j->i", matrix, weights)
        scaled = matrix / prob[:, None]
        gradient = scaled.sum(axis=0) + prior_mass/weights
        curvature = scaled.T @ scaled + np.diag(prior_mass/weights**2)
        constrained = np.empty((size+1,size+1))
        constrained[:size,:size] = curvature
        constrained[-1,:] = 1
        constrained[:,-1] = 1
        constrained[-1,-1] = 0
        direction = np.linalg.solve(constrained, np.append(gradient,0.))[:-1]
        negative = direction < 0
        scale = min(1., .99*min(-weights[negative]/direction[negative])) if negative.any() else 1.
        for _ in range(50):
            candidate = weights + scale*direction
            candidate /= candidate.sum()
            value = objective(candidate)
            if value >= previous-1e-9:
                break
            scale /= 2
        else:
            raise RuntimeError("Could not increase the training objective")
        delta = np.max(np.abs(candidate-weights))
        weights = candidate
        previous = value
        if delta < 1e-8:
            return weights, iteration, delta
    raise RuntimeError("Newton sensitivity did not converge")


class Model:
    def __init__(self, items):
        self.bg = Background(items)
        support = Counter()
        for _,a,b,w in items:
            for d in (a,b):
                support.update(rules_between(d,w))
        ranked = sorted(support,key=lambda r:(-support[r],r))[:48]
        self.rules = [IDENTITY]+ranked
        self._outs = lru_cache(maxsize=50000)(self.outputs)
        n = len(items)
        k = len(self.rules)
        matrix = np.empty((n,1+2*k))
        for i,(sec,a,b,w) in enumerate(items):
            bg = self.bg.prob(sec,w)
            matrix[i,0] = bg
            for lag, donor in enumerate((a,b)):
                outputs = self._outs(donor)
                matrix[i,1+lag*k:1+(lag+1)*k] = [
                    bg if val is None else float(val==w) for val in outputs]
        # Limit BLAS thread overhead on this small fixed-column design via einsum.
        weights = np.full(matrix.shape[1],1/matrix.shape[1])
        for iterations in range(1,201):
            total = np.einsum("ij,j->i",matrix,weights)
            counts = weights*np.einsum("ij,i->j",matrix,1/total)
            new = (counts+.5)/(n+.5*len(weights))
            delta = np.abs(new-weights).max()
            weights = new
            if delta < 1e-8:
                break
        self.refined_weights,self.refined_iterations,self.refined_delta = refine_map(matrix,weights.copy())
        self.weights, self.iterations, self.last_delta = weights, iterations, delta
        self.cumulative = list(accumulate(weights))
        assert np.isclose(sum(weights),1)
        self._channel = lru_cache(maxsize=100_000)(self.channel)

    def outputs(self, donor):
        return tuple(apply(donor,r) for r in self.rules)

    def channel(self, donor, index):
        return apply(donor,self.rules[index])

    def draw(self, section, a, b, rng):
        branch = bisect_right(self.cumulative,rng.random())
        if branch:
            lag, index = divmod(branch-1,len(self.rules))
            result = self._channel((a,b)[lag],index)
            if result is not None:
                return result
        return self.bg.draw(section,rng)

    def categorical(self, r, bins):
        # Conditional distribution, integrating over innovations and every edit.
        p0 = np.array([self.bg.prob(r.layout,w) for w in bins[:-1]]+[0.])
        p0[-1] = 1-sum(p0)
        k = len(self.rules)
        prediction = np.zeros_like(p0)
        applied = 0.
        for lag,donor in enumerate((r.stem+r.ending, r.prev if r.prev!=prior.BARRIER else "")):
            for value,weight in zip(self._outs(donor),self.weights[1+lag*k:1+(lag+1)*k]):
                if value is not None:
                    prediction[bins.index(value) if value in bins else -1] += weight
                    applied += weight
        prediction += (1-applied)*p0
        assert np.isclose(prediction.sum(),1.) and np.min(prediction)>0
        return p0,prediction,applied


def split(rows, parity):
    train = [r for r in rows if r.quire%2==parity and prior.is_train_stem(r.stem)]
    test = [r for r in rows if r.quire%2!=parity and not prior.is_train_stem(r.stem)]
    assert set(r.stem for r in train).isdisjoint(r.stem for r in test)
    trio,_ = prior.discover(prior.families(train))
    fit = prior.matching(train,prior.families(train),trio)
    held = prior.matching(test,prior.families(test),trio)
    frequency = Counter(r.stem+r.ending for r in test)
    samples = defaultdict(list)
    for r in held:
        if prior.outcome(r,"following token") is not None:
            samples[cell(r,frequency)].append(r)
    groups = {k:g for k,g in samples.items() if len({r.ending for r in g})>=2}
    encode,bits,_ = prior.fit(fit,trio,"following token")
    bins = list(bits[trio[0]])
    marginal = Counter(encode(y) for r in fit if (y:=prior.outcome(r,"following token")))
    p = np.array([(marginal[k]+.5)/(marginal.total()+.5*len(bins)) for k in bins])
    scores = {e:np.array([d[k] for k in bins]) for e,d in bits.items()}
    direct = {e:p*2**weights for e,weights in scores.items()}
    assert all(np.isclose(probs.sum(),1) for probs in direct.values())
    return trio,bins,scores,direct,groups,frequency


def cell(r, counts):
    return r.quire,r.layout,r.hand,len(r.stem),counts[r.stem+r.ending].bit_length(),r.stem


def centered(group,scores):
    return np.mean([scores[r.ending] for r in group],axis=0)


def anchor_test(model,bins,scores,direct,groups,rng,draws):
    observed,contrasts,category,panels,active = [],[],[],[],[]
    probs = defaultdict(list)
    for group in groups.values():
        center = centered(group,scores)
        for r in group:
            w = r.after
            y = bins.index(w) if w in bins else len(bins)-1
            delta = scores[r.ending]-center
            observed.append(delta[y])
            contrasts.append(delta)
            category.append(y)
            panels.append(r.locus.split(".")[0])
            background,copied,fired = model.categorical(r,bins)
            active.append(fired)
            for name, values in [("section marginal",background),("local copying",copied),
                                 ("ending classifier",direct[r.ending])]:
                probs[name].append(values)
    rows=[]
    observed=np.array(observed)
    diffs=np.array(contrasts)
    i=np.arange(len(category))
    unique_page=sorted(set(panels))
    ids=np.array([unique_page.index(p) for p in panels])
    picks=rng.integers(0,len(unique_page),(draws,len(unique_page)))
    counts=np.bincount(ids)[picks].sum(axis=1)
    for name,values in probs.items():
        v=np.array(values)
        expect=(v*diffs).sum(axis=1)
        residue=observed-expect
        limits=np.percentile(np.bincount(ids,weights=residue)[picks].sum(axis=1)/counts,[2.5,97.5])
        cdf=np.cumsum(v,axis=1)
        sims=[]
        for _ in range(draws):
            y=(rng.random((len(i),1))>cdf[:,:-1]).sum(axis=1)
            sims.append(np.mean(diffs[i,y]))
        lo,hi=np.percentile(sims,[2.5,97.5])
        rows.append(dict(model=name,matched_targets=len(i),panels=len(unique_page),
                         stems=len({key[-1] for key in groups}),cells=len(groups),
                         next_word_logloss_bits=-np.log2(v[i,category]).mean(),
                         observed_excess_bits=observed.mean(),model_expected_excess_bits=expect.mean(),
                         simulation_low=lo,simulation_high=hi,observed_minus_model=residue.mean(),
                         panel_boot_low=limits[0],panel_boot_high=limits[1],
                         mean_applicable_copy_mass=np.mean(active) if name=="local copying" else ""))
    return rows


def free_passages(loci,parity,model,bins,scores,groups,freq,repeats,seed):
    # Preserve only the held-out structural template. A short tuple is precomputed for
    # each slot; no observed word is passed to the generator or copied into a passage.
    lines=[]
    for words,_,meta,kind in loci.values():
        q=ord(meta["Q"])-64
        if kind in ("P0","P1") and q%2 != parity and words:
            lines.append((q,meta["I"],meta.get("H",""),[w!=prior.BARRIER for w in words]))
    forms_by_cell={k:set(r.stem+r.ending for r in g) for k,g in groups.items()}
    real_forms=set.union(*forms_by_cell.values())
    res=[]
    for rep in range(repeats):
        rng=random.Random(seed+rep)
        hits=defaultdict(list)
        present=set()
        slots=0
        for q,sec,hand,mask in lines:
            a=b=""
            generated=[]
            for clean in mask:
                if clean:
                    nxt=model.draw(sec,a,b,rng)
                    slots+=1
                    generated.append(nxt)
                    b,a=a,nxt
                else:
                    a=b=""
                    generated.append(None)
            for i in range(1,len(generated)-1):
                w,nxt=generated[i:i+2]
                if w not in real_forms or not nxt:
                    continue
                k=(q,sec,hand,len(w)-2,freq[w].bit_length(),w[:-2])
                if w in forms_by_cell.get(k,()):
                    hits[k].append((w[-2:],bins.index(nxt) if nxt in bins else len(bins)-1))
                    present.add(w)
        gain=0
        used=0
        kept=set()
        for k,g in hits.items():
            if len({e for e,y in g})<2:
                continue
            kept.add(k)
            center=np.mean([scores[e] for e,y in g],axis=0)
            gain+=sum(scores[e][y]-center[y] for e,y in g)
            used+=len(g)
        res.append(dict(replicate=rep+1,generated_clean_slots=slots,available_real_forms=len(real_forms),
                        forms_hit_in_real_cells=len(present),available_real_cells=len(groups),
                        cells_with_two_endings=len(kept),stems_scored=len({k[-1] for k in kept}),
                        scored_targets=used,generated_excess_bits=gain/used if used else ""))
    return res


def write(path,rows):
    with path.open("w",encoding="utf-8",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=rows[0],lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k:f"{v:.7f}" if isinstance(v,(float,np.floating)) else v for k,v in row.items()})


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs",type=Path,default=ROOT/"inputs/transcriptions")
    parser.add_argument("--output",type=Path,default=Path(__file__).parent)
    parser.add_argument("--passages",type=int,default=30)
    parser.add_argument("--draws",type=int,default=999)
    args=parser.parse_args()
    if min(args.passages,args.draws)<1:
        parser.error("replicate counts must be positive")
    args.output.mkdir(parents=True,exist_ok=True)
    tables={k:[] for k in ("anchors","rules","passages","optimizer")}
    for ed,edition in enumerate(prior.SOURCES):
        loci=prior.read_loci(prior.read_source(edition,args.inputs))
        records=prior.extract(loci)
        for parity in (0,1):
            trio,bins,scores,direct,groups,freq=split(records,parity)
            items=transitions(loci,parity)
            m=Model(items)
            seed=SEED+100000*ed+1000*parity
            ctx=dict(edition=edition,training_quires="odd" if parity else "even",
                     test_quires="even" if parity else "odd",endings="/".join(trio))
            rr=anchor_test(m,bins,scores,direct,groups,np.random.default_rng(seed),args.draws)
            tables["anchors"] += [{**ctx,**r} for r in rr]
            for i,weight in enumerate(m.weights):
                donor,rule = ("fresh",("background","","")) if not i else (
                    ("current","previous")[(i-1)//len(m.rules)],m.rules[(i-1)%len(m.rules)])
                tables["rules"].append({**ctx,"training_transitions":len(items),"iterations":m.iterations,
                    "last_max_weight_step":m.last_delta,"donor":donor,"operation":rule[0],
                    "remove":rule[1],"insert":rule[2],"mixture_weight":weight})
            free=free_passages(loci,parity,m,bins,scores,groups,freq,args.passages,seed+50000)
            tables["passages"] += [{**ctx,**r} for r in free]
            print(edition,ctx["training_quires"],"known targets",rr[0]["matched_targets"],flush=True)
            m.weights = m.refined_weights
            sensitivity = anchor_test(m,bins,scores,direct,groups,np.random.default_rng(seed),args.draws)[1]
            tables["optimizer"].append({**ctx,"training_transitions":len(items),
                "extra_newton_steps":m.refined_iterations,"last_max_weight_step":m.refined_delta,
                "matched_targets":sensitivity["matched_targets"],
                **{k:sensitivity[k] for k in ("next_word_logloss_bits","model_expected_excess_bits",
                    "observed_minus_model","mean_applicable_copy_mass")}})
            m._outs.cache_clear()
            m._channel.cache_clear()
    for name,table in tables.items():
        write(args.output/f"copying-{name}.csv",table)


if __name__=="__main__":
    main()
