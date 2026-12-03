"""Cross-check statistics from an IVTFF transliteration file (the "own computation" bullets in 04-text-statistics.md).
Usage: python research/knowledge-base/cross-checks.py inputs/transcriptions/ZL3b-n.txt
"""
import re, sys, collections, math

path = sys.argv[1]
pages = {}      # page -> dict of vars
loci = []       # (page, locus_id, flag, ltype, raw_text)
cur = None
with open(path, encoding="latin-1") as f:
    for line in f:
        line = line.rstrip("\n")
        if not line or line.startswith("#"):
            continue
        m = re.match(r"^<(f\w+)>\s*(<!(.*)>)?", line)
        if m and "." not in line.split(">")[0]:
            cur = m.group(1)
            vars_ = dict(re.findall(r"\$(\w)=(\w+)", m.group(3) or ""))
            pages[cur] = vars_
            continue
        m = re.match(r"^<(f\w+)\.(\w+),(.)(\w+)>\s*(.*)$", line)
        if m:
            loci.append((m.group(1), m.group(2), m.group(3), m.group(4), m.group(5)))
        else:
            print("UNPARSED:", line[:80])

def clean(raw, comma_is_space):
    """Return list of segments (split at drawing intrusions <->), each a list of tokens,
    plus flags para_start, para_end."""
    ps = "<%>" in raw
    pe = "<$>" in raw
    t = raw
    t = re.sub(r"<!.*?>", "", t)          # inline comments
    t = t.replace("<%>", "").replace("<$>", "")
    t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)   # alternative readings -> first
    t = t.replace("{", "").replace("}", "")
    t = re.sub(r"@\d+;", "*", t)          # rare high-ascii glyph -> *
    segs = re.split(r"<->|<~>", t)
    out = []
    for s in segs:
        s = re.sub(r"<.*?>", "", s)
        s = s.strip()
        if comma_is_space:
            s = s.replace(",", ".")
        else:
            s = s.replace(",", "")
        toks = [w for w in s.split(".") if w != ""]
        out.append(toks)
    return out, ps, pe

def stats(comma_is_space, label):
    all_tokens = []
    rows = []
    for (pg, lid, flag, lt, raw) in loci:
        segs, ps, pe = clean(raw, comma_is_space)
        toks = [w for s in segs for w in s]
        rows.append((pg, lid, flag, lt, toks, ps, pe, segs))
        all_tokens.extend(toks)
    n = len(all_tokens)
    print(f"== {label}: loci={len(loci)} pages={len(pages)} tokens(all loci)={n}")
    def is_clean(w):
        return re.fullmatch(r"[a-z]+", w) is not None
    cl = [w for w in all_tokens if is_clean(w)]
    print(f"   tokens w/o '?', rare glyphs or other marks: {len(cl)}  (excluded {n-len(cl)})")
    c = collections.Counter(cl)
    hap = sum(1 for w, k in c.items() if k == 1)
    print(f"   types={len(c)} hapax={hap} hapax/types={hap/len(c):.3f} hapax/tokens={hap/len(cl):.3f}")
    ml = sum(len(w) for w in cl) / len(cl)
    def glyphs(w):
        w2 = re.sub(r"c[ktpf]h", "G", w)
        w2 = w2.replace("ch", "C").replace("sh", "S")
        return len(w2)
    mg = sum(glyphs(w) for w in cl) / len(cl)
    mtl = sum(len(w) for w in c) / len(c)
    mtg = sum(glyphs(w) for w in c) / len(c)
    print(f"   mean token length: {ml:.2f} EVA chars; {mg:.2f} glyphs(ch,sh,cXh=1); mean type length: {mtl:.2f} EVA; {mtg:.2f} glyphs")
    print("   top10:", c.most_common(10))
    return rows

rows = stats(False, "uncertain spaces (,) ignored")
rowsC = stats(True, "uncertain spaces (,) counted as word breaks")

