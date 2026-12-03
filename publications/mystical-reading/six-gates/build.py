"""Lay every scan beside its predicted reading and write six-gates.pdf.

Each sheet shows the manuscript page on the left and the English reading on
the right. Long readings run on to continuation sheets that repeat the page as
a thumbnail. Reads pages/*.json, the layouts made by layout.py, anchors.csv and
the public facsimile.

    python publications/mystical-reading/six-gates/layout.py     # once, to cut the images and layouts
    python publications/mystical-reading/six-gates/build.py
"""
import argparse
import csv
import io
import json
import re
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, Spacer
from reportlab.platypus.frames import Frame

HERE = Path(__file__).resolve().parent
WORK = HERE / "work"
PAGES = HERE / "pages"
W, H = 841.89, 595.28          # A4 landscape, in points
MARGIN, TOP, BOTTOM = 36, 548, 40
INK, SOFT, RULE, ACCENT, ECHO = HexColor("#16181d"), HexColor("#5b6272"), HexColor("#d5d8de"), HexColor("#9a3b1f"), HexColor("#26418f")
FONT_DIRS = [HERE / "fonts", Path("/usr/share/fonts/truetype/dejavu"), Path("/usr/share/fonts/dejavu"),
             Path("/Library/Fonts"), Path.home() / "Library/Fonts", Path("C:/Windows/Fonts")]
FACES = {"Serif": "DejaVuSerif.ttf", "SerifBold": "DejaVuSerif-Bold.ttf", "Sans": "DejaVuSans.ttf",
         "SansBold": "DejaVuSans-Bold.ttf", "Mono": "DejaVuSansMono.ttf"}
NOTICE = "Predicted reading. Conjecture, not a translation."
PLAIN = {"this", "thus", "which", "that", "not", "for", "behold", "he", "it", "here", "so", "rightly", "and", "upon",
         "over", "of", "to", "the", "a", "an", "is", "in", "there", "none", "without", "when", "still", "yet", "now",
         "one", "as", "let", "be", "may", "who", "she", "shall", "all", "toward", "god", "therefore", "likewise",
         "comes", "whole", "side", "master", "falls", "begins", "together", "made", "thing", "beneath"}


def fonts():
    for name, filename in FACES.items():
        for folder in FONT_DIRS:
            if (folder / filename).exists():
                pdfmetrics.registerFont(TTFont(name, str(folder / filename)))
                break
        else:
            raise SystemExit(f"{filename} not found. Install the DejaVu fonts or put the files in publications/mystical-reading/six-gates/fonts/.")
    pdfmetrics.registerFontFamily("Serif", normal="Serif", bold="SerifBold", italic="Serif", boldItalic="SerifBold")
    pdfmetrics.registerFontFamily("Sans", normal="Sans", bold="SansBold", italic="Sans", boldItalic="SansBold")


def style(name, font, size, lead, color=INK, **more):
    return ParagraphStyle(name, fontName=font, fontSize=size, leading=lead, textColor=color, **more)


def styles(size):
    """Paragraph styles for one body size."""
    lead = round(size * 1.34, 1)
    return {
        "body": style("body", "Serif", size, lead, spaceAfter=size * 0.55),
        "gist": style("gist", "SansBold", size + 0.5, lead + 1.5, spaceAfter=size * 0.9),
        "mark": style("mark", "Sans", 6.6, 9, SOFT, spaceBefore=1.5, spaceAfter=1.2),
        "panel": style("panel", "SansBold", size + 1.5, lead + 3, ACCENT, spaceBefore=size * 0.6, spaceAfter=size * 0.35),
        "apart": style("apart", "SansBold", size - 0.3, lead, spaceAfter=size * 0.55),
        "row": style("row", "Sans", size - 0.8, lead - 1.2, leftIndent=0, spaceAfter=1.6),
        "why": style("why", "Sans", 7.4, 10, SOFT, spaceBefore=size * 0.5),
    }


def part_of(layout):
    number, kind = layout["scan"], layout["class"]
    if "binding" in kind:
        return "Binding"
    named = [(3, 3, "Opening"), (114, 114, "The fourfold writing"), (115, 116, "Teachings under three stars"),
             (119, 119, "List and teaching"), (121, 126, "Wheels of the heavens"), (127, 134, "Gate of the months"),
             (135, 154, "Gate of the waters"), (155, 157, "Turnings of the year"), (158, 158, "The nine palaces"),
             (183, 205, "Gate of the days"), (206, 206, "Last page")]
    for first, last, name in named:
        if first <= number <= last:
            return name
    return "Gate of the compounds" if "pharma" in kind else "Gate of the herbs"


