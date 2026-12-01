"""Draw the three registered crops with unobscured enlargements of each sign."""
import argparse
import csv
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
LABELS = [
    ("Arithmetic", "Spain, first half of the 1300s", "The third sign is 8 in the descending numeral row."),
    ("Diplomatic cipher", "Mantua, key dated 1401", "The 1902 edition prints 8 beneath the plaintext letter o."),
    ("Voynich manuscript", "Beinecke MS 408, f. 75r.2", "The second line opens with the EVA transcription dain."),
]


def font(size, bold=False):
    return ImageFont.truetype("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf", size)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE / "double-loop.jpg")
    args = parser.parse_args()
    paper = Image.new("RGB", (1000, 670), "white")
    ink = ImageDraw.Draw(paper)
    ink.text((26, 15), "The double-loop sign in three settings", fill="#182930", font=font(32, True))
    ink.text((27, 67), "SIGN IN CONTEXT", fill="#425761", font=font(14, True))
    ink.text((772, 67), "SAME SIGN ENLARGED", fill="#425761", font=font(14, True))
    with (HERE / "sources.csv").open(encoding="utf-8") as stream:
        sources = list(csv.DictReader(stream))
    for i, (row, (title, origin, caption)) in enumerate(zip(sources, LABELS)):
        top = 95 + i * 190
        ink.line((26, top - 3, 970, top - 3), fill="#B6C5C8")
        ink.text((26, top + 1), title, font=font(20, True), fill="#182930")
        ink.text((285, top + 5), origin, font=font(17), fill="#40545A")
        image = Image.open(HERE / (row["id"] + ".png"))
        left, upper, _, _ = map(int, row["context_ltrb"].split())
        a, b, c, d = map(int, row["glyph_ltrb"].split())
        glyph = (a-left, b-upper, c-left, d-upper)
        scale = min(715/image.width, 111/image.height, 2.50)
        size = tuple(round(n*scale) for n in image.size)
        x, y = 27, top + 38 + (111-size[1])//2
        paper.paste(image.resize(size, Image.Resampling.LANCZOS), (x, y))
        a, b, c, d = glyph
        ink.rectangle((x + round(a*scale)-2, y + round(b*scale)-2,
                       x + round(c*scale)+1, y + round(d*scale)+1), outline="#00768C", width=2)
        sign = image.crop(glyph)
        scale = min(140/sign.width, 106/sign.height)
        sign = sign.resize(tuple(round(n*scale) for n in sign.size), Image.Resampling.LANCZOS)
        paper.paste(sign, (860-sign.width//2, top+93-sign.height//2))
        ink.text((27, top + 155), caption, fill="#253D45", font=font(18))
    paper.save(args.output, quality=92, subsampling=0)


if __name__ == "__main__":
    main()
