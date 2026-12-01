"""Download only the 28 pinned, unannotated source JPGs, checking every checksum."""
import argparse
import csv
import hashlib
import urllib.request
import zipfile
from pathlib import Path

HERE=Path(__file__).resolve().parent
COMMIT="895307e3c8d5fbb5ccb3fe18e0bfc1f73174afbf"


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    output=parser.parse_args().output
    output.parent.mkdir(exist_ok=True,parents=True)
    with (HERE/"image-index.csv").open(newline="") as st:
        items=sorted(csv.DictReader(st),key=lambda r:r["clip"])
    with zipfile.ZipFile(output,"w") as out:
        for r in items:
            name=r["clip"]+".jpg"
            url=f"https://raw.githubusercontent.com/voynichtalk/spaces/{COMMIT}/docs/clips/{name}"
            raw=urllib.request.urlopen(url,timeout=30).read()
            if hashlib.sha256(raw).hexdigest()!=r["source_sha256"]:
                raise ValueError("Checksum mismatch for "+name)
            rec=zipfile.ZipInfo(name,(2026,12,1,0,0,0))
            rec.external_attr=0o644<<16
            out.writestr(rec,raw)


if __name__=="__main__":
    main()