def echo_words(unit):
    """Stems of the content words among a unit's motifs."""
    words = re.findall(r"[A-Za-z]+", unit.get("motifs", ""))
    return {w.lower()[:5] for w in words if w.lower() not in PLAIN and len(w) > 2}


def marked(text, unit):
    """The reading with words that echo the unit's recurring words set in blue."""
    stems = echo_words(unit)
    out = []
    for piece in re.split(r"([A-Za-z]+)", text):
        if piece.isalpha() and piece.lower()[:5] in stems and piece.lower() not in PLAIN:
            out.append(f'<font color="#26418f">{piece}</font>')
        else:
            out.append(escape(piece))
    return "".join(out)


def spelling(unit):
    text = re.sub(r"@\d+;", "\u25e6", unit["eva"])
    return escape(text if len(text) <= 26 else text[:25] + "\u2026")


def story(layout, page, s):
    """The flowables for one scan, in reading order."""
    out = [Paragraph(escape(page.get("gist", "")), s["gist"])]
    several = len(layout["panels"]) > 1
    texts = page.get("units", {})
    for panel in layout["panels"]:
        if several:
            out.append(Paragraph(escape(panel["panel"]), s["panel"]))
        if panel.get("read_on_scan"):
            out.append(Paragraph(f"The writing on {escape(panel['panel'])} runs across two scans and is read with "
                                 f"scan {panel['read_on_scan']}.", s["why"]))
            continue
        counts = {}
        for unit in panel["units"]:
            kind = unit["kind"]
            counts[kind] = counts.get(kind, 0) + 1
            text = texts.get(unit["id"], "")
            if not text:
                continue
            lines = f"{unit['lines']} line{'s' if unit['lines'] != 1 else ''}"
            if kind == "paragraph":
                head = f"\u2726 Entry {unit['entry']}" if "entry" in unit else f"Paragraph {counts[kind]}"
                mark = Paragraph(f"{head} \u00b7 {lines}".upper(), s["mark"])
                mark.keep = 34
                out += [mark, Paragraph(marked(text, unit), s["body"])]
            elif kind == "ring of writing":
                mark = Paragraph(f"Ring of writing {counts[kind]}".upper(), s["mark"])
                mark.keep = 34
                out += [mark, Paragraph(marked(text, unit), s["body"])]
            elif kind == "spoke of writing":
                out.append(Paragraph(f'<font name="Mono" size="6.6" color="#5b6272">spoke {counts[kind]}</font>'
                                     f'&nbsp;&nbsp;{marked(text, unit)}', s["row"]))
            elif "line" in kind:
                mark = Paragraph(kind.upper(), s["mark"])
                mark.keep = 28
                out += [mark, Paragraph(marked(text, unit), s["apart"])]
            else:
                out.append(Paragraph(f'<font name="Mono" size="6.6" color="#5b6272">{spelling(unit)}</font>'
                                     f'&nbsp;&nbsp;{escape(text)}', s["row"]))
        out.append(Spacer(1, 4))
    if page.get("why"):
        out.append(Paragraph("What shaped this reading: " + escape(page["why"]), s["why"]))
    return out


def fill(frame, flowables, pdf):
    """Draw as much of the list as fits in the frame; long paragraphs split."""
    while flowables:
        head = flowables[0]
        if getattr(head, "keep", 0) > frame._y - frame._y1p:
            return
        if frame.add(head, pdf):
            flowables.pop(0)
            continue
        parts = frame.split(head, pdf)
        if len(parts) > 1 and frame.add(parts[0], pdf):
            flowables[0:1] = parts[1:]
        return


