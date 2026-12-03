"""Test transfer from text-only distributional neighborhoods to unseen herbal images."""
import os
for library in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[library] = "1"

import argparse
import csv
import hashlib
import io
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "text-analysis/boundaries"))
import ivtff

PDF_SHA = "4a74ebc44b92b09b93c1461974b1c432b7a62f30bd80ef89bba9517c4bf8224b"
SEED = 120126


def read(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def write(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def image_table():
    import pymupdf
    from PIL import Image
    pdf = ROOT / "inputs/facsimile/Voynich_Manuscript.pdf"
    assert hashlib.sha256(pdf.read_bytes()).hexdigest() == PDF_SHA
    result = []
    with pymupdf.open(pdf) as doc:
        for record in read(ROOT / "inputs/facsimile/scan-register.csv"):
            face = record["folio_or_panels"]
            if record["illustration_class"] != "herbal" or not re.fullmatch(r"f\d+[rv]", face):
                continue
            page = doc[int(record["pdf_page"]) - 1]
            assert len(page.get_images()) == 1
            content = doc.extract_image(page.get_images()[0][0])["image"]
            im = Image.open(io.BytesIO(content)).convert("RGB")
            w, h = im.size
            box = (int(.15*w), int(.10*h), int(.85*w), int(.85*h))
            a = np.asarray(im.crop(box), dtype=np.int16)
            r, g, b = a.T
            n = int(((b >= r+20) & (b >= g+8) & (b >= 50)).sum())
            crop_n = r.size
            result.append(dict(folio=face, pdf_page=record["pdf_page"], pixels=int(crop_n),
                               blue_pixels=n, per_10000=f"{10000*n/crop_n:.9f}",
                               yale_image=record["yale_image_record"]))
    return result


def get_segments(page):
    for line in page.loci:
        if line.kind not in ("P0", "P1"):
            continue
        segment = []
        for word in line.tokens:
            if word.sep == "-" or not word.clean:
                if segment:
                    yield segment
                segment = []
            if word.clean:
                segment.append(word.text)
        if segment:
            yield segment


class Neighborhood:
    def __init__(self, segments):
        counts = Counter(w for s in segments for w in s)
        self.words = sorted(w for w,n in counts.items() if n >= 12)
        self.counts = np.array([counts[w] for w in self.words])
        index = {w:i for i,w in enumerate(self.words)}
        contexts = sorted(counts, key=lambda w:(-counts[w],w))[:96]
        ci = {w:i for i,w in enumerate(contexts)}
        self.width = len(ci)+1
        self.n = len(index)
        atoms = [w for s in segments for w in s]
        self.targets = np.array([index.get(w, self.n) for w in atoms])
        self.contexts = np.array([ci.get(w,len(ci)) for w in atoms])
        self.groups = np.repeat(np.arange(len(segments)),[len(s) for s in segments])
        self.adj = np.flatnonzero(self.groups[1:] == self.groups[:-1])
        freq = np.abs(np.log(self.counts)[:,None]-np.log(self.counts))
        np.fill_diagonal(freq,np.inf)
        self.baseline = np.argsort(freq,axis=1,kind="stable")[:,:3]

    def fit(self, rng=None):
        order = np.arange(len(self.groups)) if rng is None else np.lexsort((rng.random(len(self.groups)),self.groups))
        target, context = self.targets[order], self.contexts[order]
        features = []
        for left, right in ((self.adj+1,self.adj),(self.adj,self.adj+1)):
            keys = target[left]*self.width+context[right]
            counts = np.bincount(keys,minlength=(self.n+1)*self.width).reshape(self.n+1,self.width)
            marginal = counts.sum(axis=0)/counts.sum()
            row = counts[:self.n]
            features.append(np.sqrt((row+8*marginal)/(row.sum(axis=1)[:,None]+8))-np.sqrt(marginal))
        x = np.concatenate(features,axis=1)
        x /= np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-16)
        sim = x@x.T
        np.fill_diagonal(sim,-np.inf)
        return np.argsort(-sim,axis=1,kind="stable")[:,:3]


def midranks(values):
    """Assign each tied group its average one-based rank."""
    _, group, count = np.unique(values, return_inverse=True, return_counts=True)
    last_rank = np.cumsum(count)
    return (last_rank - (count - 1) / 2)[group]


def rank_correlation(x,y):
    if len(x)<2:
        return 0.
    # Equivalent averages can differ in the last floating-point bit. Round far
    # below the precision of the pixel scores before assigning tied ranks.
    a,b=midranks(np.round(x,12)),midranks(np.round(y,12))
    a-=a.mean()
    b-=b.mean()
    denom=np.linalg.norm(a)*np.linalg.norm(b)
    return float((a@b)/denom) if denom else 0.


class VisualTest:
    def __init__(self, words, faces):
        self.faces = faces
        letters = {w:i for i,w in enumerate(words)}
        self.present = np.zeros((len(faces),len(words)),dtype=float)
        for i,entry in enumerate(faces):
            for w in entry["vocab"]:
                if w in letters:
                    self.present[i,letters[w]]=1
        strata = defaultdict(list)
        for i,e in enumerate(faces):
            strata[e["stratum"]].append(i)
        self.strata=list(strata.values())
        self.value=np.array([e["value"] for e in faces],dtype=float)
        for ids in self.strata:
            self.value[ids] -= self.value[ids].mean()
        sd=self.value.std()
        if sd:
            self.value/=sd
        self.masks=[]
        self.leaf_counts=[]
        for side in (0,1):
            mask=np.array([e["leaf"]%2==side for e in faces])
            self.masks.append(mask)
            leaves={e["leaf"] for e,ok in zip(faces,mask) if ok}
            distinct=sum(np.any(self.present[[j for j,e in enumerate(faces) if e["leaf"]==leaf]],axis=0)
                         for leaf in leaves)
            self.leaf_counts.append(distinct)
        self.good=(self.leaf_counts[0]>=2)&(self.leaf_counts[1]>=2)

    def profiles(self,rng=None):
        y=self.value.copy()
        if rng is not None:
            for ids in self.strata:
                y[ids]=rng.permutation(y[ids])
        out=[]
        for mask,leaves in zip(self.masks,self.leaf_counts):
            present=self.present[mask]
            vals=y[mask]@present/np.maximum(1,present.sum(axis=0))
            out.append(np.where(leaves>=2,vals,0))
        return out

    def score(self, neighbors, profiles):
        out=[]
        for side in (0,1):
            observed=profiles[side][self.good]
            predicted=profiles[1-side][neighbors[self.good]].mean(axis=1)
            out.append(rank_correlation(observed,predicted))
        return np.array(out)


def fold_inputs(edition, images, test):
    training, faces=[],[]
    for page in ivtff.load(edition):
        if not page.quire or not page.quire.isalpha():
            continue
        q=ord(page.quire)-64
        segments=list(get_segments(page))
        if q%2!=test:
            training.extend(segments)
        elif page.name in images and page.language and page.variables.get("H"):
            faces.append(dict(name=page.name, leaf=int(page.leaf),
                              stratum=(q,page.language,page.variables["H"]),
                              value=np.log1p(float(images[page.name]["per_10000"])),
                              vocab={w for s in segments for w in s}))
    return training,faces


def mock():
    rng=np.random.default_rng(507)
    families=rng.permutation(48)%2
    markers=["m"+str(i) for i in range(16)]
    names=["w"+str(i) for i in range(48)]
    train=[]
    for _ in range(70):
        for i in rng.permutation(48).reshape(8,6):
            line=[]
            for w in i:
                m=markers[families[w]*8+rng.integers(8)]
                line.extend([m,names[w],m])
            train.append(line)
    faces=[]
    for q in range(4):
        for j in range(16):
            topic=(j//2)%2
            vocab={w for w,k in zip(names,families) if rng.random() < (.72 if k==topic else .22)}
            faces.append(dict(name=f"mock-{q}-{j}",leaf=16*q+j,
                              stratum=(q,),value=float(topic),vocab=vocab))
    return train,faces


def format_float(value):
    return f"{value:.12f}"


def make_fold(training,faces):
    model=Neighborhood(training)
    vision=VisualTest(model.words,faces)
    nearest=model.fit()
    profiles=vision.profiles()
    return model,vision,nearest,profiles


def evaluate(edition, specs, reps, all_rows):
    summary,controls,candidates,exposures,edges=all_rows
    real,base=[],[]
    folds=[]
    for name, (training,faces) in specs:
        model,view,nearest,profiles=make_fold(training,faces)
        folds.append((model,view,nearest,profiles))
        r=view.score(nearest,profiles)
        b=view.score(model.baseline,profiles)
        real.extend(r)
        base.extend(b)
        for side in (0,1):
            summary.append(dict(edition=edition,heldout_quires=name,target_leaves=("even","odd")[side],
                faces=sum(view.masks[side]),leaves=len({e["leaf"] for e,m in zip(faces,view.masks[side]) if m}),
                training_types=model.n,scored_targets=int(view.good.sum()),text_r=format_float(r[side]),
                frequency_r=format_float(b[side]),gain=format_float(r[side]-b[side])))
        if edition!="synthetic":
            for target,neighbors in enumerate(nearest):
                for rank,donor in enumerate(neighbors,1):
                    edges.append(dict(edition=edition,heldout_quires=name,target=model.words[target],
                        train_count=model.counts[target],eligible_target=int(view.good[target]),
                        neighbor_rank=rank,neighbor=model.words[donor],
                        donor_even_leaves=view.leaf_counts[0][donor],donor_odd_leaves=view.leaf_counts[1][donor],
                        donor_even_profile=format_float(profiles[0][donor]),
                        donor_odd_profile=format_float(profiles[1][donor])))
            for target in np.flatnonzero(view.good):
                predicted=[profiles[1-side][nearest[target]].mean() for side in (0,1)]
                baseline=[profiles[1-side][model.baseline[target]].mean() for side in (0,1)]
                gain=[abs(profiles[side][target]-baseline[side])-abs(profiles[side][target]-predicted[side]) for side in (0,1)]
                candidates.append(dict(edition=edition,heldout_quires=name,word=model.words[target],
                    training_count=model.counts[target],neighbors=" ".join(model.words[i] for i in nearest[target]),
                    frequency_neighbors=" ".join(model.words[i] for i in model.baseline[target]),
                    even_leaves=view.leaf_counts[0][target],odd_leaves=view.leaf_counts[1][target],
                    actual_even=format_float(profiles[0][target]),predicted_even=format_float(predicted[0]),
                    actual_odd=format_float(profiles[1][target]),predicted_odd=format_float(predicted[1]),
                    mean_abs_error_gain=format_float(np.mean(gain))))
            for e,y in zip(faces,view.value):
                exposures.append(dict(edition=edition,heldout_quires=name,folio=e["name"],
                    stratum="/".join(map(str,e["stratum"])),residual=format_float(y),
                    types=" ".join(w for w in model.words if w in e["vocab"])))
    actual=float(np.mean(real)-np.mean(base))
    for control in ("shuffle training line segments","shuffle images within stratum"):
        rng=np.random.default_rng(SEED if control.startswith("shuffle training") else SEED+47)
        null=[]
        for _ in range(reps):
            diffs=[]
            for model,view,nearest,profiles in folds:
                if control.startswith("shuffle training"):
                    n,p=model.fit(rng),profiles
                else:
                    n,p=nearest,view.profiles(rng)
                diffs.extend(view.score(n,p)-view.score(model.baseline,p))
            null.append(np.mean(diffs))
        lo,hi=np.quantile(null,[.025,.975])
        controls.append(dict(edition=edition,control=control,reps=reps,text_r=format_float(np.mean(real)),
            frequency_r=format_float(np.mean(base)),observed_gain=format_float(actual),
            null_mean=format_float(np.mean(null)),observed_minus_null=format_float(actual-np.mean(null)),
            null_low=format_float(lo),null_high=format_float(hi),
            one_sided_p=format_float((1+np.count_nonzero(np.array(null)>=actual))/(reps+1))))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=HERE)
    parser.add_argument("--recount-images",action="store_true")
    parser.add_argument("--reps",type=int,default=199)
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    image_rows=image_table() if args.recount_images else read(HERE/"image-counts.csv")
    images={r["folio"]:r for r in image_rows}
    if args.recount_images:
        write(args.output/"image-counts.csv",image_rows)
    rows=[[],[],[],[],[]]
    for edition in ("ZL","IT"):
        evaluate(edition,[("odd" if test else "even",fold_inputs(edition,images,test)) for test in (1,0)],
                 args.reps,rows)
    evaluate("synthetic",[("artificial",mock())],args.reps,rows)
    for filename,entries in zip(("fold-scores","controls","predictions","test-exposures","neighbors"),rows):
        write(args.output/(filename+".csv"),entries)


if __name__=="__main__":
    main()
