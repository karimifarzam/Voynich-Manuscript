"""Rebuild geometry.jpg from the public Yale photographs. Requires Pillow/DejaVu fonts.

Run `python interpretation/sukkot/water/plate.py`. Pass `--cache DIRECTORY` to
save and reuse the exact Yale JPEG crops. The script only labels cropped images.
"""

import argparse
from io import BytesIO
from pathlib import Path
from urllib.request import Request, urlopen

from PIL import Image, ImageDraw, ImageFont


VIEW = 'https://collections.library.yale.edu/iiif/2/{}/{}/900,/0/default.jpg'
SOURCES = {
    '83r': ('1006224', '0,1650,1460,1630'),
    '78r': ('1006214', '35,45,2530,2250'),
}


def get(folio, cache):
    oid, box = SOURCES[folio]
    path = cache / f'{folio}-{box}.jpg' if cache else None
    if path and path.exists():
        data = path.read_bytes()
    else:
        req = Request(VIEW.format(oid, box), headers={'User-Agent': 'Voynich manuscript research'})
        with urlopen(req, timeout=40) as response:
            data = response.read()
        if path:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
    with Image.open(BytesIO(data)) as image:
        return image.convert('RGB')


def render(cache, output):
    width = 1492
    paper = '#faf8f1'
    ink = '#272e2a'
    teal = '#285a56'
    rule = '#b8b4a5'
    plate = Image.new('RGB', (width, 1500), paper)
    d = ImageDraw.Draw(plate)
    serif = ImageFont.truetype('DejaVuSerif.ttf', 50)
    section = ImageFont.truetype('DejaVuSerif.ttf', 32)
    bold = ImageFont.truetype('DejaVuSans-Bold.ttf', 21)
    sans = ImageFont.truetype('DejaVuSans.ttf', 23)
    small = ImageFont.truetype('DejaVuSans.ttf', 19)

    def line(x, y, value, font, fill=ink):
        d.text((x, y), value, font=font, fill=fill, anchor='lt')

    line(48, 32, 'BEINECKE MS 408', bold, teal)
    line(48, 70, 'Counting branches and tracing the common tube', serif)
    d.line((48, 146, width - 48, 146), fill=rule, width=2)
    left, right = 48, 765
    panel_width = 680
    specs = [('83r', left, 'Six tufts on a single blue hub'), ('78r', right, 'Two branches meet above a pool')]
    ends = []
    for folio, x, heading in specs:
        line(x, 169, 'Folio ' + folio, bold, teal)
        line(x, 205, heading, section)
        im = get(folio, cache)
        h = round(panel_width * im.height / im.width)
        im = im.resize((panel_width, h), Image.Resampling.LANCZOS)
        plate.paste(im, (x, 265))
        d.rectangle((x, 265, x+panel_width-1, 264+h), outline=rule)
        ends.append(265+h)
    for x, y, sentences in [(left, ends[0], ['Two tufts project left, two below and two right.', 'The S-shaped tube joins the hub to the occupied socket.', 'Dots beyond three tufts suggest an outward spray.']), (right, ends[1], ['Two fan-shaped ends connect to one Y-junction.', 'The sleeves are repeated along the same two branches', 'and their shared tube. Seven people occupy the pool.'])]:
        for i, sentence in enumerate(sentences):
            line(x, y+19+34*i, sentence, sans)
    y = max(ends) + 140
    d.line((48, y, width-48, y), fill=rule, width=2)
    line(48, y+20, 'Yale University, Beinecke Rare Book and Manuscript Library. Open-access photographs.', small)
    line(48, y+55, '83r   collections.library.yale.edu/catalog/2002046?child_oid=1006224', small, teal)
    line(48, y+84, '78r   collections.library.yale.edu/catalog/2002046?child_oid=1006214', small, teal)
    plate.crop((0, 0, width, y + 130)).save(output, quality=89, optimize=True, subsampling=0)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--cache', type=Path)
    parser.add_argument('--output', type=Path, default=Path(__file__).with_name('geometry.jpg'))
    args = parser.parse_args()
    render(args.cache, args.output)
