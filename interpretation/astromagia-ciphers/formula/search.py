"""Exact substitution-invariant scan for one independently attested Hebrew formula."""

import argparse
import csv
import re
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "text-analysis"))
from boundaries import ivtff

SOURCE = ("יהוה", "אלהינו", "יהוה")
SHIFTED = ("כוזו", "במוכסז", "כוזו")
KINDS = ("P0", "P1")
METRICS = ("eligible", "length_4_6_4", "outer_words_equal", "forward_outer_pattern",
           "forward_strict", "reverse_outer_pattern", "reverse_strict")


def pattern(words):
    assigned = {}
    return tuple(tuple(assigned.setdefault(c, len(assigned)) for c in w) for w in words)


def reverse(words):
    return tuple(w[::-1] for w in reversed(words))


FORWARD = pattern(SOURCE)
BACKWARD = pattern(reverse(SOURCE))


def classify(words):
    """Nested constraints, with two directions after the common length and word constraints."""
    ans = [1, 0, 0, 0, 0, 0, 0]
    if tuple(map(len, words)) == (4, 6, 4):
        ans[1] = 1
        if words[0] == words[2]:
            ans[2] = 1
            shape = pattern(words)
            ans[3:] = [int(shape[0] == FORWARD[0]), int(shape == FORWARD),
                       int(shape[0] == BACKWARD[0]), int(shape == BACKWARD)]
    return ans


@dataclass
class Word:
    text: str
    clean: bool
    ident: str
    slot: str
    line: int
    gap: bool
    start: bool
    end: bool
    paragraph: int = -1


def locate(edition, join, raw=None, kinds=KINDS):
    if raw is None:
        raw = ivtff.read_bytes(ivtff.EDITIONS[edition])
    edges = {}
    for s in raw.splitlines():
        row = ivtff.LOCUS.match(s)
        if row and row[4] in kinds and row[3] != "!":
            # Keep a drawing interruption at either end of the locus for cross-line triples.
            body = re.sub(r"<(?![-~]>)[^>]*>", "", row[5]).strip("., ")
            edges[f"{row[1]}.{row[2]}"] = (body.startswith(("<->", "<~>")),body.endswith(("<->", "<~>")))
    for page in ivtff.parse(raw):
        rows = []
        closed = set()
        para = 0
        active = -1
        prev_no = None
        for line in page.loci:
            if line.kind not in kinds or not line.tokens:
                active = -1
                prev_no = None
                continue
            if prev_no != line.number-1:
                active = -1
            prev_no = line.number
            groups = []
            for t in line.tokens:
                if join and t.sep == "," and groups and not t.para_start and not groups[-1][-1].para_end:
                    groups[-1].append(t)
                else:
                    groups.append([t])
            words = []
            for g in groups:
                first, last = g[0],g[-1]
                if first.para_start:
                    para += 1
                    active = para
                slot = str(first.index) if len(g)==1 else f"{first.index}-{last.index}"
                words.append(Word("".join(t.text for t in g),all(t.clean for t in g),
                                  line.ident,slot,line.number,first.sep=="-",first.para_start,last.para_end,active))
                if last.para_end:
                    if active != -1:
                        closed.add(active)
                    active = -1
            rows.append((words,edges[line.ident]))
        yield page.name, rows, closed


def windows(rows, closed):
    def allowed(triple):
        a,b,c = triple
        return all(w.clean for w in triple) and not (a.end or b.gap or b.start or b.end or c.gap or c.start)
    for i,(words,flags) in enumerate(rows):
        for j in range(len(words)-2):
            tri=words[j:j+3]
            if allowed(tri):
                yield "within line",tri
        if not i:
            continue
        prev,prev_flags = rows[i-1]
        if prev[-1].line+1 != words[0].line or prev_flags[1] or flags[0]:
            continue
        tail = prev[-2:]+words[:2]
        for j in range(len(tail)-2):
            tri=tail[j:j+3]
            if tri[0].line==tri[-1].line or not allowed(tri):
                continue
            if tri[0].paragraph in closed and len({w.paragraph for w in tri}) == 1:
                yield "across two lines",tri


