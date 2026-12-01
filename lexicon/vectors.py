"""Build and query named, sparse TF-IDF word-form vectors for the two IVTFF editions."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import groupby
from pathlib import Path
import re
import math
import tempfile

import numpy as np


HERE = Path(__file__).resolve().parent
DATA = HERE / "vector-data"
FORMAT = 1
FAMILIES = ("page", "layout", "neighbors", "glyphs", "order")
PROFILES = {"all": FAMILIES, "context": FAMILIES[:3], "shape": FAMILIES[3:]}
# The extended identifiers and otherwise unrecognized marks are opaque units in the
# optional all-readings view. The clean words agree with boundaries.ivtff.UNIT.
UNIT = re.compile(r"@\d+;|c[tkpf]h|ch|sh|.", re.DOTALL)
SEP = {"^": "start", ".": "clear", ",": "doubtful", "-": "drawing"}

ROWS = """
SELECT o.folio, o.locus, o.slot, o.word, o.clean, o.sep, o.para_start, o.para_end,
       o.kind, o.register, p.quire, p.section, p.language, l.hand
FROM occurrences AS o
JOIN folios AS p ON p.edition = o.edition AND p.folio = o.folio
JOIN lines AS l ON l.edition = o.edition AND l.folio = o.folio AND l.locus = o.locus
WHERE o.edition = ? ORDER BY o.edition_position
"""


def units(word):
    return UNIT.findall(word)


def spelling_features(word):
    signs = units(word)
    feats = Counter("glyphs|unit=" + u for u in signs)
    ordered = ["^", *signs, "$"]
    for n in (2, 3):
        for start in range(len(ordered) - n + 1):
            feats[f"order|{n}-gram=" + " ".join(ordered[start : start + n])] += 1
    return feats


def line_features(line, scope, totals):
    for j, r in enumerate(line):
        if scope == "clean" and not r["clean"]:
            continue
        f = totals[r["word"]]
        f["page|panel=" + r["folio"]] += 1
        for key in ("register", "kind", "section", "quire", "language", "hand"):
            value = r[key]
            if value not in (None, ""):
                f["layout|" + key + "=" + str(value)] += 1
        if len(line) == 1:
            role = "alone"
        elif j == 0:
            role = "first"
        elif j == len(line) - 1:
            role = "last"
        else:
            role = "interior"
        f["layout|slot=" + role] += 1
        if len(line) > 1:
            # Edge-normalized position; use three bins including both outer positions.
            third = min(2, (3 * j) // (len(line) - 1))
            f["layout|relative third=" + ("first", "middle", "last")[third]] += 1
        for key in ("para_start", "para_end"):
            if r[key]:
                f["layout|" + key] += 1
        if j:
            f["layout|before=" + SEP[r["sep"]]] += 1
        if j + 1 < len(line):
            f["layout|after=" + SEP[line[j + 1]["sep"]]] += 1
        # The context is the literal adjacent token on the same locus. A drawing,
        # unclean token or locus boundary cannot supply a word neighbor.
        if not r["clean"]:
            continue
        if j and r["sep"] in (".", ",") and line[j - 1]["clean"]:
            f["neighbors|left " + SEP[r["sep"]] + "=" + line[j - 1]["word"]] += 1
        if j + 1 < len(line):
            nxt = line[j + 1]
            if nxt["sep"] in (".", ",") and nxt["clean"]:
                f["neighbors|right " + SEP[nxt["sep"]] + "=" + nxt["word"]] += 1


def build(conn, edition, scope, outdir):
    source_sha = conn.execute(
        "SELECT value FROM metadata WHERE key=?", (edition + "_sha256",)
    ).fetchone()[0]
    totals = defaultdict(Counter)
    records = conn.execute(ROWS, (edition,))
    for _, group in groupby(records, key=lambda r: (r["folio"], r["locus"])):
        line = list(group)
        assert [r["slot"] for r in line] == list(range(len(line)))
        line_features(line, scope, totals)
    words = sorted(totals)
    frequencies = Counter()
    for word in words:
        totals[word].update(spelling_features(word))
        frequencies.update(totals[word].keys())
    features = sorted(frequencies)
    columns = {name: n for n, name in enumerate(features)}
    family = np.array(
        [FAMILIES.index(name.split("|", 1)[0]) for name in features], dtype=np.uint8
    )
    idf = np.array(
        [1 + np.log((1 + len(words)) / (1 + frequencies[name])) for name in features]
    )
    indices, weights, indptr = [], [], [0]
    for word in words:
        entries = sorted((columns[f], n) for f, n in totals[word].items())
        ids = np.array([a for a, _ in entries], dtype=np.int32)
        vals = (1 + np.log([b for _, b in entries])) * idf[ids]
        groups = family[ids]
        lengths = np.bincount(groups, weights=vals**2, minlength=len(FAMILIES))
        vals /= np.sqrt(lengths[groups] * np.count_nonzero(lengths))
        indices.extend(ids)
        weights.extend(vals)
        indptr.append(len(indices))
    outdir.mkdir(parents=True, exist_ok=True)
    target = outdir / f"{edition}-{scope}.npz"
    with tempfile.NamedTemporaryFile(dir=outdir, suffix=".npz", delete=False) as temp:
        temp_path = Path(temp.name)
    try:
        np.savez_compressed(
            temp_path,
            format=FORMAT,
            edition=edition,
            scope=scope,
            source_sha=source_sha,
            words=np.array(words),
            features=np.array(features),
            family=family,
            indices=np.array(indices, dtype=np.int32),
            indptr=np.array(indptr, dtype=np.int32),
            weights=np.array(weights, dtype=np.float32),
        )
        temp_path.replace(target)
    finally:
        temp_path.unlink(missing_ok=True)
    return target


class WordVectors:
    def __init__(self, path):
        with np.load(path, allow_pickle=False) as data:
            if int(data["format"]) != FORMAT:
                raise ValueError("Unrecognized word-vector format")
            self.edition = str(data["edition"])
            self.scope = str(data["scope"])
            self.source_sha = str(data["source_sha"])
            self.words = data["words"].tolist()
            self.features = data["features"].tolist()
            self.family = data["family"]
            self.indptr = data["indptr"]
            self.indices = data["indices"]
            self.weights = data["weights"]
        self.row_id = {w: i for i, w in enumerate(self.words)}
        self.rows = np.repeat(
            np.arange(len(self.words), dtype=np.int32), np.diff(self.indptr)
        )

    def row(self, i):
        lo, hi = self.indptr[i : i + 2]
        return self.indices[lo:hi], self.weights[lo:hi].astype(float)

    def named_vector(self, word, families, limit=None):
        ids, weights = self.row(self.row_id[word])
        selected = np.isin(self.family[ids], [FAMILIES.index(f) for f in families])
        ids, weights = ids[selected], weights[selected]
        if len(weights):
            weights /= np.linalg.norm(weights)
        order = np.argsort(-weights, kind="stable")[:limit]
        return [
            {"feature": self.features[ids[j]], "weight": float(weights[j])}
            for j in order
        ]

    def nearest(self, word, families, limit, explain):
        i = self.row_id[word]
        q_ids, q_weights = self.row(i)
        keep = np.isin(self.family, [FAMILIES.index(f) for f in families])
        # One exact sparse matrix/vector product, with both sides renormalized
        # after selecting feature families. Identical scores break alphabetically.
        query = np.zeros(len(self.features))
        query[q_ids] = q_weights * keep[q_ids]
        scores = np.bincount(
            self.rows, self.weights * query[self.indices], minlength=len(self.words)
        )
        squared = self.weights.astype(float) ** 2 * keep[self.indices]
        norms = np.sqrt(np.bincount(self.rows, squared, minlength=len(self.words)))
        if norms[i] == 0:
            return []
        denom = norms * norms[i]
        np.divide(scores, denom, out=scores, where=denom > 0)
        scores[i] = 0
        results = []
        for j in np.argsort(-scores, kind="stable")[:limit]:
            if scores[j] <= 0:
                break
            ids, values = self.row(j)
            shared, a, b = np.intersect1d(
                q_ids, ids, assume_unique=True, return_indices=True
            )
            contribution = q_weights[a] * values[b] * keep[shared] / denom[j]
            positive = np.flatnonzero(contribution > 0)
            ranked = positive[np.argsort(-contribution[positive], kind="stable")][
                :explain
            ]
            family_sums = np.bincount(
                self.family[shared], contribution, minlength=len(FAMILIES)
            )
            results.append(
                {
                    "word": self.words[j],
                    "cosine": float(min(scores[j], 1)),
                    "by_family": {
                        f: float(family_sums[k])
                        for k, f in enumerate(FAMILIES)
                        if family_sums[k] > 0
                    },
                    "shared": [
                        {
                            "feature": self.features[shared[k]],
                            "contribution": float(contribution[k]),
                        }
                        for k in ranked
                    ],
                }
            )
        return results


def check_index(conn, edition, scope, path):
    """Check coverage, norms and an exact top match via independent scalar arithmetic."""
    db = WordVectors(path)
    expected = [
        r[0]
        for r in conn.execute(
            "SELECT DISTINCT word FROM occurrences WHERE edition=? AND (?='all' OR clean=1) ORDER BY word",
            (edition, scope),
        )
    ]
    if expected != db.words:
        raise AssertionError("Vector vocabulary differs from the concordance")
    norms = np.add.reduceat(db.weights.astype(float) ** 2, db.indptr[:-1])
    if not np.allclose(norms, 1, atol=2e-7, rtol=0):
        raise AssertionError("An indexed row is not unit length")
    allowed = {FAMILIES.index(f) for f in PROFILES["context"]}
    i = db.row_id["qokedy"]

    def selected(j):
        ids, weights = db.row(j)
        return {
            int(k): float(v) for k, v in zip(ids, weights) if db.family[k] in allowed
        }

    query = selected(i)
    qnorm = math.sqrt(math.fsum(x * x for x in query.values()))
    best = -1.0
    for j in range(len(db.words)):
        if j == i:
            continue
        weights = selected(j)
        norm = math.sqrt(math.fsum(x * x for x in weights.values()))
        if norm:
            dot = math.fsum(query.get(k, 0.0) * v for k, v in weights.items())
            best = max(best, dot / (qnorm * norm))
    result = db.nearest("qokedy", PROFILES["context"], 1, len(db.features))[0]
    if (
        abs(result["cosine"] - best) > 1e-10
        or abs(sum(s["contribution"] for s in result["shared"]) - best) > 1e-10
    ):
        raise AssertionError(
            "Cosine or its feature contributions differ from direct arithmetic"
        )
    print(
        f"{edition} {scope}: {len(db.words):,} types, {len(db.features):,} features, "
        f"{len(db.indices):,} entries; coverage, norms and direct retrieval agree."
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--database", type=Path, help="optional uncompressed concordance SQLite file"
    )
    parser.add_argument("--output", type=Path, default=DATA)
    parser.add_argument(
        "--check",
        action="store_true",
        help="verify existing vector files against the concordance without rebuilding",
    )
    parser.add_argument("--edition", choices=("ZL", "IT", "both"), default="both")
    args = parser.parse_args()
    if __package__:
        from .index import connect
    else:
        from index import connect
    conn = connect(args.database)
    try:
        for ed in ("ZL", "IT") if args.edition == "both" else (args.edition,):
            for scope in ("clean", "all"):
                if args.check:
                    check_index(conn, ed, scope, args.output / f"{ed}-{scope}.npz")
                    continue
                path = build(conn, ed, scope, args.output)
                print(
                    f"{path.name}: {path.stat().st_size:,} bytes, "
                    f"sha256 {sha256(path.read_bytes()).hexdigest()}"
                )
    finally:
        conn.close()


if __name__ == "__main__":
    main()
