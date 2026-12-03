"""Lay out every public scan as a list of text units, and cut the page images.

A unit is one thing a reader would take in at a time: a paragraph, a single
label beside a drawing, one ring of writing round a wheel, one spoke. The
units come from the Zandbergen-Landini transliteration; the scans come from
the public facsimile. Nothing here interprets the text.

    python publications/mystical-reading/six-gates/layout.py            # writes work/layout/*.json and work/img/*.jpg
"""
import csv
import io
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
import ivtff  # noqa: E402

WORK = HERE / "work"
LABELS = {"Lz": "label beside a zodiac figure", "Ls": "label beside a star", "Ln": "label beside a bathing figure",
          "Lt": "label on a tube or channel", "Lc": "label on a vessel", "Lf": "label beside a plant part",
          "Lp": "label beside a plant", "La": "label in a diagram", "Lx": "isolated label", "L0": "label"}
SET_APART = {"Pt": "title line", "Pr": "line set to the right", "Pc": "centred line"}


PREFIXES = (("qo", "and "), ("ol", "upon "), ("l", "to "), ("d", "of "))
GRAMMAR = {"daiin", "dain", "ain", "qol", "dar", "dal", "dol", "dam", "dair", "dor"}


def anchors():
    """The fixed motif for each anchor word, plus the same words behind four common prefixes."""
    with (HERE / "anchors.csv").open(encoding="utf-8") as stream:
        table = {r["eva"]: re.split(r"[;(]", r["motif"])[0].strip() for r in csv.DictReader(stream)}
    derived = {}
    for word, motif in table.items():
        if len(word) < 3 or word in GRAMMAR:
            continue
        for prefix, sense in PREFIXES:
            if prefix + word not in table and not motif.startswith(("and ", "upon ", "to ", "of ")):
                derived.setdefault(prefix + word, sense + motif)
    derived.update(table)
    return derived


MOTIF = anchors()


def text_of(locus):
    return " ".join(t.text for t in locus.tokens)


def gloss_of(locus):
    """The line with every anchor word replaced by its motif and other words by a dot."""
    out, previous, run = [], None, 0
    for token in locus.tokens:
        motif = MOTIF.get(token.text)
        if token.text == previous and motif:
            run += 1
            out[-1] = f"{motif} x{run + 1}"
            continue
        previous, run = token.text, 0
        out.append(motif if motif else ".")
    return " | ".join(out)


def units_of(page):
    """Paragraphs, set-apart lines, labels, rings and spokes of one panel, in transliteration order."""
    units, para = [], None
    counts = {}

    def add(kind, what, loci):
        counts[kind] = counts.get(kind, 0) + 1
        lines = [text_of(l) for l in loci]
        units.append({"id": f"{page.name}.{kind}{counts[kind]}", "kind": what,
                      "loci": f"{loci[0].number}" + (f"-{loci[-1].number}" if len(loci) > 1 else ""),
                      "lines": len(loci), "words": sum(len(l.tokens) for l in loci),
                      "eva": " / ".join(lines),
                      "motifs": " / ".join(gloss_of(l) for l in loci)})

    def close():
        nonlocal para
        if para:
            add("P", "paragraph", para)
        para = None

    for locus in page.loci:
        if not locus.tokens:
            continue
        kind = locus.kind
        if kind in ("P0", "P1", "Pb"):
            if para is None or locus.tokens[0].para_start or locus.locator == "@" and para and kind == "Pb":
                close()
                para = []
            para.append(locus)
            if locus.tokens[-1].para_end:
                close()
        else:
            close()
            if kind in SET_APART:
                add("T", SET_APART[kind], [locus])
            elif kind[0] == "L":
                add("L", LABELS.get(kind, "label"), [locus])
            elif kind[0] == "C":
                add("C", "ring of writing", [locus])
            elif kind[0] == "R":
                add("R", "spoke of writing", [locus])
            else:
                add("X", "other writing", [locus])
    close()
    return units


def register():
    with (ROOT / "inputs/facsimile/scan-register.csv").open(encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def main():
    import pymupdf
    from PIL import Image
    pages = {p.name: p for p in ivtff.load("ZL", ROOT / "inputs/transcriptions")}
    (WORK / "layout").mkdir(parents=True, exist_ok=True)
    (WORK / "img").mkdir(parents=True, exist_ok=True)
    rows, shown, entry = [], {}, 0
    with pymupdf.open(ROOT / "inputs/facsimile" / "Voynich_Manuscript.pdf") as scan:
        for row in register():
            number = int(row["pdf_page"])
            names = [n.strip() for n in row["folio_or_panels"].split("/")]
            panels = []
            for name in names:
                if name in pages and name in shown:
                    # the register lists this panel on two scans; its writing is read on the first
                    panels.append({"panel": name, "read_on_scan": shown[name], "units": []})
                elif name in pages:
                    page = pages[name]
                    shown[name] = number
                    units = units_of(page)
                    if page.section == "stars" and number >= 183:
                        for unit in units:
                            if unit["kind"] == "paragraph":
                                entry += 1
                                unit["entry"] = entry
                    panels.append({"panel": name, "section": page.section, "currier": page.language,
                                   "units": units})
            data = scan.extract_image(scan[number - 1].get_images()[0][0])["image"]
            image = Image.open(io.BytesIO(data)).convert("RGB")
            image.save(WORK / "img" / f"scan-{number:03d}.jpg", "JPEG", quality=92)
            layout = {"scan": number, "label": row["folio_or_panels"], "quire": row["quire"],
                      "class": row["illustration_class"], "pixels": list(image.size), "panels": panels}
            (WORK / "layout" / f"scan-{number:03d}.json").write_text(
                json.dumps(layout, ensure_ascii=False, indent=1), encoding="utf-8")
            rows.append({"scan": number, "panels": row["folio_or_panels"], "quire": row["quire"],
                         "class": row["illustration_class"],
                         "units": sum(len(p["units"]) for p in panels),
                         "words": sum(u["words"] for p in panels for u in p["units"])})
    with (HERE / "pages.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(rows)} scans, {sum(r['units'] for r in rows)} units, {sum(r['words'] for r in rows)} words")


if __name__ == "__main__":
    main()
