"""Make a 15-mark photographic reference from the registered single-sign column on f66r."""

import argparse, csv, hashlib, io
from pathlib import Path
import pymupdf
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
# Twelve agreed shapes plus three examples of extended or disputed readings.
SITES = (16, 17, 18, 19, 21, 23, 25, 37, 40, 43, 44, 48, 24, 38, 42)


def render(out):
    with (ROOT / "text-analysis/decipherment/ring/f66-rows-register.csv").open() as f:
        reg = {int(r["f66r_locus"]): r for r in csv.DictReader(f) if r["column"] == "single_sign"}
    source = ROOT / "inputs/facsimile/Voynich_Manuscript.pdf"
    with source.open("rb") as f:
        if (
            hashlib.file_digest(f, "sha256").hexdigest()
            != "4a74ebc44b92b09b93c1461974b1c432b7a62f30bd80ef89bba9517c4bf8224b"
        ):
            raise ValueError("Source facsimile differs from registered original.")
    with pymupdf.open(source) as doc:
        page = doc[118]
        raw = doc.extract_image(page.get_images()[0][0])["image"]
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    scale = im.width / 703, im.height / 922
    paper, ink, muted = "#faf7f0", "#213b3e", "#506163"
    card = Image.new("RGB", (1300, 790), paper)
    draw = ImageDraw.Draw(card)

    def text(x, y, s, size, bold=False, color=ink):
        draw.text(
            (x, y),
            s,
            font=ImageFont.truetype("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf", size),
            fill=color,
        )

    text(38, 20, "Fifteen marks from the margin of f66r", 37, True)
    text(
        40,
        82,
        "A single column, photographed on Beinecke MS 408. Labels give the two editors’ EVA readings.",
        21,
        color=muted,
    )
    for j, i in enumerate(SITES):
        y = int(reg[i]["y_px"])
        # Inspect the full column at the previously registered 703 by 922 scale
        # and retain the ascenders and tails within these vertical crop limits.
        bounds = {
            16: (82, 99),
            17: (99, 112),
            18: (112, 128),
            19: (127, 143),
            21: (157, 173),
            23: (185, 202),
            25: (219, 234),
            37: (440, 453),
            40: (485, 506),
            43: (532, 544),
            44: (544, 561),
            48: (610, 632),
            24: (205, 218),
            38: (454, 468),
            42: (519, 532),
        }
        x = 53 + (y - 89) * 0.049
        low, high = bounds[i]
        coords = (x - 14, low, x + 15, high)
        crop = im.crop(tuple(round(v * scale[k % 2]) for k, v in enumerate(coords)))
        crop = crop.resize((120, round(120 * crop.height / crop.width)), Image.Resampling.LANCZOS)
        left = 40 + 248 * (j % 5)
        top = 138 + 191 * (j // 5)
        word = reg[i]["ZL3b-n"]
        it = reg[i]["IT2a-n"]
        tag = word if word == it else word + " / " + it
        text(left, top, tag, 24, True)
        card.paste(crop, (left, top + 46))
        text(left, top + 145, "f66r." + str(i), 17, color=muted)
    draw.line((40, 714, 1250, 714), fill="#bdc7bc")
    text(
        40,
        731,
        "Last three cells show ZL / IT. A question mark means the transcriber left the sign unread.",
        18,
        color=muted,
    )
    text(
        40,
        759,
        "Archive facsimile p. 119, Yale image 1006192. Crops use the pre-existing f66r row registration.",
        16,
        color=muted,
    )
    card.save(out)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, default=HERE / "f66r-signs.png")
    a = p.parse_args()
    render(a.output)
