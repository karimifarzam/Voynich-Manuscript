"""Draw the measured image regions on two faces carrying the shared form dor."""
import argparse
import csv
import io
from pathlib import Path

import pymupdf
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output", type=Path, default=HERE/"dor-faces.jpg")
    args = ap.parse_args()
    with (HERE/"image-counts.csv").open() as stream:
        rows = {r["folio"]: r for r in csv.DictReader(stream)}
    sheet = Image.new("RGB", (770, 600), "white")
    draw = ImageDraw.Draw(sheet)
    title = ImageFont.truetype("DejaVuSans-Bold.ttf", 20)
    body = ImageFont.truetype("DejaVuSans.ttf", 16)
    draw.text((10, 9), "The word dor occurs on both herbal pages", font=title, fill="#182930")
    with pymupdf.open(ROOT/"inputs/facsimile/Voynich_Manuscript.pdf") as doc:
        for i, name in enumerate(("f2v","f6v")):
            row = rows[name]
            page = doc[int(row["pdf_page"])-1]
            embedded = doc.extract_image(page.get_images()[0][0])["image"]
            image = Image.open(io.BytesIO(embedded)).convert("RGB")
            w, h = image.size
            bounds = (int(.15*w), int(.10*h), int(.85*w)-1, int(.85*h)-1)
            ImageDraw.Draw(image).rectangle(bounds, outline="#923800", width=4)
            image.thumbnail((365, 496), Image.Resampling.LANCZOS)
            left = 10 + i*380
            sheet.paste(image, (left,41))
            draw.text((left,544), f"{name}   {int(row['blue_pixels']):,} blue-dominant pixels",
                      font=body, fill="#182930")
            draw.text((left,569), f"{float(row['per_10000']):.2f} per 10,000 pixels inside the frame",
                      font=body, fill="#182930")
    sheet.save(args.output, quality=88)


if __name__=="__main__":
    main()
