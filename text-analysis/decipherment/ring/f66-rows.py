"""Check edge matches in the registered f66r rows. Run with Python 3.10+."""
import csv
import re
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent
GLYPH = r"(?:c[kptf]h|ch|sh|@[0-9]+;|[a-z])"


def edges(text):
    words = [w for w in re.split("[., ]+", text) if w]
    first = re.match(GLYPH, words[0])
    last = words[-1]
    end = re.findall(GLYPH, last)[-1] if re.fullmatch(f"(?:{GLYPH})+", last) else None
    return first[0] if first else None, end


def matching(margins, body, radius):
    for i, y in enumerate(margins):
        j = min(range(len(body)), key=lambda k: abs(y-body[k]))
        pitch = min(abs(body[j]-body[k]) for k in (j-1,j+1) if 0 <= k < len(body))
        nearest = min(range(len(margins)), key=lambda k: abs(margins[k]-body[j]))
        if abs(y-body[j]) <= radius*pitch and nearest == i:
            yield i,j


def main():
    with (ROOT/"f66-rows-register.csv").open(encoding="utf-8") as f:
        data = list(csv.DictReader(f))
    signs = [r for r in data if r["column"]=="single_sign"]
    body = [r for r in data if r["column"]=="body_line"]
    my = [int(r["y_px"]) for r in signs]
    by = [int(r["y_px"]) for r in body]
    results=[]
    for fraction in (.25,.35,.45):
        pairs=list(matching(my,by,fraction))
        for ed in ("ZL3b-n","IT2a-n"):
            usable = [(signs[i][ed], edges(body[j][ed])) for i,j in pairs
                      if re.fullmatch(GLYPH, signs[i][ed]) and all(edges(body[j][ed]))]
            n=len(usable)
            for side in ("initial","final","either"):
                counts=[]
                for shift in range(n):
                    hits=0
                    for i,(sign,_) in enumerate(usable):
                        initial,final=usable[(i+shift)%n][1]
                        hits += ((side!="final" and sign==initial) or (side!="initial" and sign==final))
                    counts.append(hits)
                results.append(dict(edition=ed,radius_fraction=fraction,geometry_pairs=len(pairs),
                                    readable=n,edge=side,matches=counts[0],rotation_mean=mean(counts),
                                    rotation_p=sum(c>=counts[0] for c in counts)/n))
    with (ROOT/"f66-rows-results.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(results[0]))
        w.writeheader()
        w.writerows(results)


if __name__=="__main__":
    main()
