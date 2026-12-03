"""Compare two details identified by Mary D’Imperio, using the repository facsimile."""

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = Path(__file__).resolve().parent
PDF = HERE.parents[2] / "inputs/facsimile/Voynich_Manuscript.pdf"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def crop_page(directory, number, box):
    path = Path(directory) / f"scan-{number}"
    subprocess.run(
        [
            "pdftoppm",
            "-f",
            str(number),
            "-l",
            str(number),
            "-scale-to",
            "2400",
            "-singlefile",
            "-png",
            str(PDF),
            str(path),
        ],
        check=True,
    )
    with Image.open(path.with_suffix(".png")) as scan:
        x0, y0, x1, y1 = box
        return scan.crop(
            (
                round(x0 * scan.width),
                round(y0 * scan.height),
                round(x1 * scan.width),
                round(y1 * scan.height),
            )
        )


def build(output):
    with TemporaryDirectory() as scratch:
        left = crop_page(scratch, 152, (0.341, 0.196, 0.947, 0.389))
        right = crop_page(scratch, 164, (0.400, 0.076, 0.701, 0.669))
    sheet = Image.new("RGB", (1280, 532), "white")
    draw = ImageDraw.Draw(sheet)
    for detail, x, width, label in [
        (left, 22, 700, "Folio 83v · Figures with paired green forms"),
        (right, 745, 508, "Folio 90r1 · Plant with two blue heads"),
    ]:
        draw.text((x, 14), label, font=ImageFont.truetype(FONT, 24), fill="#20352f")
        scaled = ImageOps.contain(detail, (width, 445), Image.Resampling.LANCZOS)
        sheet.paste(
            scaled, (x + (width - scaled.width) // 2, 55 + (445 - scaled.height) // 2)
        )
    sheet.save(output, quality=92, optimize=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE / "paired-forms.jpg")
    build(parser.parse_args().output)
