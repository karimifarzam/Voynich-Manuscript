"""Rebuild the original Brescia network drawing and the Voynich facsimile comparison."""

import argparse
import csv
import io
from pathlib import Path

import pymupdf
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
FONTS = Path("/usr/share/fonts/truetype/dejavu")
DARK = "#22302f"
TEAL = "#286e72"
OCHRE = "#a36a31"
PALE = "#c8d5d0"


def render(output):
    page = Image.new("RGB", (1540, 990), "white")
    draw = ImageDraw.Draw(page)

    def label(position, text, size=22, face="DejaVuSans", color=DARK, anchor="la"):
        font = ImageFont.truetype(str(FONTS / (face + ".ttf")), size)
        draw.text(position, text, fill=color, font=font, anchor=anchor)

    with (HERE / "medallions.csv").open() as stream:
        nodes = {}
        for row in csv.DictReader(stream):
            x = int(row["image_x"])
            y = int(row["image_y"])
            position = (134 + (x - 2400) * 0.057, 252 + (y - 2800) * 0.040)
            nodes[int(row["zone"])] = (row["name"], position)
    with (HERE / "channels.csv").open() as stream:
        for edge in csv.DictReader(stream):
            a, b = int(edge["node_a"]), int(edge["node_b"])
            color = TEAL if 6 in (a, b) else OCHRE
            draw.line((nodes[a][1], nodes[b][1]), fill=color, width=5)
    for n, (name, (x, y)) in nodes.items():
        rx = 64 if n == 6 else 55
        fill = TEAL if n == 6 else "white"
        draw.ellipse(
            (x - rx, y - 19, x + rx, y + 19),
            fill=fill,
            outline=TEAL if n == 6 else DARK,
            width=2,
        )
        label(
            (x, y),
            name,
            19,
            "DejaVuSans-Bold" if n == 6 else "DejaVuSans",
            "white" if n == 6 else DARK,
            "mm",
        )

    label((35, 17), "DIAGRAM COMPARISON", 17, "DejaVuSans-Bold", TEAL)
    label(
        (34, 48), "Eight around a centre in Brescia and the Voynich", 45, "DejaVuSerif"
    )
    draw.line((35, 120, 1502, 120), fill=PALE, width=2)
    label((35, 144), "Brescia, Biblioteca Queriniana, L FI 11", 28, "DejaVuSans-Bold")
    label((35, 189), "Named medallions and channels traced in the digital edition", 19)
    label((770, 144), "Voynich manuscript, Rosettes foldout", 28, "DejaVuSans-Bold")
    label((770, 189), "Beinecke MS 408, six panels opened together", 19)

    pdf_path = HERE.parents[2] / "inputs/facsimile" / "Voynich_Manuscript.pdf"
    with pymupdf.open(pdf_path) as doc:
        leaf = doc[157]
        original = doc.extract_image(leaf.get_images()[0][0])["image"]
        with Image.open(io.BytesIO(original)) as im:
            im = im.convert("RGB")
            im.thumbnail((735, 575), Image.Resampling.LANCZOS)
            page.paste(im, (770, 234))

    draw.line((37, 818, 81, 818), fill=TEAL, width=5)
    label((94, 806), "8 spokes attach to Tiferet.", 21)
    draw.line((37, 856, 81, 856), fill=OCHRE, width=5)
    label((94, 844), "8 outer links and 1 link to Malkhut.", 21)
    label((770, 808), "Nine large roundels occupy a 3 × 3 arrangement.", 21)
    label((770, 845), "Open-ended pipes make some central connections uncertain.", 21)
    draw.line((35, 900, 1502, 900), fill=PALE, width=2)
    label(
        (35, 923),
        "Brescia’s wheel names tribes, months and zodiac signs. The Voynich centre has no verified reading for those series.",
        21,
    )
    page.save(output, quality=90, optimize=True, subsampling=0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output", type=Path, default=HERE / "brescia-and-rosettes.jpg"
    )
    render(parser.parse_args().output)
