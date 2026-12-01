"""Rebuild headwear.jpg from two full-size Yale photographs of Beinecke MS 408.

Requires Pillow and the DejaVu Sans, Sans Bold and Serif fonts. From the repo root:
    python interpretation/feminine/pools/plate.py
    python interpretation/feminine/pools/plate.py --cache /path/to/yale-originals

The optional cache reads or stores 1006218.jpg and 1006222.jpg. With both present,
rebuilding is offline. Each crop box below is in pixels of the original, measured
from the upper left. All four views preserve the original colors and aspect ratio.

Yale records, open-access images of a public-domain manuscript:
    https://collections.library.yale.edu/catalog/2002046?child_oid=1006218
    https://collections.library.yale.edu/catalog/2002046?child_oid=1006222
"""

import argparse
from io import BytesIO
from pathlib import Path
from urllib.request import Request, urlopen

from PIL import Image, ImageDraw, ImageFont


SOURCE = 'https://collections.library.yale.edu/iiif/2/{}/full/full/0/default.jpg'
DIMENSIONS = {'1006218': (2793, 3733), '1006222': (2753, 3745)}
WIDTH = 1440
MARGIN = 56
CONTENT_WIDTH = WIDTH - 2 * MARGIN
INK = '#2c302b'
SOFT_INK = '#424a44'
TEAL = '#285a56'
PAPER = '#faf8f1'
RULE = '#bcb9a9'


def original(oid, cache):
    path = cache / f'{oid}.jpg' if cache else None
    if path and path.is_file():
        data = path.read_bytes()
    else:
        request = Request(SOURCE.format(oid), headers={'User-Agent': 'Voynich manuscript research plate'})
        with urlopen(request, timeout=60) as response:
            data = response.read()
    with Image.open(BytesIO(data)) as image:
        if image.size != DIMENSIONS[oid]:
            raise ValueError(f'{oid}: expected {DIMENSIONS[oid]}, received {image.size}')
        raster = image.convert('RGB')
    if path and not path.is_file():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return raster


def make_plate(cache, output):
    blue = original('1006218', cache)
    green = original('1006222', cache)
    canvas = Image.new('RGB', (WIDTH, 2400), PAPER)
    draw = ImageDraw.Draw(canvas)
    serif = ImageFont.truetype('DejaVuSerif.ttf', 55)
    section = ImageFont.truetype('DejaVuSerif.ttf', 34)
    bold = ImageFont.truetype('DejaVuSans-Bold.ttf', 21)
    sans = ImageFont.truetype('DejaVuSans.ttf', 23)
    source = ImageFont.truetype('DejaVuSans.ttf', 18)

    def write(x, y, line, font, color=INK):
        draw.text((x, y), line, font=font, fill=color, anchor='lt')

    def view(image, box, x, y, width):
        cropped = image.crop(box)
        height = round(width * cropped.height / cropped.width)
        crop = cropped.resize((width, height), Image.Resampling.LANCZOS)
        canvas.paste(crop, (x, y))
        draw.rectangle((x, y, x + width - 1, y + height - 1), outline=RULE)
        return y + height

    def heading(y, number, description):
        write(MARGIN, y + 8, number, bold, TEAL)
        write(MARGIN + 145, y, description, section)
        return y + 54

    write(MARGIN, 37, 'BEINECKE MS 408', bold, TEAL)
    write(MARGIN, 78, 'Headwear and gestures in the pools', serif)
    draw.line((MARGIN, 158, WIDTH - MARGIN, 158), fill=RULE, width=2)
    y = heading(183, 'Folio 80r', 'Two pairs at the ends of a blue strip')
    y = view(blue, (70, 1370, 2380, 1940), MARGIN, y, CONTENT_WIDTH) + 18

    gutter = 28
    half = (CONTENT_WIDTH - gutter) // 2
    right = MARGIN + half + gutter
    left_bottom = view(blue, (96, 1430, 618, 1710), MARGIN, y, half)
    right_bottom = view(blue, (1840, 1420, 2362, 1700), right, y, half)
    y = max(left_bottom, right_bottom) + 16
    write(MARGIN, y, 'Left end', bold, TEAL)
    write(right, y, 'Right end', bold, TEAL)
    write(MARGIN, y + 34, 'A hand reaches toward the next figure’s head.', sans)
    write(right, y + 34, 'The figure beside the tube already wears a crown.', sans)
    y += 93
    draw.line((MARGIN, y, WIDTH - MARGIN, y), fill=RULE, width=2)

    y = heading(y + 26, 'Folio 82r', 'Headwear around a green enclosure')
    y = view(green, (98, 2460, 2108, 3525), MARGIN, y, CONTENT_WIDTH) + 20
    write(MARGIN, y, 'Some figures wear a band, others a taller ornament. The figure at far right stands in a separate blue vessel.', sans)
    y += 56
    draw.line((MARGIN, y, WIDTH - MARGIN, y), fill=RULE, width=2)
    write(MARGIN, y + 20, 'Yale University, Beinecke Rare Book and Manuscript Library. Open-access photographs.', source, SOFT_INK)
    write(MARGIN, y + 51, '80r   collections.library.yale.edu/catalog/2002046?child_oid=1006218', source, TEAL)
    write(MARGIN, y + 78, '82r   collections.library.yale.edu/catalog/2002046?child_oid=1006222', source, TEAL)
    canvas.crop((0, 0, WIDTH, y + 123)).save(output, quality=90, subsampling=0, optimize=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--cache', type=Path, help='directory for the two original Yale JPEGs')
    parser.add_argument('--output', type=Path, default=Path(__file__).with_name('headwear.jpg'))
    args = parser.parse_args()
    make_plate(args.cache, args.output)