def section_stats(rows, label):
    print(f"-- {label}")
    P = [r for r in rows if r[3].startswith("P")]
    L = [r for r in rows if r[3].startswith("L")]
    CR = [r for r in rows if r[3][0] in "CR"]
    def toks(rs): return [w for r in rs for w in r[4] if re.fullmatch(r"[a-z]+", w)]
    for nm, rs in (("paragraph(P)", P), ("label(L)", L), ("circle/radial(C,R)", CR)):
        t = toks(rs)
        if not t: continue
        c = collections.Counter(t)
        hap = sum(1 for k in c.values() if k == 1)
        q = sum(1 for w in t if w.startswith("q")) / len(t)
        ok = sum(1 for w in t if w.startswith(("ok", "ot"))) / len(t)
        print(f"   {nm}: loci={len(rs)} tokens={len(t)} types={len(c)} hapax/types={hap/len(c):.3f} hapax/tokens={hap/len(t):.3f} q-initial={q:.3%} ok/ot-initial={ok:.3%}")
    # paragraph-initial words
    pin = [r[4][0] for r in P if r[5] and r[4]]
    g = sum(1 for w in pin if w[0] in "tkpf")
    cnt = collections.Counter(w[0] for w in pin)
    print(f"   paragraphs (lines with <%>): {len(pin)}; first glyph gallows t/k/p/f: {g} = {g/len(pin):.3%}; dist: {cnt.most_common(8)}")
    # line-final m and g ; share of m tokens that are line-final
    lastw = [r[4][-1] for r in P if r[4]]
    allP = [w for r in P for w in r[4]]
    m_end = sum(1 for w in allP if w.endswith("m"))
    m_end_lf = sum(1 for w in lastw if w.endswith("m"))
    g_end = sum(1 for w in allP if w.endswith("g"))
    g_end_lf = sum(1 for w in lastw if w.endswith("g"))
    print(f"   P lines={len(lastw)}; words ending -m: {m_end}, of which line-final {m_end_lf} = {m_end_lf/max(m_end,1):.3%}; lines ending in -m word: {m_end_lf/len(lastw):.3%}")
    print(f"   words ending -g: {g_end}, of which line-final {g_end_lf} = {g_end_lf/max(g_end,1):.3%}")
    # p / f share in first lines of paragraphs (tokens containing p or f, excluding benched)
    first = [r for r in P if r[5]]
    rest = [r for r in P if not r[5]]
    def has_pf(w): return ("p" in w or "f" in w)
    tf = [w for r in first for w in r[4]]
    tr = [w for r in rest for w in r[4]]
    pf_all = sum(1 for w in tf + tr if has_pf(w))
    pf_first = sum(1 for w in tf if has_pf(w))
    print(f"   words containing p or f (incl. cph/cfh): {pf_all}; in paragraph-first lines: {pf_first} = {pf_first/pf_all:.3%}; first lines hold {len(tf)/(len(tf)+len(tr)):.3%} of P tokens")
    # immediate exact repeats within a line
    rep = 0; pairs = 0; trip = 0
    for r in P:
        for seg in r[7]:
            for i in range(len(seg) - 1):
                pairs += 1
                if seg[i] == seg[i + 1]:
                    rep += 1
            for i in range(len(seg) - 2):
                if seg[i] == seg[i + 1] == seg[i + 2]:
                    trip += 1
    print(f"   immediate repeats within line segments: {rep} of {pairs} adjacent pairs = {rep/pairs:.3%}; triple repeats: {trip}")
    # word-initial glyph at line start vs elsewhere
    li = collections.Counter(r[4][0][0] for r in P if r[4] and not r[5])
    mid = collections.Counter(w[0] for r in P for w in r[4][1:])
    nli = sum(li.values()); nmid = sum(mid.values())
    print("   first glyph of line-initial words (non-paragraph-initial lines):", [(k, f"{v/nli:.1%}") for k, v in li.most_common(8)])
    print("   first glyph of non-line-initial words:", [(k, f"{v/nmid:.1%}") for k, v in mid.most_common(8)])
    # mean length by position
    def L_(ws): 
        ws = [w for w in ws if re.fullmatch(r"[a-z]+", w)]
        return sum(len(w) for w in ws) / len(ws)
    lines = [r[4] for r in P if len(r[4]) >= 3]
    print(f"   mean EVA length: 1st word {L_([l[0] for l in lines]):.2f}, 2nd {L_([l[1] for l in lines]):.2f}, 3rd+ (non-final) {L_([w for l in lines for w in l[2:-1]]):.2f}, last {L_([l[-1] for l in lines]):.2f}")

section_stats(rows, "by locus type, uncertain spaces ignored")

# Currier A/B (page variable $L)
def ab(rows):
    for lang in ("A", "B"):
        t = [w for r in rows if pages[r[0]].get("L") == lang and r[3].startswith("P") for w in r[4] if re.fullmatch(r"[a-z]+", w)]
        n = len(t)
        c = collections.Counter(t)
        print(f"   Currier {lang} (paragraph text): tokens={n} types={len(c)}; -dy {sum(w.endswith('dy') for w in t)/n:.2%}; -edy {sum(w.endswith('edy') for w in t)/n:.2%}; contains 'ed' {sum('ed' in w for w in t)/n:.2%}; qo- {sum(w.startswith('qo') for w in t)/n:.2%}; chol {c['chol']/n:.2%}; chor {c['chor']/n:.2%}; daiin {c['daiin']/n:.2%}; chedy {c['chedy']/n:.2%}; top5 {c.most_common(5)}")
    langs = collections.Counter(pages[p].get("L", "-") for p in pages)
    print("   pages by $L:", dict(langs))
ab(rows)

# benched gallows followed by ch (paragraph text)
cnt_plain = cnt_bench = 0
ex = []
for r in rows:
    if not r[3].startswith("P"): continue
    for w in r[4]:
        cnt_plain += len(re.findall(r"(?<!c)[ktpf]ch", w))
        hits = re.findall(r"c[ktpf]hch", w)
        if hits:
            cnt_bench += len(hits); ex.append((r[0], r[1], w))
print(f"   plain gallows + ch: {cnt_plain}; benched gallows + ch: {cnt_bench}; examples: {ex[:8]}")
