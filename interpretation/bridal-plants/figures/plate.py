"""Build figures.jpg from original Yale IIIF crops with Pillow and DejaVu fonts.

    python interpretation/bridal-plants/figures/plate.py --cache /tmp/voy-plant-plate

With the six original crops cached, the same command replays offline.
The tuples are (left, top, width, height) in original-scan pixels. No marks are
added to the manuscript crops and their colors and proportions are preserved.
"""

import argparse
from io import BytesIO
from pathlib import Path
from urllib.request import Request, urlopen

from PIL import Image, ImageDraw, ImageFont


VIEWS = [
    ('80r', 1006218, '1910,1480,565,395', 'Dark fingertip marks',
     ['Several fingertips have dark contours. Reddish marks', 'are visible on the face. No applicator meets the hand.']),
    ('84r', 1006226, '1560,1600,710,500', 'A hand enters a red container',
     ['The red paint follows the outside of the vessel. The', 'area at its opening is blue around the hand.']),
    ('80r', 1006218, '105,2250,470,325', 'A lobed object is held out',
     ['The object could be a blossom or fruit. Individual', 'leaves, a long sprig and a recipient are indistinct.']),
    ('83v', 1006225, '1690,1960,1000,700', 'Spray points toward a face',
     ['Short strokes and dots leave the raised rim near the', 'figure’s face. The curved tube runs back to her socket.']),
    ('82r', 1006222, '515,2630,1160,810', 'A perforated line crosses the pool',
     ['The diagonal beside the figure has ragged edges and', 'small holes. Green paint stops at the opening.']),
    ('82v', 1006223, '1390,2630,1160,810', 'The same damage on the reverse',
     ['The line runs in the opposite direction on the verso.', 'The holes and material edge identify a slit in the leaf.']),
]


def fetch(oid, box, cache):
    filename = f'{oid}-{box}.jpg'
    path = cache / filename if cache else None
    if path and path.exists():
        data = path.read_bytes()
    else:
        url = f'https://collections.library.yale.edu/iiif/2/{oid}/{box}/800,/0/default.jpg'
        req = Request(url, headers={'User-Agent': 'Voynich manuscript research'})
        with urlopen(req, timeout=30) as response:
            data = response.read()
        if path:
            cache.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
    with Image.open(BytesIO(data)) as image:
        return image.convert('RGB')


def render(cache, output):
    width, left, gutter, panel = 1452, 45, 32, 665
    image = Image.new('RGB', (width, 2440), '#faf8f1')
    draw = ImageDraw.Draw(image)
    ink, accent, border = '#282c28', '#285956', '#bbb8aa'
    title = ImageFont.truetype('DejaVuSerif.ttf', 50)
    head = ImageFont.truetype('DejaVuSerif.ttf', 29)
    bold = ImageFont.truetype('DejaVuSans-Bold.ttf', 21)
    body = ImageFont.truetype('DejaVuSans.ttf', 22)
    small = ImageFont.truetype('DejaVuSans.ttf', 19)

    def write(x, y, text, font, color=ink):
        if draw.textlength(text, font=font) > width - x - left:
            raise ValueError(f'Caption exceeds the page: {text}')
        draw.text((x, y), text, font=font, fill=color, anchor='lt')

    write(left, 30, 'BEINECKE MS 408', bold, accent)
    write(left, 72, 'Hands, objects and water in the bathing section', title)
    y = 157
    for row in range(3):
        draw.line((left, y - 10, width-left, y - 10), fill=border, width=2)
        bottoms = []
        for side in range(2):
            folio, oid, box, subtitle, caption = VIEWS[2*row+side]
            x = left + side*(panel+gutter)
            write(x, y+15, f'Folio {folio}', bold, accent)
            write(x, y+47, subtitle, head)
            crop = fetch(oid, box, cache)
            h = round(panel*crop.height/crop.width)
            crop = crop.resize((panel,h), Image.Resampling.LANCZOS)
            top = y+94
            image.paste(crop,(x, top))
            draw.rectangle((x, top, x+panel-1, top+h-1), outline=border)
            for k, sentence in enumerate(caption):
                if draw.textlength(sentence, font=body)>panel:
                    raise ValueError(f'Caption exceeds column: {sentence}')
                write(x, top+h+16+32*k, sentence, body)
            bottoms.append(top+h+117)
        y=max(bottoms)
    draw.line((left,y-9,width-left,y-9),fill=border,width=2)
    write(left,y+11,'Open-access photographs. Yale University, Beinecke Rare Book and Manuscript Library.',small)
    write(left,y+43,'Full folios and individual crop links accompany this plate in the study notes.',small,accent)
    image.crop((0,0,width,y+89)).save(output,quality=88,subsampling=0,optimize=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--cache', type=Path)
    parser.add_argument('--output', type=Path, default=Path(__file__).with_name('figures.jpg'))
    args = parser.parse_args()
    render(args.cache, args.output)
