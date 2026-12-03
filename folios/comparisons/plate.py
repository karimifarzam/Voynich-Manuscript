"""Rebuild the two historical visual comparisons from deposited sources and the Yale facsimile."""

import argparse
import hashlib
import io
from pathlib import Path

import pymupdf
from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
HASHES = {
    "megenberg-357v.jpg": "85be71e33ed78d4a324e85db87e84d5b51f2ac58a0727a96a2da5f311df24ac7",
    "fontana-22v.jpg": "e96954b028fd89682aa73d735ab9b60454a1804f9398bf95760d88559d364c68",
    "fontana-23r.jpg": "0e01ff7f62e9306a4a33ce36f1ee597acebc740710924ca019c146888febc01d",
    "Voynich_Manuscript.pdf": "4a74ebc44b92b09b93c1461974b1c432b7a62f30bd80ef89bba9517c4bf8224b",
}
# Pixel rectangles use the included JPEGs and the original embedded Yale PDFs' images.
REGIONS = {
    "megenberg": (23, 78, 730, 1095),
    "f78r": (426, 37, 1031, 1440),
    "22v": (59, 311, 649, 852),
    "23r": (32, 76, 641, 899),
    "f77v upper": (332, 68, 1169, 411),
    "f77v middle": (597, 99, 902, 341),
}


def validated(path):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != HASHES[path.name]:
            raise ValueError(f"Image checksum mismatch: {path}")


def render(out):
    images = {}
    for stem, label in [
        ("megenberg-357v", "megenberg"),
        ("fontana-22v", "22v"),
        ("fontana-23r", "23r"),
    ]:
        path = HERE / (stem + ".jpg")
        validated(path)
        with Image.open(path) as im:
            images[label] = im.convert("RGB")
    pdf = ROOT / "inputs/facsimile/Voynich_Manuscript.pdf"
    validated(pdf)
    with pymupdf.open(pdf) as doc:
        for number, labels in [(141, ["f78r"]), (140, ["f77v upper", "f77v middle"])]:
            page = doc[number - 1]
            with Image.open(io.BytesIO(doc.extract_image(page.get_images()[0][0])["image"])) as im:
                for label in labels:
                    images[label] = im.convert("RGB")
    out_img = Image.new("RGB", (1490, 1490), "#fbf9f2")
    draw = ImageDraw.Draw(out_img)
    ink, muted, rule = "#152e34", "#44575c", "#b8c2bb"

    def text(x, y, t, size, bold=False, color=ink):
        font = ImageFont.truetype("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf", size)
        draw.text((x, y), t, font=font, fill=color)

    def rule_at(y):
        draw.line((48, y, 1438, y), fill=rule, width=2)

    def panel(key, box):
        im = images[key]
        x, y, w, h = box
        part = im.crop(REGIONS[key])
        part = ImageOps.contain(part, (w, h), method=Image.Resampling.LANCZOS)
        out_img.paste(part, (x + (w - part.width) // 2, y + (h - part.height) // 2))

    text(48, 24, "Fountains, pools and connected figures", 45, True)
    text(49, 95, "Two fifteenth-century comparisons for Beinecke MS 408", 25, color=muted)
    rule_at(148)
    text(48, 168, "Figures near water", 30, True)
    text(48, 224, "Buch der Natur, f357v", 23, True)
    text(518, 224, "Voynich, f78r", 23, True)
    panel("megenberg", (44, 272, 438, 478))
    panel("f78r", (508, 272, 426, 478))
    text(961, 315, "Heidelberg", 21, True)
    for j, l in enumerate(
        [
            "Spring water passes through",
            "angular troughs. Two headless figures",
            "stand to the left. The heads at right",
            "emerge behind the rocky hillside.",
        ]
    ):
        text(961, 355 + 32 * j, l, 19, color=muted)
    text(961, 548, "Yale", 21, True)
    for j, l in enumerate(
        [
            "Two groups occupy separate green",
            "ovals. A fork enters the upper pool;",
            "a thin winding line joins the two.",
            "Short labels follow the connections.",
        ]
    ):
        text(961, 588 + 32 * j, l, 19, color=muted)
    rule_at(782)
    text(48, 805, "How the diagrams show connections", 30, True)
    text(48, 870, "Fontana, f22v", 23, True)
    text(508, 870, "Fontana, f23r", 23, True)
    text(974, 870, "Voynich, f77v", 23, True)
    panel("22v", (49, 924, 405, 314))
    panel("23r", (504, 924, 410, 314))
    panel("f77v upper", (958, 924, 470, 167))
    panel("f77v middle", (995, 1099, 395, 139))
    for x, words in [
        (48, ["Detached flared, coiled and jointed", "parts occupy the lower page."]),
        (507, ["Conduits meet the central fountain", "and the vessel to its left."]),
        (973, ["Three figures fill linked vessels.", "Below: detail of the central figure."]),
    ]:
        for j, l in enumerate(words):
            text(x, 1263 + 31 * j, l, 20, color=muted)
    rule_at(1360)
    text(
        48,
        1384,
        "Images: Universitätsbibliothek Heidelberg, Cod. Pal. germ. 300; Bayerische Staatsbibliothek, Cod.icon. 242;",
        18,
        color=muted,
    )
    text(
        48,
        1414,
        "Yale University, Beinecke MS 408, Archive facsimile pp. 140–141. Selected details, shown at different magnifications.",
        18,
        color=muted,
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    out_img.save(out)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, default=HERE / "fountains-and-pools.png")
    render(p.parse_args().output)
