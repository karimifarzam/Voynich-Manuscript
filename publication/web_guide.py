"""Build the scrolling web guide from the result tables and the facsimile.

Writes visual-guide/index.html (a complete page for a browser or GitHub Pages),
visual-guide/img/ (crops and comparison images) and build/web/guide-body.html
(the same page without the document wrapper, for hosts that add their own).

Run from the repository root:  python publication/web_guide.py
"""
import csv
import io
import json
import shutil
from pathlib import Path

import pymupdf
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "visual-guide"
IMG = OUT / "img"
BODY = ROOT / "build" / "web" / "guide-body.html"
TEMPLATE = Path(__file__).with_name("web_guide.html")
SOURCES = ROOT / "research" / "visual-sources"
# name: (scan number in the facsimile, crop box as fractions or None, output width)
CROPS = {
    "hero": (66, (0.04, 0.02, 0.985, 0.60), 1700),
    "stems": (66, (0.20, 0.165, 0.97, 0.405), 1500),
    "herbal": (28, (0.05, 0.05, 0.97, 0.80), 760),
    "zodiac": (134, (0.08, 0.10, 0.95, 0.78), 760),
    "bathing": (141, (0.10, 0.03, 0.97, 0.62), 760),
    "cosmological": (124, (0.02, 0.05, 0.50, 0.95), 760),
    "pharmaceutical": (161, (0.05, 0.05, 0.97, 0.70), 760),
    "starred": (183, (0.08, 0.06, 0.97, 0.66), 760),
}
COPIES = {
    "carrara.jpg": "herbal/carrara-egerton-2020-f94r.jpg",
    "voynich-f9v.jpg": "herbal/voynich-ms408-f9v.jpg",
    "bologna-gemini.jpg": "zodiac/bologna-gemini.jpg",
    "voynich-gemini.jpg": "zodiac/voynich-gemini.jpg",
}


def table(name, **where):
    with (ROOT / "boundaries" / name).open(encoding="utf-8") as stream:
        return [r for r in csv.DictReader(stream) if all(r[k] == v for k, v in where.items())]


def images():
    IMG.mkdir(parents=True, exist_ok=True)
    with pymupdf.open(ROOT / "facsimile" / "Voynich_Manuscript.pdf") as scan:
        for name, (page, box, width) in CROPS.items():
            data = scan.extract_image(scan[page - 1].get_images()[0][0])["image"]
            image = Image.open(io.BytesIO(data)).convert("RGB")
            if box:
                image = image.crop(tuple(int(v * (image.width if i % 2 == 0 else image.height))
                                         for i, v in enumerate(box)))
            if image.width > width:
                image = image.resize((width, round(image.height * width / image.width)), Image.LANCZOS)
            image.save(IMG / f"{name}.jpg", "JPEG", quality=84, optimize=True)
    for target, source in COPIES.items():
        image = Image.open(SOURCES / source).convert("RGB")
        image.thumbnail((1000, 1000), Image.LANCZOS)
        image.save(IMG / target, "JPEG", quality=84, optimize=True)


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
    order = ["0", "3", "6", "9", "12", "15 to 18"]
    distance = {"labels": order + ["drawing, nearer", "drawing, farther"]}
    for edition in ("ZL", "IT"):
        rows = {r["gap_pixels"]: r for r in table("junction-by-distance.csv", edition=edition, language="all")}
        drawing = [r for r in rows.values() if r["between"] == "drawing"]
        distance[edition] = [[float(r["excess_bits"]), int(r["pairs"]), float(r["odds_ratio"])]
                             for r in [rows[k] for k in order] + drawing]
    share = {r["context"]: r for r in table("q-share-by-context.csv", edition="ZL", language="all")}
    wanted = [("after a clear space, previous ends in y", "After a close neighbour ending in y"),
              ("line start", "At the start of a line"),
              ("after a clear space, previous ends otherwise", "After a close neighbour ending otherwise"),
              ("after a drawing", "Directly after a drawing"),
              ("label: zodiac figure", "Label beside a zodiac figure"),
              ("label: plant fragment", "Label beside a plant fragment")]
    contexts = [{"label": label, "with": int(share[k]["with_q"]), "of": int(share[k]["o_gallows_openings"]),
                 "share": float(share[k]["share_with_q"])} for k, label in wanted]
    held = {r["model"]: r for r in table("q-held-out.csv", edition="ZL", sample="all eligible tokens")}
    return {"boundary": boundary, "distance": distance, "contexts": contexts,
            "held": {"base": float(held["spelling"]["bits_per_token"]),
                     "gain": float(held["+line above"]["gain_over_spelling"]),
                     "words": int(held["spelling"]["tokens"])}}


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
    print(f"visual-guide/index.html {len(full):,} bytes; {len(list(IMG.iterdir()))} images, {size:,} bytes")


if __name__ == "__main__":
    main()
