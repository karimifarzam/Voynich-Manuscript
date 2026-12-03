"""Render the two zodiac details and a schematic of Drower's documented site plan."""
import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = Path(__file__).resolve().parent
PDF = HERE.parents[2] / "inputs/facsimile/Voynich_Manuscript.pdf"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE)
    out = parser.parse_args().output
    out.mkdir(parents=True, exist_ok=True)
    plate = Image.new("RGB", (1080, 394), "white")
    pen = ImageDraw.Draw(plate)
    title = ImageFont.truetype("DejaVuSans.ttf", 21)
    label = ImageFont.truetype("DejaVuSans.ttf", 16)
    crops = [(127, (.55, .304, .873, .56), "f70v2  ·  Pisces"),
             (128, (.534, .324, .894, .568), "f70v1  ·  Dark Aries")]
    with TemporaryDirectory() as scratch:
        for i, (page, coordinates, name) in enumerate(crops):
            stem = Path(scratch) / str(page)
            subprocess.run(["pdftoppm", "-f", str(page), "-l", str(page), "-scale-to", "1900",
                            "-singlefile", "-png", str(PDF), str(stem)], check=True)
            with Image.open(stem.with_suffix(".png")) as source:
                bounds = tuple(round(n * coordinates[j]) for j, n in
                               enumerate((source.width, source.height, source.width, source.height)))
                photo = ImageOps.contain(source.crop(bounds), (335, 290))
            x = 14 + 356 * i
            plate.paste(photo, (x, 56))
            pen.text((x, 18), name, fill="#192326", font=title)
    pen.text((727, 18), "The mandi in Drower’s plan", font=title, fill="#192326")
    # Original schematic showing only the relationships relevant to the comparison.
    pen.rectangle((807, 62, 952, 125), outline="#594b3b", width=3)
    pen.rectangle((868, 121, 891, 129), fill="white")
    pen.text((858, 82), "Hut", font=label, fill="#433a31")
    pen.text((900, 134), "Door", font=label, fill="#433a31")
    water = "#bcdfed"
    ink = "#245367"
    pen.rounded_rectangle((793, 165, 966, 217), radius=12, outline=ink, fill=water, width=2)
    pen.text((859, 180), "Pool", font=label, fill=ink)
    for x in [810, 941]:
        pen.line((x, 217, x, 267), fill=ink, width=4)
    pen.text((739, 231), "Inlet", font=label, fill=ink)
    pen.text((951, 231), "Outlet", font=label, fill=ink)
    pen.rectangle((727, 268, 1058, 303), fill=water, outline=ink, width=2)
    pen.text((856, 276), "River", font=label, fill=ink)
    pen.text((727, 324), "Simplified from fig. 7 (1937).", font=label, fill="#333333")
    pen.text((14, 362), "Left and center: Voynich MS 408, Yale, Beinecke Library. Directions on the schematic follow Drower, north up.", font=label, fill="#333333")
    plate.save(out / "zodiac-huts.jpg", quality=88)


if __name__ == "__main__":
    main()
