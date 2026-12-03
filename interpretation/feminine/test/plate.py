"""Extract an indexed detail of the assigned f75v page from the included facsimile."""

import argparse
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
FIGURE_X = (0.335, 0.407, 0.480, 0.555, 0.620, 0.658, 0.704, 0.759, 0.811, 0.861)


def make(out):
    source = HERE.parents[2] / "inputs/facsimile/Voynich_Manuscript.pdf"
    with tempfile.TemporaryDirectory() as temporary:
        path = Path(temporary) / "page"
        subprocess.run(
            [
                "pdftoppm",
                "-f",
                "136",
                "-l",
                "136",
                "-scale-to",
                "2000",
                "-png",
                "-singlefile",
                str(source),
                str(path),
            ],
            check=True,
        )
        image = Image.open(path.with_suffix(".png")).convert("RGB")
    left, top, right, bottom = [0.22, 0.246, 0.911, 0.547]
    detail = image.crop(
        (
            round(left * image.width),
            round(top * image.height),
            round(right * image.width),
            round(bottom * image.height),
        )
    )
    width = 1240
    detail = detail.resize(
        (width, round(width * detail.height / detail.width)), Image.Resampling.LANCZOS
    )
    margin, y = 30, 90
    canvas = Image.new("RGB", (width + margin * 2, y + detail.height + 53), "#fbf7ef")
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype("DejaVuSans.ttf", 20)
    heading = ImageFont.truetype("DejaVuSans-Bold.ttf", 27)
    draw.text(
        (margin, 9),
        "The ten paired inscriptions on folio 75v",
        font=heading,
        fill="#1c2630",
    )
    canvas.paste(detail, (margin, y))
    for i, x in enumerate(FIGURE_X, 1):
        px = margin + round((x - left) / (right - left) * width)
        draw.text((px, 60), str(i), font=font, fill="#234859", anchor="mm")
        draw.line((px, 76, px, 87), fill="#234859", width=2)
    draw.text(
        (margin, y + detail.height + 12),
        "Beinecke MS 408, f75v. Yale University Library. Detail of archive facsimile, PDF p. 136.",
        font=font,
        fill="#334452",
    )
    out.mkdir(parents=True, exist_ok=True)
    canvas.save(out / "f75v-columns.jpg", quality=90, subsampling=0, optimize=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, default=HERE)
    make(p.parse_args().output)
