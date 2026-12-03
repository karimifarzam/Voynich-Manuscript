"""Place cropped details of the two roundels above their measured angular profiles."""

import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[2] / "folios/wheels/rosettes-map.jpg"
PAGE = Image.new("RGB", (1060, 595), "#faf7f0")
draw = ImageDraw.Draw(PAGE)
fonts = Path("/usr/share/fonts/truetype/dejavu")
normal = ImageFont.truetype(str(fonts / "DejaVuSans.ttf"), 17)
bold = ImageFont.truetype(str(fonts / "DejaVuSans-Bold.ttf"), 22)
title = ImageFont.truetype(str(fonts / "DejaVuSerif.ttf"), 34)
draw.text(
    (28, 17), "Two wheels on the Voynich Rosettes foldout", fill="#25241f", font=title
)
with Image.open(SOURCE) as source:
    for label, centre, crop, x, photo in (
        (
            "Upper middle (R4)  ·  13 blue rays",
            (499, 147),
            (85, 137, 675, 595),
            28,
            "r4-yale.jpg",
        ),
        (
            "Lower middle (R6)  ·  7 blue rays",
            (480, 671),
            (56, 122, 646, 580),
            545,
            "r6-yale.jpg",
        ),
    ):
        draw.text((x, 79), label, fill="#25241f", font=bold)
        with Image.open(HERE / photo) as detail:
            PAGE.paste(
                detail.crop(crop).resize((478, 371), Image.Resampling.LANCZOS), (x, 119)
            )
        for degree in range(360):
            a = math.radians(degree - 90)
            point = tuple(
                round(v + 30 * t) for v, t in zip(centre, (math.cos(a), math.sin(a)))
            )
            r, g, b = source.getpixel(point)
            fill = "#2d6580" if min(b - r, g - r) > 5 else "#e4d7bf"
            draw.rectangle(
                (x + degree * 478 // 360, 505, x + (degree + 1) * 478 // 360, 521),
                fill=fill,
            )
        draw.text(
            (x, 528),
            "Blue pigment, clockwise from 12 o’clock",
            fill="#353a37",
            font=normal,
        )
draw.text(
    (28, 565),
    "Beinecke MS 408  ·  Rosettes foldout  ·  Source image in the research repository",
    fill="#666159",
    font=normal,
)
PAGE.save(HERE / "ray-comparison.jpg", quality=92)
