"""Render the counterfactual gallery from the pinned accession and editable design table."""

import argparse
import math
from collections import defaultdict
from pathlib import Path

from PIL import Image, ImageDraw
import fitz
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.lib.utils import simpleSplit

from sample import HERE, assemble, table

W, H = 504, 720
PAPER = "#f4eddb"
BACKGROUND = "#fdfbf6"
INK = "#3c3229"
DIM = "#655d4e"
GREEN = "#355847"
RUST = "#964f36"
LINE = "#ccc3af"
BOX = (29, 161, 446, 448)


def col(s):
    return colors.HexColor(s)


def text(c, x, y, s, font="Helvetica", size=10, ink=INK):
    c.setFillColor(col(ink))
    c.setFont(font, size)
    c.drawString(x, y, s)


def paragraph(c, x, y, s, width, size=9, leading=12, ink=DIM, font="Helvetica"):
    for line in simpleSplit(s, font, size, width):
        text(c, x, y, line, font, size, ink)
        y -= leading
    return y


def fill(c, x, y, w, h, color):
    c.setFillColor(col(color))
    c.rect(x, y, w, h, stroke=0, fill=1)


def ruled(c, x0, y0, x1, y1, tint=LINE):
    c.setStrokeColor(col(tint))
    c.setLineWidth(0.55)
    c.line(x0, y0, x1, y1)


def placed_image(c, filename, x, y, w, h):
    f = HERE / "art" / filename
    with Image.open(f) as im:
        iw, ih = im.size
    scale = min(w / iw, h / ih)
    sw, sh = iw * scale, ih * scale
    c.drawImage(str(f), x + (w - sw) / 2, y + (h - sh) / 2, sw, sh, mask="auto")


def star(c, x, y, n=6, r=5, shade=False):
    p = c.beginPath()
    for k in range(n * 2):
        ang = math.pi / 2 + math.pi * k / n
        rad = r * (1 if k % 2 == 0 else 0.38)
        xx, yy = x + math.cos(ang) * rad, y + math.sin(ang) * rad
        if k:
            p.lineTo(xx, yy)
        else:
            p.moveTo(xx, yy)
    p.close()
    c.setLineWidth(0.65)
    c.setStrokeColor(col(RUST if shade else DIM))
    c.setFillColor(col("#b67f65" if shade else PAPER))
    c.drawPath(p, stroke=1, fill=1)


def eva(c, x, y, s, width, size=14):
    length = pdfmetrics.stringWidth(s, "EVA", size)
    t = c.beginText(x, y)
    t.setFont("EVA", size)
    t.setFillColor(col(INK))
    t.setHorizScale(min(100, 100 * width / max(1, length)))
    t.textOut(s)
    c.drawText(t)


def foil(c):
    x, y, w, h = BOX
    fill(c, x, y, w, h, PAPER)
    c.setStrokeColor(col("#ded1b9"))
    c.setLineWidth(0.6)
    c.rect(x, y, w, h)


