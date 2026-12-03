"""Build the scrolling web guide from the result tables and the facsimile.

Writes publications/web-guide/index.html (a complete page for a browser or GitHub Pages),
publications/web-guide/img/ (three details of the manuscript) and build/web/guide-body.html
(the same page without the document wrapper, for hosts that add their own).

Run from the repository root:  python publications/source/web_guide.py
"""
import csv
import io
import json
import shutil
from pathlib import Path

import pymupdf
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "publications/web-guide"
IMG = OUT / "img"
BODY = ROOT / "build" / "web" / "guide-body.html"
TEMPLATE = Path(__file__).with_name("web_guide.html")
# name: (scan number in the facsimile, crop box as fractions, output width)
CROPS = {
    "pools": (141, (0.29, 0.33, 0.915, 0.93), 900),
}
# name: (image already in the repository, crop box in pixels or None)
DETAILS = {
    "spray": ("interpretation/bridal-plants/figures/figures.jpg", (743, 931, 1406, 1395)),
    "rays": ("interpretation/jewish-mysticism/rose/r4-yale.jpg", None),
}


def table(name, **where):
    with (ROOT / "text-analysis/boundaries" / name).open(encoding="utf-8") as stream:
        return [r for r in csv.DictReader(stream) if all(r[k] == v for k, v in where.items())]


def images():
    if IMG.exists():
        shutil.rmtree(IMG)
    IMG.mkdir(parents=True)
    with pymupdf.open(ROOT / "inputs/facsimile" / "Voynich_Manuscript.pdf") as scan:
        for name, (page, box, width) in CROPS.items():
            data = scan.extract_image(scan[page - 1].get_images()[0][0])["image"]
            image = Image.open(io.BytesIO(data)).convert("RGB")
            image = image.crop(tuple(int(v * (image.width if i % 2 == 0 else image.height))
                                     for i, v in enumerate(box)))
            if image.width > width:
                image = image.resize((width, round(image.height * width / image.width)), Image.LANCZOS)
            image.save(IMG / f"{name}.jpg", "JPEG", quality=86, optimize=True)
    for name, (source, box) in DETAILS.items():
        image = Image.open(ROOT / source).convert("RGB")
        if box:
            image = image.crop(box)
        image.save(IMG / f"{name}.jpg", "JPEG", quality=88, optimize=True)


def data():
    names = {"narrow": "Doubtful, very narrow space", "clear": "Clear space",
             "gap": "A drawing between the words", "line": "Line break", "para": "Paragraph break"}
    boundary = []
    for key, label in names.items():
        row = {"label": label}
        for edition in ("ZL", "IT"):
            hit = table("junction-by-boundary.csv", edition=edition, language="all", boundary=key)
            if hit:
                row[edition] = [float(hit[0]["excess_bits"]), float(hit[0]["excess_low"]),
                                float(hit[0]["excess_high"]), int(hit[0]["pairs"])]
        boundary.append(row)
    return {"boundary": boundary}


def main():
    images()
    page = TEMPLATE.read_text(encoding="utf-8").replace("/*DATA*/", json.dumps(data(), separators=(",", ":")))
    BODY.parent.mkdir(parents=True, exist_ok=True)
    BODY.write_text(page, encoding="utf-8")
    full = ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
            '<style>body{margin:0}img{max-width:100%}[hidden]{display:none!important}</style>\n'
            '</head>\n<body>\n' + page + '\n</body>\n</html>\n')
    (OUT / "index.html").write_text(full, encoding="utf-8")
    if (BODY.parent / "img").exists():
        shutil.rmtree(BODY.parent / "img")
    shutil.copytree(IMG, BODY.parent / "img")
    size = sum(f.stat().st_size for f in IMG.iterdir())
    print(f"publications/web-guide/index.html {len(full):,} bytes; {len(list(IMG.iterdir()))} images, {size:,} bytes")


if __name__ == "__main__":
    main()
