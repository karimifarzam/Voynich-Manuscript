"""Replay the f66r nearest-sign word test with Python 3.10+."""
import csv
import re
from pathlib import Path
from statistics import mean

ROOT=Path(__file__).resolve().parent
GLYPH=r"(?:c[kptf]h|ch|sh|@[0-9]+;|[a-z])"


def main():
    with (ROOT/"f66-left-pairs.csv").open() as f:
        pairs=list(csv.DictReader(f))
    with (ROOT/"f66-rows-register.csv").open() as f:
        signs=[r for r in csv.DictReader(f) if r["column"]=="single_sign"]
    def nearest(y):
        return min(signs,key=lambda s:abs(int(s["y_px"])-y))
    n=len(pairs)
    all_rows=[]; summary=[]
    for registration, shift in (("measured",0),("minus_two",-2),("plus_two",2),("stable_only",0)):
        for edition, short in (("ZL3b-n","ZL"),("IT2a-n","IT")):
            assigned=[]
            for row in pairs:
                y=int(row["word_y_px"])
                sign=nearest(y+shift)[edition]
                if registration=="stable_only" and nearest(y-2)!=nearest(y+2):
                    sign=""
                assigned.append(sign)
            for test in ("either_edge","anywhere","initial","final"):
                rotated=[]
                for offset in range(n):
                    hits=0; readable=0
                    for j,sign in enumerate(assigned):
                        word=pairs[(j+offset)%n][short+"_word"]
                        if not (re.fullmatch(GLYPH,sign) and re.fullmatch(f"(?:{GLYPH})+",word)):
                            continue
                        glyphs=re.findall(GLYPH,word)
                        region={"either_edge":[glyphs[0],glyphs[-1]], "anywhere":glyphs,
                                "initial":[glyphs[0]], "final":[glyphs[-1]]}[test]
                        readable+=1; hits+=sign in region
                    rotated.append(hits/readable)
                    all_rows.append(dict(edition=edition,registration=registration,test=test,rotation=offset,
                                         readable=readable,matches=hits,rate=hits/readable))
                summary.append(dict(edition=edition,registration=registration,test=test,
                                    observed_rate=rotated[0],mean_rotation_rate=mean(rotated),
                                    rotations_equalling_or_exceeding=sum(r>=rotated[0] for r in rotated),
                                    rotations=n))
    for name,rows in (("rotations",all_rows),("results",summary)):
        with (ROOT/("f66-left-"+name+".csv")).open("w",newline="") as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)


if __name__=="__main__":
    main()
