"""Validate the whole-herbal manual review and recreate its summary and optional figure."""

import argparse
import csv
import hashlib
import io
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "interpretation/botany"))
from render_guide import EXPECTED_PDF, SPREADS

# Fractions of the individual image shown in the botanical contact sheets.
CROPS = (
    ("f30r", (0.23, 0.25, 0.98, 0.78), "Three blades at several lateral tips"),
    ("f43v", (0.10, 0.28, 0.55, 0.79), "Three-pointed fans on the left shoot"),
    ("f17r", (0.17, 0.24, 0.96, 0.80), "Narrow blades at successive levels"),
    ("f14r", (0.25, 0.13, 0.92, 0.95), "Upright stalks above a continuous root"),
    ("f87v", (0.14, 0.18, 0.98, 0.96), "Two plants have separate roots"),
    ("f10r", (0.12, 0.44, 0.98, 0.99), "Both red ovals attach to the base"),
)


def read(path):
    with path.open(newline="") as source:
        return list(csv.DictReader(source))


def summary(rows, out):
    reference = read(ROOT / "interpretation/botany/panels.csv")
    expected = [r["folio"] for r in reference if r["section"] == "herbal"]
    assert [r["folio"] for r in rows] == expected
    assert len(expected) == len(set(expected)) == 129
    for i, r in enumerate(rows):
        assert int(r["contact_sheet"]) == i // 10 + 1
        assert r["review_observation"] and r["minimum_scene"]
    observations = [
        ("Herbal panels screened", len(rows)),
        ("Contact sheets reviewed", len({r["contact_sheet"] for r in rows})),
        (
            "Panels also inspected in original enlarged crops",
            sum(r["review_scale"] == "contact and enlarged" for r in rows),
        ),
        (
            "Upright silhouette retained as a generous lead",
            sum(
                r["upright_frond_candidate"] == "upright silhouette only" for r in rows
            ),
        ),
        (
            "Recognized qualifying three-part scene",
            sum(r["minimum_scene"] == "qualifying scene" for r in rows),
        ),
        (
            "Small isolated mark recorded as indeterminate",
            sum("indeterminate" in r["independent_fruit"] for r in rows),
        ),
        (
            "Three-blade fans specifically retained with indeterminate nodal attachment",
            sum("attaching node indeterminate" in r["simple_leaf_node"] for r in rows),
        ),
    ]
    with (out / "summary.csv").open("w", newline="") as dest:
        writer = csv.writer(dest)
        writer.writerow(["measure", "count"])
        writer.writerows(observations)


def plate(rows, out):
    import fitz
    from PIL import Image, ImageDraw, ImageFont

    source = ROOT / "facsimile/Voynich_Manuscript.pdf"
    assert hashlib.sha256(source.read_bytes()).hexdigest() == EXPECTED_PDF
    lookup = {r["folio"]: r for r in rows}
    cw, ch = 460, 435
    result = Image.new("RGB", (3 * cw + 40, 2 * ch + 118), "#faf7f1")
    d = ImageDraw.Draw(result)
    title = ImageFont.truetype("DejaVuSans-Bold.ttf", 31)
    head = ImageFont.truetype("DejaVuSans-Bold.ttf", 21)
    small = ImageFont.truetype("DejaVuSans.ttf", 17)
    d.text(
        (20, 12),
        "The herbal evidence for the four-species comparison",
        font=title,
        fill="#182722",
    )
    with fitz.open(source) as book:
        for i, (f, box, label) in enumerate(CROPS):
            n = int(lookup[f]["pdf_page"])
            page = book[n - 1]
            data = book.extract_image(page.get_images()[0][0])["image"]
            im = Image.open(io.BytesIO(data)).convert("RGB")
            if n in SPREADS:
                names, cuts = SPREADS[n]
                j = names.index(f)
                im = im.crop(
                    (
                        round(im.width * cuts[j]),
                        0,
                        round(im.width * cuts[j + 1]),
                        im.height,
                    )
                )
            im = im.crop(
                tuple(
                    round(t * (im.width if j % 2 == 0 else im.height))
                    for j, t in enumerate(box)
                )
            )
            im.thumbnail((cw - 12, ch - 64), Image.Resampling.LANCZOS)
            x = 20 + i % 3 * cw
            y = 65 + i // 3 * ch
            d.text((x, y), f, font=head, fill="#182722")
            d.text((x, y + 27), label, font=small, fill="#253c34")
            result.paste(im, (x + (cw - 12 - im.width) // 2, y + 54))
    d.text(
        (20, 2 * ch + 78),
        "Yale University Library, Beinecke MS 408. Crops from the supplied facsimile. No labels or strokes have been added to the drawings.",
        font=small,
        fill="#253c34",
    )
    result.save(out / "herbal-details.jpg", quality=88, subsampling=0, optimize=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, default=HERE)
    p.add_argument("--images", action="store_true")
    args = p.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    records = read(HERE / "panels.csv")
    summary(records, args.output)
    if args.images:
        plate(records, args.output)