def text_design(c, rows, i, style, side):
    x, y, w, h = BOX
    counts = {
        "f59r": [6],
        "f61v": [3, 8],
        "f63r": [10],
        "f109r": [0, 5, 11],
        "f109v": [3, 9],
        "f110r": [0, 3, 7, 11, 15],
        "f110v": [1, 6, 10],
    }
    marks = counts.get(side, [])
    gaps = sorted(
        {max(3, len(rows) // 3 + (i % 3) - 1), max(6, (2 * len(rows)) // 3 + i % 2)}
    )
    ytop = y + h - 39
    pitch = min(23, (h - 65 - 12 * len(gaps)) / max(1, len(rows) - 1))
    for n, row in enumerate(rows):
        yy = ytop - n * pitch - 12 * sum(g <= n for g in gaps)
        indent = 12 if n == 0 or n in gaps else 0
        xoff = 40 if style == "star" else 24
        eva(
            c,
            x + xoff + indent,
            yy,
            row["typographic_input"],
            w - xoff - 24 - indent,
            14 if style == "star" else 15,
        )
        if n in marks:
            star(c, x + 21, yy + 4, n=6 if n % 2 else 7, r=6.7, shade=(n + i) % 3 == 0)


def plant_design(c, rows, i, asset):
    x, y, w, h = BOX
    if i % 3 == 0:
        for j, row in enumerate(rows[:2]):
            eva(c, x + 22, y + h - 36 - 21 * j, row["typographic_input"], w - 45, 15)
        placed_image(c, asset + ".jpg", x + 30, y + 116, w - 60, h - 198)
        for j, row in enumerate(rows[2:]):
            eva(c, x + 24, y + 103 - j * 18, row["typographic_input"], w - 45, 14)
        return
    left = i % 3 == 1
    artx = x + 15 if left else x + 220
    wordx = x + 227 if left else x + 21
    placed_image(c, asset + ".jpg", artx, y + 115, 200, h - 203)
    eva(c, x + 24, y + h - 38, rows[0]["typographic_input"], w - 45, 15)
    for j, row in enumerate(rows[1:4]):
        eva(c, wordx, y + h - 91 - j * 28, row["typographic_input"], 188, 13.5)
    for j, row in enumerate(rows[4:]):
        eva(c, x + 25, y + 91 - j * 22, row["typographic_input"], w - 52, 15)


def wheel_design(c, rows, asset):
    x, y, w, h = BOX
    cx = x + w / 2
    cy = y + h / 2 + 1
    c.setLineWidth(0.65)
    for r in (65, 80, 118, 138, 177, 192):
        c.setStrokeColor(col("#7a705e"))
        c.circle(cx, cy, r, stroke=1)
    # Clip the modern square asset to the circle used for its fictional centre.
    c.saveState()
    mask = c.beginPath()
    mask.circle(cx, cy, 63)
    c.clipPath(mask, stroke=0)
    placed_image(c, asset + ".jpg", cx - 60, cy - 60, 120, 120)
    c.restoreState()
    for i, row in enumerate(rows):
        outside = i >= 15
        r = 151 if outside else 96
        angle = 90 - (i % 15) * 24 + (10 if outside else 0)
        a = math.radians(angle)
        xx, yy = cx + r * math.cos(a), cy + r * math.sin(a)
        sw = pdfmetrics.stringWidth(row["typographic_input"], "EVA", 9)
        c.saveState()
        c.translate(xx, yy)
        c.rotate(angle - 90)
        eva(c, -min(sw, 41) / 2, -3, row["typographic_input"], 41, 9)
        c.restoreState()
        sr = r + (26 if outside else 22)
        star(c, cx + sr * math.cos(a), cy + sr * math.sin(a), n=6, r=2.9, shade=False)


def specimen_design(c, rows, assets):
    x, y, w, h = BOX
    for j, row in enumerate(rows[:3]):
        eva(c, x + 24, y + h - 37 - j * 20, row["typographic_input"], w - 48, 14)
    if len(assets) == 1:
        placed_image(c, assets[0] + ".jpg", x + 54, y + 78, w - 108, 235)
    else:
        placed_image(c, assets[0] + ".jpg", x + 45, y + 192, w - 90, 133)
        placed_image(c, assets[1] + ".jpg", x + 45, y + 76, w - 90, 108)
    for j, row in enumerate(rows[3:]):
        xx = x + 30 + j % 3 * 137
        yy = y + 29 + (j // 3) * 24
        eva(c, xx, yy, row["typographic_input"], 113, 12)


def front(c):
    fill(c, 0, 0, W, H, BACKGROUND)
    text(
        c,
        31,
        669,
        "VOYNICH MANUSCRIPT  /  INTERPRETIVE STUDIES",
        "Helvetica-Bold",
        9,
        GREEN,
    )
    ruled(c, 31, 655, 473, 655)
    text(c, 31, 595, "The missing leaves", "Times-Roman", 43)
    text(c, 32, 551, "Twenty-eight fictional sides", "Times-Italic", 26, GREEN)
    paragraph(
        c,
        33,
        498,
        "Fourteen missing folio numbers invite a question about physical form. "
        "How might an herbal page, a calendar wheel or a block of starred writing fit between the surviving leaves?",
        413,
        size=13,
        leading=19,
        font="Times-Roman",
        ink=INK,
    )
    for i, (asset, label) in enumerate(
        [
            ("carrara-01.jpg", "BOTANICAL CUTOUT"),
            ("drawn-goat.jpg", "NEW EMBLEM"),
            ("drawn-roots.jpg", "NEW SPECIMENS"),
        ]
    ):
        bx = 31 + 149 * i
        fill(c, bx, 229, 145, 145, PAPER)
        placed_image(c, asset, bx + 5, 235, 135, 132)
        text(c, bx, 215, label, "Helvetica", 7.7, DIM)
    paragraph(
        c,
        32,
        162,
        "Every reconstruction in this gallery was made for this study. The English captions describe the design. "
        "The Voynich-like writing combines sampled word forms and newly invented spellings. No missing text survives in these pages.",
        425,
        size=12,
        leading=17,
        font="Times-Roman",
        ink=INK,
    )
    ruled(c, 31, 63, 473, 63)
    text(
        c,
        31,
        44,
        "FICTIONAL RECONSTRUCTIONS  /  1 DECEMBER 2026",
        "Helvetica-Bold",
        8,
        GREEN,
    )
    c.showPage()


def guide(c, lines, words):
    fill(c, 0, 0, W, H, BACKGROUND)
    text(c, 31, 669, "READER'S GUIDE", "Helvetica-Bold", 9, GREEN)
    text(c, 31, 617, "What each page contributes", "Times-Roman", 29)
    sections = [
        (
            "The surviving evidence",
            "Fourteen missing folio numbers give twenty-eight possible sides. The booklet follows later foliation order. Nearby leaves constrain broad page types to different degrees. The illustration, wording, paragraph breaks and arrangement of each absent side remain unknown.",
        ),
        (
            "How the writing was made",
            f"A separate fixed seed for each side draws from nearby surviving Zandbergen–Landini word occurrences and the matching register. There are {len(words):,} displayed tokens across {len(lines)} lines and individual labels. One invented word on each side joins two local donors at a shared EVA unit. Its complete spelling is absent from both released editions. Each footer names its invented word and both donors. The companion tables identify the sources of every token.",
        ),
        (
            "How to read the pictures",
            "Eleven botanical details are attributed cutouts from the Paduan Carrara Herbal, a historical comparison. The goat, water carrier, jars, roots and detached leaves are new AI-generated illustrations made for this gallery. Stars and wheel layouts are modern constructions. None identifies what stood on the absent page.",
        ),
        (
            "Type and references",
            "The rendered writing uses Fairfax EVA HD, an open-licensed digital typeface, and Landini’s display conventions for connecting common benches. It regularizes the shapes of the signs. The neighboring-folio names in each footer link to Yale. Full type, artwork and source credits accompany the PDF in the same folder.",
        ),
    ]
    y = 565
    for title, body in sections:
        text(c, 32, y, title, "Times-Italic", 18, GREEN)
        y = paragraph(c, 32, y - 21, body, 433, size=10.3, leading=15, ink=INK) - 29
    ruled(c, 31, 63, 473, 63)
    text(
        c,
        31,
        44,
        "FICTIONAL RECONSTRUCTIONS  /  FOLLOWING PAGES SHOW THE 28 SIDES",
        "Helvetica-Bold",
        8,
        GREEN,
    )
    c.showPage()


def leaf(c, d, loss, rows, i, credits, splice):
    fill(c, 0, 0, W, H, BACKGROUND)
    side = d["side"]
    q = loss["quire"]
    text(c, 30, 684, "FICTIONAL RECONSTRUCTION", "Helvetica-Bold", 9, RUST)
    text(c, 362, 684, f"QUIRE {q}   /   {side.upper()}", "Helvetica-Bold", 9, GREEN)
    ruled(c, 30, 672, 474, 672)
    text(c, 29, 631, d["title"], "Times-Roman", 29, INK)
    foil(c)
    mode = d["mode"]
    assets = d["art"].split(",") if d["art"] else []
    if mode in ("star", "prose"):
        text_design(c, rows, i, mode, side)
    elif mode == "plant":
        plant_design(c, rows, i, assets[0])
    elif mode == "wheel":
        wheel_design(c, rows, assets[0])
    elif mode == "specimen":
        specimen_design(c, rows, assets)
    else:
        raise ValueError(mode)
    text(c, 30, 143, "ARTIST'S INTENTION", "Helvetica-Bold", 7.6, GREEN)
    y = paragraph(c, 30, 129, d["intention"], 443, size=9, leading=11, ink=INK)
    paragraph(
        c,
        30,
        y - 2,
        d["alternative"],
        443,
        size=8.4,
        leading=10,
        ink=DIM,
        font="Helvetica-Oblique",
    )
    text(c, 30, 68, "SURVIVING NEIGHBORS", "Helvetica-Bold", 7, GREEN)
    xx = 128
    for k in ("previous", "next"):
        name = loss[k + "_surviving_anchor"]
        url = loss[k + "_yale_url"]
        text(c, xx, 68, name, "Helvetica", 8, GREEN)
        width = pdfmetrics.stringWidth(name, "Helvetica", 8)
        c.linkURL(url, (xx, 65, xx + width, 77), relative=0, thickness=0)
        xx += width + 14
    if mode == "plant":
        artnote = (
            "Historical cutout from the Carrara Herbal  /  "
            + credits[assets[0] + ".jpg"]["source_locator"]
        )
        text(c, 30, 51, artnote, "Helvetica", 7.4, DIM)
        c.linkURL(
            credits[assets[0] + ".jpg"]["record"],
            (30, 48, 445, 61),
            relative=0,
            thickness=0,
        )
    else:
        artnote = (
            "New artwork and wheel design."
            if mode == "wheel"
            else "New artwork and specimen layout."
            if mode == "specimen"
            else "New typesetting and authored marginal marks."
            if mode == "star"
            else "New typesetting and page layout."
        )
        text(c, 30, 51, artnote, "Helvetica", 7.4, DIM)
    ruled(c, 30, 39, 474, 39)
    text(
        c,
        30,
        22,
        f"Invented EVA form   {splice['eva']}    from    {splice['donor_one']}  +  {splice['donor_two']}",
        "Helvetica",
        8,
        GREEN,
    )
    text(c, 450, 23, f"{i + 1:02d}", "Times-Roman", 11, DIM)
    c.showPage()


def contact(pdf, output):
    doc = fitz.open(pdf)
    sheet = Image.new("RGB", (840, 1064), "#efede6")
    for i in range(28):
        pg = doc[i + 2]
        pix = pg.get_pixmap(matrix=fitz.Matrix(0.227, 0.227), alpha=False)
        im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        x = 16 + (i % 7) * 116
        y = 22 + (i // 7) * 259
        sheet.paste(im, (x, y))
        d = ImageDraw.Draw(sheet)
        labels = [
            "12r",
            "12v",
            "59r",
            "59v",
            "60r",
            "60v",
            "61r",
            "61v",
            "62r",
            "62v",
            "63r",
            "63v",
            "64r",
            "64v",
            "74r",
            "74v",
            "91r",
            "91v",
            "92r",
            "92v",
            "97r",
            "97v",
            "98r",
            "98v",
            "109r",
            "109v",
            "110r",
            "110v",
        ]
        d.text((x + 4, y + 171), "f" + labels[i], fill="#355847")
    doc.close()
    # Four rows with space for folio labels in a landscape overview.
    rows = [sheet.crop((0, 22 + j * 259, 840, 22 + j * 259 + 194)) for j in range(4)]
    final = Image.new("RGB", (840, 4 * 194 + 26), "#efede6")
    for j, row in enumerate(rows):
        final.paste(row, (0, 16 + j * 194))
    final.save(output, quality=88, optimize=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE / "missing-leaves.pdf")
    parser.add_argument("--contact", type=Path, default=HERE / "contact-sheet.jpg")
    args = parser.parse_args()
    designs, losses, lines, words = assemble()
    grouped = defaultdict(list)
    for line in lines:
        grouped[line["side"]].append(line)
    credits = {r["asset"]: r for r in table(HERE / "art-sources.csv")}
    pdfmetrics.registerFont(TTFont("EVA", str(HERE / "fonts/FairfaxEVAHD.ttf")))
    args.output.parent.mkdir(exist_ok=True, parents=True)
    args.contact.parent.mkdir(exist_ok=True, parents=True)
    c = canvas.Canvas(str(args.output), pagesize=(W, H), pageCompression=1, invariant=1)
    c.setTitle("The missing leaves — Twenty-eight fictional sides")
    c.setAuthor("Voynich manuscript research project")
    c.setSubject(
        "A conjectural gallery with auditable EVA samples. Every lost-side page is fictional."
    )
    front(c)
    guide(c, lines, words)
    inventions = {w["side"]: w for w in words if w["status"] == "new splice"}
    for i, d in enumerate(designs):
        leaf(
            c,
            d,
            losses[d["side"]],
            grouped[d["side"]],
            i,
            credits,
            inventions[d["side"]],
        )
    c.save()
    contact(args.output, args.contact)
    print(f"{args.output}: 30 pages, including all 28 fictional sides")


if __name__ == "__main__":
    main()
