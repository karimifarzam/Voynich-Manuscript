"""Compare catalogue counts of drawn stars with the encoded starts in both editions."""
import argparse
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "text-analysis/boundaries"))
import ivtff

# René Zandbergen's per-folio descriptions, linked in each output row.
# f106r has fifteen large signs and one additional tiny attached sign.
COUNTS = {
    "f58r": 3, "f58v": 1, "f103r": 19, "f103v": 14, "f104r": 13, "f104v": 13,
    "f105r": 10, "f105v": 10, "f106r": 16, "f106v": 14, "f107r": 15,
    "f107v": 15, "f108r": 16, "f108v": 16, "f111r": 17, "f111v": 19,
    "f112r": 12, "f112v": 13, "f113r": 16, "f113v": 15, "f114r": 13,
    "f114v": 12, "f115r": 13, "f115v": 13, "f116r": 10,
}


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--output", type=Path, default=HERE / "star-counts.csv")
    path = args.parse_args().output
    pages = {e: {p.name: p for p in ivtff.load(e)} for e in ("ZL", "IT")}
    rows = []
    for name, marks in COUNTS.items():
        quire = 8 if name.startswith("f58") else 20
        starts = {}
        for edition in pages:
            panel = pages[edition][name]
            starts[edition] = sum(t.para_start for line in panel.loci for t in line.tokens)
        rows.append(dict(folio=name, quire=quire, drawn_motifs=marks,
                         large_or_free_motifs=marks - int(name == "f106r"),
                         zl_paragraph_starts=starts["ZL"], it_paragraph_starts=starts["IT"],
                         catalogue=f"https://voynich.nu/q{quire:02}/index.html#{name}"))
    with path.open("w", newline="") as handle:
        write = csv.DictWriter(handle, fieldnames=rows[0], lineterminator="\n")
        write.writeheader()
        write.writerows(rows)


if __name__ == "__main__":
    main()
