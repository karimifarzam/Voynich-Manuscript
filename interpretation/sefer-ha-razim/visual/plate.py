"""Render the three Voynich bath details from the deposited Yale JPEGs."""
import argparse
import hashlib
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
GREEN = "#215650"
DARK = "#27302e"
SOURCE_HASHES = {
    "f78r": "6d9587ae4b27996d2acaf537813d4ceb0e5d02e35002705f28a45b2489a46e37",
    "f81v": "7da74638baa7db0e9e25912285301d0c90139f495f2039f5104dfdb93e9ab760",
    "f84r": "abe82e01d22b19e78dd31494f1c61f694d2e2ee1e332299f1f9770ad92c769f7",
}


def build(output):
    page = Image.new("RGB", (1250, 975), "white")
    draw = ImageDraw.Draw(page)

    def write(position, words, size=22, face="DejaVuSans", color=DARK):
        font = ImageFont.truetype(str(FONT_DIR / (face + ".ttf")), size)
        draw.text(position, words, fill=color, font=font)

    def photo(name, box, position, bounds):
        path = HERE / (name + ".jpg")
        if hashlib.sha256(path.read_bytes()).hexdigest() != SOURCE_HASHES[name]:
            raise ValueError("Unexpected photograph for " + name)
        with Image.open(path) as original:
            detail = original.crop(box)
        scale = min(bounds[0] / detail.width, bounds[1] / detail.height)
        dimensions = tuple(round(length * scale) for length in detail.size)
        page.paste(detail.resize(dimensions, Image.Resampling.LANCZOS), position)

    write((36, 17), "BEINECKE MS 408", 17, "DejaVuSans-Bold", GREEN)
    write((35, 46), "What is grouped on three bathing pages?", 43, "DejaVuSerif")
    draw.line((36, 113, 1213, 113), fill="#bac9c4", width=2)
    write((36, 135), "f84r  ·  Seven overhead forms", 27, "DejaVuSans-Bold")
    photo("f84r", (20, 22, 640, 227), (36, 186), (725, 245))
    write((36, 445), "Seven scale-patterned points descend above a single green pool.")
    write((36, 477), "The drawing gives the seven features a shared enclosure.")
    draw.line((36, 538, 761, 538), fill="#ccd6d2", width=2)
    write((36, 563), "f81v  ·  Two rows in one enclosure", 27, "DejaVuSans-Bold")
    photo("f81v", (234, 527, 668, 746), (36, 615), (578, 267))
    write((36, 898), "Eight figures occupy each row. Both rows share the green field.")
    write((805, 135), "f78r  ·  Linked pools", 27, "DejaVuSans-Bold")
    photo("f78r", (285, 43, 613, 891), (805, 186), (400, 692))
    write((805, 898), "A thin line joins the two basins.")
    page.save(output, quality=90, optimize=True, subsampling=0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE / "bathing-panels.jpg")
    build(parser.parse_args().output)
