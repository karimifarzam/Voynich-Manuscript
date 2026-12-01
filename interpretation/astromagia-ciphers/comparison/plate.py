"""Rebuild the comparison from unmodified IIIF derivatives (Pillow and DejaVu)."""
import argparse
import hashlib
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
FONTS = Path("/usr/share/fonts/truetype/dejavu")
DARK, GREEN = "#232d2b", "#21584b"
DIGESTS = {
    "heidelberg-f1r": "e36ae710eb3e02dedb745f3d9b3a5cbea774bc7074c3461e6113c3e2f765b441",
    "heidelberg-f6v": "037d0b10b7456872c6548388973df201de8e32f2765510584ce811e7d76557c8",
    "heidelberg-f93r": "95be758cc5ec6748356fc929545ce50432261f676713ad5342303e043cb0abda",
    "yale-f72v2": "20ea3f3b6246cdd318f3d28e0840802ba6c9cb3fbf86b4f5930d45e54d6d1171",
}


def render(path):
    canvas = Image.new("RGB", (1460, 1080), "white")
    draw = ImageDraw.Draw(canvas)
    images = {}
    for name, digest in DIGESTS.items():
        source = HERE / (name + ".jpg")
        if hashlib.sha256(source.read_bytes()).hexdigest() != digest:
            raise ValueError("Unexpected source image " + source.name)
        with Image.open(source) as im:
            images[name] = im.convert("RGB")

    def line(x, y, message, size=23, face="DejaVuSans", color=DARK):
        font = ImageFont.truetype(str(FONTS / (face + ".ttf")), size)
        draw.text((x, y), message, fill=color, font=font)

    def photograph(name, box, x, y, width, height):
        detail = images[name].crop(box)
        factor = min(width / detail.width, height / detail.height)
        size = tuple(round(n * factor) for n in detail.size)
        canvas.paste(detail.resize(size, Image.Resampling.LANCZOS), (x, y))

    line(36, 18, "MANUSCRIPT COMPARISON", 17, "DejaVuSans-Bold", GREEN)
    line(35, 47, "How a Bavarian alchemical cipher can be checked", 43, "DejaVuSerif")
    draw.line((35, 115, 1422, 115), fill="#bacbc0", width=2)
    line(36, 132, "A prayer in cipher  ·  Heidelberg f6v", 27, "DejaVuSans-Bold")
    photograph("heidelberg-f6v", (125, 152, 795, 308), 36, 185, 750, 175)
    line(36, 379, "The 1869 reading predicts des three times. Here are the", 22)
    line(36, 410, "three groups in the corresponding places on the original.", 22)
    for x, box, name in (
        (36, (333, 162, 394, 213), "Line 1, word 4"),
        (263, (575, 161, 635, 213), "Line 1, word 7"),
        (490, (132, 202, 196, 250), "Line 2, word 1"),
    ):
        photograph("heidelberg-f6v", box, x, 463, 91, 71)
        line(x, 542, name, 18, color=GREEN)

    line(848, 132, "An alphabet on the page  ·  f1r", 27, "DejaVuSans-Bold")
    photograph("heidelberg-f1r", (90, 103, 860, 391), 848, 185, 575, 230)
    line(848, 422, "The writer crossed out an alphabet and its", 22)
    line(848, 453, "explanation. The notebook uses more than", 22)
    line(848, 484, "one cipher alphabet.", 22)
    draw.line((35, 591, 1422, 591), fill="#bacbc0", width=2)

    line(36, 616, "A trial under Virgo  ·  Heidelberg f93r", 27, "DejaVuSans-Bold")
    photograph("heidelberg-f93r", (95, 112, 860, 290), 36, 672, 750, 177)
    line(36, 875, "The clear German opening continues in signs. The catalogue", 22)
    line(36, 906, "reads the concealed wording as “in the sign of the Virgin.”", 22)
    line(36, 992, "Heidelberg University Library, Cod. Pal. germ. 597, begun 1426.", 18, color=GREEN)
    line(36, 1023, "Beinecke Rare Book and Manuscript Library, Yale University, MS 408.", 18, color=GREEN)

    line(848, 616, "Virgo in the Voynich  ·  f72v2", 27, "DejaVuSans-Bold")
    photograph("yale-f72v2", (62, 95, 605, 601), 848, 672, 356, 330)
    line(848, 1015, "The blue figure holds a star. The writing in", 19)
    line(848, 1042, "the surrounding wheel remains unread.", 19)
    canvas.save(path, quality=91, subsampling=0, optimize=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE / "heidelberg-and-voynich.jpg")
    render(parser.parse_args().output)