def chrome(pdf, title, part, sheet, more=False):
    pdf.setFillColor(INK)
    pdf.setFont("SansBold", 15)
    pdf.drawString(MARGIN, 564, title)
    width = pdf.stringWidth(title, "SansBold", 15)
    pdf.setFont("Sans", 8.5)
    pdf.setFillColor(SOFT)
    pdf.drawString(MARGIN + width + 12, 565, part + (" \u00b7 continued" if more else ""))
    pdf.setFillColor(ACCENT)
    pdf.drawRightString(W - MARGIN, 565, NOTICE)
    pdf.setStrokeColor(RULE)
    pdf.setLineWidth(0.6)
    pdf.line(MARGIN, 556, W - MARGIN, 556)
    pdf.setFillColor(SOFT)
    pdf.setFont("Sans", 7)
    pdf.drawString(MARGIN, 22, "Beinecke MS 408: a predicted mystical reading, Six Gates edition. Words in blue echo recurring words of the page.")
    pdf.drawRightString(W - MARGIN, 22, str(sheet))


def picture(pdf, path, x, top, box_w, box_h, centre=False):
    """Draw the image inside a box, anchored top-left or centred across. Returns its drawn width and height."""
    with Image.open(path) as image:
        w, h = image.size
    scale = min(box_w / w, box_h / h)
    if centre:
        x += (box_w - w * scale) / 2
    pdf.drawImage(str(path), x, top - h * scale, w * scale, h * scale)
    pdf.setStrokeColor(RULE)
    pdf.rect(x, top - h * scale, w * scale, h * scale)
    return w * scale, h * scale


def columns(x, width, count, top, bottom, gap=18):
    each = (width - gap * (count - 1)) / count
    return [Frame(x + i * (each + gap), bottom, each, top - bottom, leftPadding=0, rightPadding=0,
                  topPadding=0, bottomPadding=0) for i in range(count)]


def scan_sheets(pdf, layout, page, image, sheet, large=None):
    """Draw one scan on as many sheets as its reading needs. Returns the next sheet number."""
    words = sum(len(t.split()) for t in page.get("units", {}).values())
    with Image.open(image) as picture_file:
        wide = picture_file.size[0] > 1.15 * picture_file.size[1]
        squarish = picture_file.size[0] > 0.85 * picture_file.size[1]
    title, part = layout["label"], part_of(layout)
    size = 10.4 if words <= 260 else 9.8 if words <= 520 else 9.2
    s = styles(size)
    flow = story(layout, page, s)
    caption = style("caption", "Sans", 7.6, 10.2, SOFT)
    shows = Paragraph(f"Scan {layout['scan']}. On the page: " + escape(page.get("shows", "")), caption)
    units = sum(len(p["units"]) for p in layout["panels"])
    whole_shown = bool(words and (len(layout["panels"]) > 1 or units > 40 or squarish))
    if whole_shown:
        # foldouts and crowded diagrams: the whole page first, as large as the sheet allows
        chrome(pdf, title, part, sheet)
        w, h = picture(pdf, large or image, MARGIN, TOP, W - 2 * MARGIN, TOP - BOTTOM - 34, centre=True)
        whole = Paragraph(f"Scan {layout['scan']}, the whole page. The reading follows on the next sheet. "
                          + escape(page.get("shows", "")), caption)
        _, used = whole.wrap(w, 40)
        whole.drawOn(pdf, MARGIN + (W - 2 * MARGIN - w) / 2, TOP - h - 8 - used)
        pdf.showPage()
        sheet += 1
    chrome(pdf, title, part, sheet)
    if whole_shown:
        # the whole page is on the sheet before: a small picture to find one's place, and the reading
        # in three columns from the top left, so that it starts where the eye starts
        w, h = picture(pdf, image, MARGIN, TOP, 150, 200)
        note = Paragraph(f"Scan {layout['scan']}. The whole page is on the sheet before.", caption)
        _, used = note.wrap(w, 40)
        note.drawOn(pdf, MARGIN, TOP - h - 6 - used)
        right = MARGIN + w + 22
        frames = columns(right, W - MARGIN - right, 3, TOP, BOTTOM)
    elif wide:
        w, h = picture(pdf, image, MARGIN, TOP, 430, 330)
        _, used = shows.wrap(w, 80)
        shows.drawOn(pdf, MARGIN, TOP - h - 8 - used)
        right = MARGIN + 430 + 24
        # the column beside the picture first, then the two under it
        frames = columns(right, W - MARGIN - right, 1, TOP, BOTTOM)
        frames += columns(MARGIN, 430, 2, TOP - h - used - 22, BOTTOM)
    else:
        box_w = 452 if words <= 260 else 360 if words <= 520 else 300
        w, h = picture(pdf, image, MARGIN, TOP, box_w, 452)
        _, used = shows.wrap(w, 60)
        shows.drawOn(pdf, MARGIN, TOP - h - 8 - used)
        right = MARGIN + w + 26
        frames = columns(right, W - MARGIN - right, 1 if words <= 520 else 2, TOP, BOTTOM)
    for frame in frames:
        fill(frame, flow, pdf)
    pdf.showPage()
    sheet += 1
    while flow:
        before = len(flow)
        chrome(pdf, title, part, sheet, more=True)
        w, h = picture(pdf, image, MARGIN, TOP, 120, 170)
        pdf.setFont("Sans", 7)
        pdf.setFillColor(SOFT)
        pdf.drawString(MARGIN, TOP - h - 12, f"Scan {layout['scan']}, continued")
        right = MARGIN + 120 + 24
        for frame in columns(right, W - MARGIN - right, 3, TOP, BOTTOM):
            fill(frame, flow, pdf)
        pdf.showPage()
        sheet += 1
        if len(flow) == before and flow:
            raise SystemExit(f"A unit of scan {layout['scan']} does not fit on a sheet")
    return sheet


