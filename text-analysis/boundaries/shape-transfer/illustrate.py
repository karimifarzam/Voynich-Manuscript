"""Render the predetermined f1r.1 example from the facsimile and published model predictions."""

import argparse
import csv
import hashlib
import io
from pathlib import Path

import pymupdf
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DIGEST = "4a74ebc44b92b09b93c1461974b1c432b7a62f30bd80ef89bba9517c4bf8224b"


def font(size, face="DejaVuSans"):
    return ImageFont.truetype(face + ".ttf", size)


def guide(out, tables):
    with (tables / "shape-loci.csv").open() as stream:
        example = next(row for row in csv.DictReader(stream) if row["edition"] == "IT")
    assert example["locus"] == "f1r.1"
    with (ROOT / "text-analysis/boundaries/ink-width/landmarks.csv").open() as stream:
        landmarks = next(row for row in csv.DictReader(stream) if row["folio"] == "f1r")
    source = ROOT / "inputs/facsimile/Voynich_Manuscript.pdf"
    with source.open("rb") as stream:
        assert hashlib.file_digest(stream, "sha256").hexdigest() == DIGEST
    with pymupdf.open(source) as doc:
        page = doc[int(landmarks["scan_page"]) - 1]
        bitmap = doc.extract_image(page.get_images()[0][0])["image"]
    scan = Image.open(io.BytesIO(bitmap)).convert("RGB")
    xs = list(map(int, landmarks["x_knots"].split()))
    ys = list(map(int, landmarks["row1_y"].split()))
    xf = scan.width / int(landmarks["survey_width"])
    yf = scan.height / int(landmarks["survey_height"])
    # These bounds come from the earlier independent location of the first
    # row. The reproduction intentionally does not claim an ink endpoint for
    # either of the two editorial word boundaries shown below.
    line = scan.crop(
        (
            round((xs[0] - 6) * xf),
            round((min(ys) - 19) * yf),
            round((xs[-1] + 6) * xf),
            round((max(ys) + 7) * yf),
        )
    )
    image = Image.new("RGB", (1120, 475), "#faf8f2")
    draw = ImageDraw.Draw(image)
    ink, muted, accent = "#18272a", "#495556", "#17655e"

    def text(x, y, content, size, color=ink, face="DejaVuSans"):
        draw.text((x, y), content, font=font(size, face), fill=color)

    text(40, 20, "The same opening on folio 1r, line 1", 33, face="DejaVuSans-Bold")
    text(40, 70, "Both right-hand words begin with EVA sh. The facing endings differ.", 20, muted)
    line = line.resize((1040, round(1040 * line.height / line.width)), Image.Resampling.LANCZOS)
    image.paste(line, (40, 113))
    text(40, 199, "First line of MS 408, f1r  ·  Archive facsimile, scan page 3", 15, muted)
    draw.line((40, 235, 1080, 235), fill="#c4cdc8", width=1)
    for j, prefix in enumerate(("A", "B")):
        x = 40 + 540 * j
        text(x, 252, "Earlier junction" if j == 0 else "Later junction", 18, muted)
        word_pair = example[prefix + "_left_word"] + "  |  " + example[prefix + "_right_word"]
        text(x, 280, word_pair, 26, accent, "DejaVuSansMono")
        text(
            x,
            328,
            "Rectangle gap   " + example[prefix + "_width_px"] + " px",
            22,
            face="DejaVuSans-Bold",
        )
    draw.line((40, 377, 1080, 377), fill="#c4cdc8", width=1)
    text(40, 392, "Later minus earlier", 19, muted)

    def estimate(field, places):
        return f"{float(example[field]):.{places}f}".replace("-", "−") + " px"

    text(40, 426, "Observed  " + estimate("observed_B_minus_A_px", 0), 22, face="DejaVuSans-Bold")
    text(390, 426, "Separate signs  " + estimate("additive_B_minus_A_px", 2), 22)
    text(760, 426, "With pair  " + estimate("pair_B_minus_A_px", 2), 22)
    out.parent.mkdir(parents=True, exist_ok=True)
    image.save(out)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--tables", type=Path, default=HERE)
    cli.add_argument("--output", type=Path, default=HERE / "f1r-example.png")
    args = cli.parse_args()
    guide(args.output, args.tables)