def fixtures():
    rows=[]
    for name,words,want in [
        ("historical Hebrew shift",SHIFTED, (1,0)),
        ("synthetic repeated outer words only",("abcd", "qwerty","abcd"),(0,0)),
        ("synthetic forward",("okyk","adkoiy","okyk"),(1,0)),
        ("synthetic cross-word failure",("okyk","adkioy","okyk"),(0,0)),
        ("synthetic reverse",reverse(("okyk","adkoiy","okyk")),(0,1))]:
        f=classify(words)
        assert (f[4],f[6]) == want
        rows.append(dict(fixture=name,words=" ".join(words),forward_hit=f[4],reverse_hit=f[6]))
    # Exercise the real IVTFF parser, the paragraph and gap gates, and grouped EVA.
    def pipeline(text, join=False):
        sample = "<f1r> <! $I=T>\n" + text
        actual = Counter()
        for _, parsed, closed in locate("ZL", join, raw=sample):
            for span, triple in windows(parsed, closed):
                words = [tuple(ivtff.UNIT.findall(w.text)) for w in triple]
                result = classify(words)
                actual[span] += result[4]
        return actual

    trials = [
        ("pipeline within a line", "<f1r.1,@P0> <%>okyk.adkoiy.okyk<$>", False, 1, 0),
        ("pipeline across two lines", "<f1r.1,@P0> <%>okyk.adkoiy\n<f1r.2,+P0> okyk<$>", False, 0, 1),
        ("pipeline joined comma", "<f1r.1,@P0> <%>o,kyk.adkoiy.okyk<$>", True, 1, 0),
        ("pipeline retained uncertain gap", "<f1r.1,@P0> <%>o,kyk.adkoiy.okyk<$>", False, 0, 0),
        ("pipeline drawing interruption", "<f1r.1,@P0> <%>okyk.adkoiy<->okyk<$>", False, 0, 0),
        ("pipeline paragraph division", "<f1r.1,@P0> <%>okyk.adkoiy<$>\n<f1r.2,@P0> <%>okyk<$>", False, 0, 0),
    ]
    for name, raw, joined, within, across in trials:
        observed = pipeline(raw, joined)
        assert (observed["within line"], observed["across two lines"]) == (within, across)
        rows.append(dict(fixture=name,words=raw.replace("\n", " / "),forward_hit=within+across,
                         reverse_hit=""))
    return rows


def go():
    summary,candidates=[],[]
    for edition,join in (("IT",False),("ZL",False),("ZL",True)):
        mode = edition + (" joined" if join else " split")
        counts = {(style,span):Counter() for style in ("grouped","constituent")
                  for span in ("within line","across two lines")}
        for panel,rows,closed in locate(edition,join):
            for span,tri in windows(rows,closed):
                for style in ("grouped","constituent"):
                    words=tuple(tuple(ivtff.UNIT.findall(w.text)) if style=="grouped" else tuple(w.text) for w in tri)
                    flags=classify(words)
                    counts[style,span].update(dict(zip(METRICS,flags)))
                    if flags[2]:
                        candidates.append(dict(mode=mode,units=style,span=span,panel=panel,
                                               locus_slots=" | ".join(f"{w.ident}:{w.slot}" for w in tri),
                                               words=" ".join(w.text for w in tri),
                                               forward_outer_pattern=flags[3],forward_strict=flags[4],
                                               reverse_outer_pattern=flags[5],reverse_strict=flags[6]))
        for (style,span), c in counts.items():
            summary.append(dict(mode=mode,units=style,span=span,**{k:c[k] for k in METRICS}))
    return summary,candidates


def write(path, rows):
    with path.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=HERE)
    out=parser.parse_args().output
    out.mkdir(parents=True,exist_ok=True)
    control=fixtures()
    summary,candidates=go()
    write(out/"summary.csv",summary)
    write(out/"candidates.csv",candidates)
    write(out/"fixtures.csv",control)


if __name__=="__main__":
    main()