def contents_sheet(pdf, sheet, runs):
    """One sheet listing each run of the book with its folios, scans and first sheet."""
    pdf.bookmarkPage("contents")
    pdf.addOutlineEntry("Contents", "contents", level=0)
    chrome(pdf, "Contents", "The book in the order of its pages", sheet)
    if runs:
        head = style("chead", "SansBold", 7.4, 10, SOFT)
        cell = style("cell", "Sans", 9, 12.4)
        bold = style("cellb", "SansBold", 9, 12.4)
        rows = [[Paragraph("PART", head), Paragraph("FOLIOS", head), Paragraph("SCANS", head), Paragraph("SHEET", head)]]
        for run in runs:
            folios = run["first_label"] if run["first_label"] == run["last_label"] else f"{run['first_label']} to {run['last_label']}"
            scans = str(run["first_scan"]) if run["first_scan"] == run["last_scan"] else f"{run['first_scan']} to {run['last_scan']}"
            rows.append([Paragraph(escape(run["part"]), bold), Paragraph(escape(folios), cell),
                         Paragraph(scans, cell), Paragraph(str(run["sheet"]), cell)])
        widths = [180, 200, 70, 40]
        half = (len(rows) + 1) // 2 if len(rows) > 26 else len(rows)
        blocks = [rows[:half], [rows[0]] + rows[half:]] if half < len(rows) else [rows]
        for b, block in enumerate(blocks):
            x, y = MARGIN + b * 395, TOP - 4
            for row in block:
                tallest = 0
                for cell_flow, width, offset in zip(row, widths, (0, 180, 380, 450)):
                    _, used = cell_flow.wrap(width - 8, 60)
                    cell_flow.drawOn(pdf, x + offset * (0.8 if len(blocks) > 1 else 1), y - used)
                    tallest = max(tallest, used)
                y -= tallest + 4
                pdf.setStrokeColor(RULE)
                pdf.line(x, y + 1.5, x + (360 if len(blocks) > 1 else 490), y + 1.5)
    pdf.showPage()
    return sheet + 1


