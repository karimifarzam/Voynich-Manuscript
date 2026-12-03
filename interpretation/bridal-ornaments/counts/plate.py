"""Render the whole middle star field with the 59 checkable coordinates."""

import argparse
import csv
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent


def run(out):
    with tempfile.TemporaryDirectory() as directory:
        prefix = Path(directory) / "f68r"
        subprocess.run(
            [
                "pdftoppm",
                "-f",
                "123",
                "-l",
                "123",
                "-scale-to",
                "3100",
                "-png",
                "-singlefile",
                str(HERE.parents[2] / "inputs/facsimile/Voynich_Manuscript.pdf"),
                str(prefix),
            ],
            check=True,
        )
        image = (
            Image.open(prefix.with_suffix(".png"))
            .convert("RGB")
            .crop((920, 305, 1735, 1126))
        )
    marked = image.copy()
    draw = ImageDraw.Draw(marked)
    with (HERE / "f68r2-points.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            x, y = int(r["x"]), int(r["y"])
            if r["nearby_inscription"] == "1":
                draw.ellipse(
                    (x - 11, y - 11, x + 11, y + 11), outline="#883443", width=3
                )
            else:
                draw.rectangle((x - 9, y - 9, x + 9, y + 9), outline="#235785", width=2)
    W, H = image.size
    plate = Image.new("RGB", (2 * W + 60, H + 138), "#fcf9f1")
    panel = ImageDraw.Draw(plate)
    heading = ImageFont.truetype("DejaVuSans-Bold.ttf", 31)
    font = ImageFont.truetype("DejaVuSans.ttf", 21)
    panel.text((20, 9), "The 59 stars on f68r2", font=heading, fill="#1e2830")
    panel.text((20, 53), "Photograph of the middle panel", font=font, fill="#1e2830")
    panel.text(
        (W + 40, 53),
        "24 circles beside writing  •  35 squares without",
        font=font,
        fill="#1e2830",
    )
    plate.paste(image, (20, 87))
    plate.paste(marked, (W + 40, 87))
    panel.text(
        (20, H + 98),
        "Beinecke MS 408, f68r2. Yale University Library. Both details show the same field on facsimile PDF page 123.",
        font=font,
        fill="#1e2830",
    )
    out.mkdir(exist_ok=True, parents=True)
    plate.save(out / "f68r2-59-stars.jpg", quality=89, subsampling=0, optimize=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, default=HERE)
    run(p.parse_args().output)