def front(pdf, sheet, done, total, thumbs, runs=None):
    """Title sheet, method sheet, contents and the table of recurring words."""
    pdf.bookmarkPage("title")
    pdf.addOutlineEntry("Title", "title", level=0)
    big = style("big", "SansBold", 30, 35)
    lede = style("lede", "Serif", 13, 19, SOFT)
    body = style("fbody", "Serif", 10.4, 15, spaceAfter=7)
    head = style("fhead", "SansBold", 11, 15, ACCENT, spaceBefore=8, spaceAfter=4)
    box = style("box", "Sans", 10, 14.5)
    frame = Frame(MARGIN, 60, 470, 480, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    fill(frame, [
        Paragraph("THE SIX GATES EDITION", style("kicker", "SansBold", 9, 12, ACCENT)), Spacer(1, 8),
        Paragraph("The Voynich Manuscript:<br/>a predicted mystical reading", big), Spacer(1, 14),
        Paragraph("What each page might say if the book were a Hebrew and Aramaic handbook of Kabbalistic teaching, "
                  "set beside the page itself.", lede), Spacer(1, 22),
        Paragraph(f"Beinecke MS 408, Yale University Library. {done} of {total} public scans read. "
                  "Written in December 2026 by an AI model working from the scans, in an AI-assisted investigation.", style("small", "Sans", 8.5, 12, SOFT)),
    ], pdf)
    pdf.setFillColor(HexColor("#fbf3ee"))
    pdf.setStrokeColor(ACCENT)
    pdf.rect(540, 412, 265, 128, fill=1)
    note = Frame(552, 420, 241, 110, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    notice = [Paragraph("This is conjecture", style("nb", "SansBold", 12, 16, ACCENT, spaceAfter=6)),
              Paragraph("Nobody can read the script of this manuscript. The English in this book is a prediction "
                        "of what each page would say under one assumption about what the book is. It is not a "
                        "translation, and no test has confirmed the assumption.", box)]
    fill(note, notice, pdf)
    if notice:
        raise SystemExit("The notice on the title sheet does not fit its box")
    # six pages from across the book along the foot of the title sheet
    strip = [(4, "Herbs"), (123, "The heavens"), (127, "The months"), (141, "The waters"), (175, "Compounds"), (183, "The days")]
    x = MARGIN
    pdf.setFont("Sans", 7.5)
    for number, name in strip:
        path = thumbs.get(number)
        if path:
            w, h = picture(pdf, path, x, 300, 118, 168)
            pdf.setFillColor(SOFT)
            pdf.drawString(x, 300 - h - 12, name)
        x += 130
    pdf.showPage()
    sheet += 1

    pdf.bookmarkPage("method")
    pdf.addOutlineEntry("How the reading was made", "method", level=0)
    chrome(pdf, "How the reading was made", "Method", sheet)
    left, right = columns(MARGIN, W - 2 * MARGIN, 2, TOP, BOTTOM, gap=34)
    fill(left, [
        Paragraph("Four things shape each page", head),
        Paragraph("<b>The picture.</b> Each scan was looked at, and what is drawn on it decides what the page is about: "
                  "the form of a root, the number of figures in a pool, the sign at the centre of a wheel.", body),
        Paragraph("<b>The layout.</b> A page is divided into the pieces a reader would take in one at a time: a "
                  "paragraph, a single label beside a drawing, a ring of writing round a wheel, a spoke. Each piece has "
                  "its own English, about as long as the original. Running text is read as running text. Labels and "
                  "separate entries are read one by one.", body),
        Paragraph("<b>Recurring words.</b> 136 common words are each given one fixed motif, listed on the following "
                  "sheets. The motif comes from a Hebrew or Aramaic word that the modern transliteration of the script "
                  "happens to resemble. The letters of that transliteration are not sounds, so this is a device for "
                  "consistency and nothing more. Words in blue in a reading echo the recurring words of that piece.", body),
        Paragraph("<b>The assumed book.</b> A handbook in six gates for a small circle: herbs, the heavens, the "
                  "months, the waters of purification, compounds and daily remedies. Its doctrine is one line of "
                  "Midrash: no herb grows below without a star above that strikes it and says \u201cGrow\u201d.", body),
    ], pdf)
    fill(right, [
        Paragraph("How to read a sheet", head),
        Paragraph("The manuscript page is on the left with a line saying what is drawn on it. The first line on the "
                  "right, in bold, says what the page is taken to be about. Then come the pieces of writing in order. "
                  "Small grey capitals name each piece and give its length in the original. Beside a label, the grey "
                  "letters are its spelling in the standard transliteration, so that it can be found again. The last "
                  "line says what in the picture or layout shaped the reading.", body),
        Paragraph("What this is not", head),
        Paragraph("The reading was written without consulting the other studies in this repository, and it does not "
                  "change them. Those studies test whether the book is Hebrew, and so far no test has confirmed it. "
                  "This book starts from the assumption instead and asks what would follow. It is also separate from "
                  "the two imagined readings in the folder above it, which were written independently.", body),
        Paragraph("Sources of the assumed book", head),
        Paragraph("Bereshit Rabbah 10:6. Sefer Yetzirah 1:13, 2:4, 5:2. Sefer ha-Razim. Mishnah Mikvaot 1:7 and 6:7. "
                  "Keritot 6a. Zohar II 211b, III 97b to 98b and 167b. Joseph Gikatilla, Sha\u2019arei Orah. "
                  "Isaiah 3:18 to 24 and 6:3. Job 38:31.", body),
    ], pdf)
    pdf.showPage()
    sheet += 1

    sheet = contents_sheet(pdf, sheet, runs)

    with (HERE / "anchors.csv").open(encoding="utf-8") as stream:
        anchors = list(csv.DictReader(stream))
    pdf.bookmarkPage("anchors")
    pdf.addOutlineEntry("Recurring words", "anchors", level=0)
    row = style("anchor", "Sans", 7.6, 10.2, spaceAfter=1.8)
    rows = [Paragraph(f'<font name="Mono" color="#26418f">{escape(a["eva"])}</font>&nbsp;&nbsp;'
                      f'<font color="#5b6272">{escape(a["read_as"])}</font>&nbsp;&nbsp;{escape(a["motif"])}', row)
            for a in anchors]
    while rows:
        chrome(pdf, "Recurring words", "The 136 anchors and their fixed motifs", sheet)
        for frame in columns(MARGIN, W - 2 * MARGIN, 4, TOP, BOTTOM, gap=20):
            fill(frame, rows, pdf)
        pdf.showPage()
        sheet += 1
    return sheet


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=HERE / "six-gates.pdf")
    parser.add_argument("--scans", nargs=2, type=int, metavar=("FIRST", "LAST"))
    parser.add_argument("--pages", type=Path, default=PAGES, help="folder of page readings")
    parser.add_argument("--long-side", type=int, default=1000, help="pixels on the longer side of each embedded image")
    args = parser.parse_args()
    fonts()
    small = WORK / "pdf-img"
    small.mkdir(parents=True, exist_ok=True)
    layouts = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((WORK / "layout").glob("scan-*.json"))]
    if not layouts:
        raise SystemExit("Run publications/mystical-reading/six-gates/layout.py first.")
    if args.scans:
        layouts = [l for l in layouts if args.scans[0] <= l["scan"] <= args.scans[1]]
    ready = [(l, args.pages / f"scan-{l['scan']:03d}.json") for l in layouts]
    ready = [(l, json.loads(p.read_text(encoding="utf-8"))) for l, p in ready if p.exists()]
    images = {}
    for layout, _ in ready:
        source = WORK / "img" / f"scan-{layout['scan']:03d}.jpg"
        image = small / f"scan-{layout['scan']:03d}-{args.long_side}.jpg"
        if not image.exists():
            with Image.open(source) as full:
                full.thumbnail((args.long_side, args.long_side), Image.LANCZOS)
                full.save(image, "JPEG", quality=72, optimize=True)
        images[layout["scan"]] = image
        large = small / f"scan-{layout['scan']:03d}-full.jpg"
        if not large.exists():
            with Image.open(source) as full:
                full.save(large, "JPEG", quality=74, optimize=True)

    def render(target, runs):
        pdf = canvas.Canvas(target, pagesize=(W, H), invariant=1, pageCompression=1)
        pdf.setTitle("The Voynich Manuscript: a predicted mystical reading (Six Gates edition)")
        pdf.setSubject("A conjectural page-by-page reading of Beinecke MS 408. Not a translation.")
        pdf.setAuthor("AI-assisted investigation of Beinecke MS 408")
        sheet = front(pdf, 1, len(ready), len(layouts), images, runs)
        found = []
        for layout, page in ready:
            part = part_of(layout)
            key = f"scan{layout['scan']}"
            pdf.bookmarkPage(key)
            if not found or found[-1]["part"] != part:
                found.append({"part": part, "first_label": layout["label"], "first_scan": layout["scan"], "sheet": sheet})
                pdf.bookmarkPage(f"part{layout['scan']}")
                pdf.addOutlineEntry(part, f"part{layout['scan']}", level=0)
            found[-1].update(last_label=layout["label"], last_scan=layout["scan"])
            pdf.addOutlineEntry(f"{layout['label']}  (scan {layout['scan']})", key, level=1)
            sheet = scan_sheets(pdf, layout, page, images[layout["scan"]], sheet, small / f"scan-{layout['scan']:03d}-full.jpg")
        pdf.showOutline()
        pdf.save()
        return sheet, found

    _, runs = render(io.BytesIO(), [])
    sheet, _ = render(str(args.output), runs)
    print(f"{args.output.name}: {sheet - 1} sheets, {len(ready)} of {len(layouts)} scans, "
          f"{args.output.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
