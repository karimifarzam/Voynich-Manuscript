"""Typeset The Garden and the Stars using the audited facsimile and panel register."""
import csv
import io
import sys
from collections import Counter
from pathlib import Path

import pymupdf
from fontTools.ttLib import TTFont as VariableFont
from fontTools.varLib.instancer import instantiateVariableFont
from PIL import Image, ImageOps
from reportlab import rl_config
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import build as base

atlas = base.atlas
W, H = 980, 640
DIVIDE, X, END = 498, 542, 932
MEASURE = END - X
INK, SECONDARY, BLUE = "#191b1e", "#555b61", "#23588d"
WHITE, MAT, RULE = "#ffffff", "#f1f2f2", "#cdd1d4"
TITLE = "The Garden and the Stars"
PDF = HERE / "voynich-astra.pdf"

# These are editorial routes through the English, not a reconstructed foliation.
SCENES = (("f78r", "f78v", "f81r"), ("f79r", "f79v"), ("f82v", "f83r"))
SCENE_STEP = {panel: (i, scene) for scene in SCENES for i, panel in enumerate(scene)}


def reading_form(e):
    if e.panel in SCENE_STEP:
        i, scene = SCENE_STEP[e.panel]
        return f"Linked scene {i+1} of {len(scene)}"
    exceptions = {
        "fRos": "A walk through the diagram",
        "f65r": "Plant caption",
        "f66r": "Bedside account and lists",
        "f108v": "Continuous scene",
        "f111r": "Continuous address",
        "f116r": "Short entries and a closing scene",
    }
    defaults = {
        "herbal": "Plant entry", "zodiac": "Zodiac station",
        "biological": "Single scene", "pharmaceutical": "Shelf entry",
        "astronomical": "Diagram reading", "cosmological": "Diagram reading",
        "stars": "Short entries", "text": "Prose", "physical": "Object note",
    }
    return exceptions.get(e.panel, defaults[e.section])


def register_fonts():
    for name, face_name, path, weight, optical in (
        ("Interface", "Inter-Book", "inter/Inter.ttf", 430, 14),
        ("Display", "Inter-DisplaySemibold", "inter/Inter.ttf", 620, 32),
        ("Reading", "SourceSerif4-Book", "source-serif/SourceSerif4.ttf", 400, 18),
    ):
        variable = VariableFont(HERE / "fonts" / path, recalcTimestamp=False)
        face = instantiateVariableFont(variable, {"wght": weight, "opsz": optical}, inplace=True)
        # ReportLab identifies embedded faces by PostScript name, even across weights.
        face["name"].setName(face_name, 6, 3, 1, 0x409)
        buffer = io.BytesIO()
        face.save(buffer)
        buffer.seek(0)
        pdfmetrics.registerFont(TTFont(name, buffer))


def fill(c, x, y, w, h, color):
    c.setFillColor(HexColor(color))
    c.rect(x, y, w, h, fill=1, stroke=0)


def label(c, x, y, words, size=10, font="Interface", color=INK, right=False):
    atlas.text(c, x, y, words, size, font, color, right)


def rule(c, x, y, end):
    c.setStrokeColor(HexColor(RULE))
    c.setLineWidth(.65)
    c.line(x, y, end, y)


def paragraph(c, words, x, top, width, size, leading, font="Reading", color=INK):
    return atlas.draw_paragraph(c, atlas.paragraph(words, size, leading, font, color), x, top, width)


def link(c, x, y, words, target, external=False, size=10):
    label(c, x, y, words, size, "Interface", BLUE)
    end = x + pdfmetrics.stringWidth(words, "Interface", size)
    bounds = (x, y - 4, end, y + size + 3)
    if external:
        c.linkURL(target, bounds, thickness=0)
    else:
        c.linkRect("", target, bounds, thickness=0)
    return end


def cover(c, images, entries):
    c.bookmarkPage("cover")
    c.addOutlineEntry("The Garden and the Stars", "cover", 0)
    fill(c, 0, 0, W, H, "#fafafa")
    left = 49
    label(c, left, 579, "THE VOYNICH MANUSCRIPT", 11, "Display")
    label(c, left, 553, "Beinecke MS 408", 12, color=SECONDARY)
    label(c, left-3, 388, "The Garden", 62, "Display")
    label(c, left-3, 319, "and the Stars", 62, "Display")
    paragraph(c, "An imagined English reading", left, 282, 415, 22, 29)
    label(c, left, 111, "Astra edition", 13, "Display")
    rule(c, left, 87, 452)
    link(c, left, 57, "Open the reader", "contents", size=12)
    label(c, 452, 58, "Cover detail  ·  f16v", 9.5, color=SECONDARY, right=True)
    plant = next(e for e in entries if e.panel == "f16v")
    raw, _ = images.get(plant.scans[0], box=(.22, .05, .946, .773))
    with Image.open(io.BytesIO(raw)) as img:
        crop = ImageOps.fit(img, (940, 1280), method=Image.Resampling.LANCZOS)
        clipped = io.BytesIO()
        crop.save(clipped, format="JPEG", quality=88)
    c.drawImage(ImageReader(io.BytesIO(clipped.getvalue())), 510, 0, W-510, H)
    c.linkRect("", "f16v", (510, 0, W, H), thickness=0)
    c.showPage()


def contents(c, entries):
    c.bookmarkPage("contents")
    c.addOutlineEntry("Contents", "contents", 0)
    left = 49
    label(c, left, 580, "The Garden and the Stars", 12, "Display")
    label(c, END, 580, "Astra edition", 11, color=SECONDARY, right=True)
    label(c, left-2, 491, "Contents", 46, "Display")
    y = paragraph(c, "Imagine that someone writing in Hebrew or Aramaic made this book for a companion in a Kabbalistic circle. What might one reader have said to the other over an open leaf?", left, 452, 377, 22, 29)
    y = paragraph(c, "Astra composed these English passages from the pictures and the arrangement of the writing. The Voynich script remains undeciphered. The people, prayers and events in the English belong to this imagined book.", left, y-23, 374, 12, 18, "Interface", SECONDARY)
    y = paragraph(c, "One drawing continues from f78v to f81r across the original folded sheet. The English follows that join. Elsewhere a star may mark an individual saying or stand beside a scene that runs on. The note on each folio describes the visible evidence.", left, y-15, 374, 12, 18, "Interface", SECONDARY)
    link(c, left, y-21, "Read the joined scene", "f78v")
    link(c, 210, y-21, "Read the separate sayings", "f104r")
    link(c, left, 48, "Begin at the front cover", "surface-1")
    link(c, 240, 48, "Yale collection record", atlas.YALE, external=True)
    x = 490
    label(c, x, 491, "Browse by subject", 22, "Display")
    label(c, x, 461, "Each link opens the first example in manuscript order.", 11, color=SECONDARY)
    label(c, END, 461, "Views", 10, color=SECONDARY, right=True)
    counts = Counter(e.section for e in entries)
    rows = [(atlas.SECTION[k], next(e.panel for e in entries if e.section == k), counts[k])
            for k in ("text", "herbal", "astronomical", "cosmological", "zodiac",
                      "biological", "pharmaceutical", "stars", "physical")]
    rows.append(("Full foldout photographs", "foldouts", 14))
    for i, (name, target, count) in enumerate(rows):
        y = 420 - i*36
        link(c, x, y, name, target, size=12)
        label(c, END, y, str(count), 11, color=SECONDARY, right=True)
        rule(c, x, y-11, END)
    c.showPage()


def panel_photo(c, images, entry, scans):
    x1, x2, low, high = 22, DIVIDE-22, 58, 590
    scan = entry.scans[0]
    if entry.panel == "f101v":
        pieces = [(images.get(n, box=crop), scans[n-1]["yale_url"])
                  for n, crop in ((179, (.20, 0, .99, 1)), (180, (.06, 0, .37, 1)))]
        aspect = sum(w/h for ((_, (w, h)), _) in pieces)
        gap = 4
        height = min(high-low, (x2-x1-gap)/aspect)
        x = (x1+x2-height*aspect-gap)/2
        y = (high+low-height)/2
        for ((raw, (w, h)), url) in pieces:
            width = height*w/h
            base.image(c, raw, (w, h), x, y, x+width, y+height, url)
            x += width+gap
        return
    _, box = atlas.view(dict(panel=entry.panel, pdf_page=scan, region="Entire panel"))
    raw, dim = images.get(scan, entry.panel, box)
    base.image(c, raw, dim, x1, low, x2, high, entry.yale)


def heading(c, title):
    def width(words):
        return pdfmetrics.stringWidth(words, "Display", 29)

    lines = [title]
    if width(title) > MEASURE:
        words = title.split()
        pairs = [(" ".join(words[:i]), " ".join(words[i:])) for i in range(1, len(words))]
        fits = [(a, b) for a, b in pairs if max(width(a), width(b)) <= MEASURE]
        if fits:
            lines = min(fits, key=lambda pair: abs(width(pair[0])-width(pair[1])))
    y = 534
    for line in lines:
        y = paragraph(c, line, X, y, MEASURE, 29, 32, "Display")
    return y


def entry_page(c, images, e, scans, folds, next_panel, first_in_group, group):
    c.bookmarkPage(e.panel)
    if first_in_group:
        c.addOutlineEntry(group, e.panel, 0, closed=True)
    c.addOutlineEntry(f"{e.panel}  /  {e.title}" if e.quire else e.title, e.panel, 1)
    fill(c, 0, 0, DIVIDE, H, MAT)
    running = "Rosettes foldout" if e.panel == "fRos" else e.panel
    label(c, 24, 611, running if e.quire else "Binding and flyleaves", 13, "Display")
    label(c, DIVIDE-24, 612, "Beinecke MS 408", 9.5, color=SECONDARY, right=True)
    panel_photo(c, images, e, scans)
    end = link(c, 24, 24, "Yale image", e.yale, external=True)
    for n in e.scans:
        end = link(c, end+17, 24, f"Scan {n}", atlas.BASE_URL+f"#page={n}", external=True)
        if n in folds:
            end = link(c, end+17, 24, "Full foldout", f"spread-{n}")
    label(c, X, 609, atlas.SECTION[e.section], 12, "Display")
    label(c, END, 610, f"Quire {e.quire}" if e.quire else "Object note", 10, color=SECONDARY, right=True)
    rule(c, X, 591, END)
    form = f"IMAGINED ENGLISH  /  {reading_form(e).upper()}" if e.quire else "THE PHYSICAL BOOK"
    label(c, X, 553, form, 9.5, "Display", SECONDARY)
    title_end = heading(c, e.title)
    note = atlas.paragraph(e.anchor, 11, 15, "Interface", SECONDARY)
    _, note_height = note.wrap(MEASURE, H)
    note_floor = 72
    note_top = note_floor + note_height
    rule(c, X, note_top+34, END)
    label(c, X, note_top+12, "On the folio" if e.quire else "On the surface", 10.5, "Display")
    note.drawOn(c, X, note_floor)
    parts = e.reading.split("\n\n")
    start = title_end-18
    for size, leading, gap in ((18,24,12),(17,22.5,11),(16,21,10),(15,19.5,9),(14,18.5,8)):
        body = [atlas.paragraph(p, size, leading, "Reading", INK) for p in parts]
        heights = [p.wrap(MEASURE, H)[1] for p in body]
        if start - sum(heights) - gap*(len(body)-1) >= note_top+48:
            break
    else:
        raise ValueError(f"Insufficient space for {e.panel}")
    y = start
    for p, height in zip(body, heights, strict=True):
        p.drawOn(c, X, y-height)
        y -= height+gap
    end = link(c, X, 24, "Contents", "contents")
    end = link(c, end+21, 24, "Next page", next_panel)
    if e.panel in SCENE_STEP:
        i, scene = SCENE_STEP[e.panel]
        target = scene[(i+1) % len(scene)]
        action = "Start of scene" if target == scene[0] else "Continue scene"
        link(c, end+21, 24, f"{action} · {target}", target)
    label(c, END, 24, str(c.getPageNumber()), 10, color=SECONDARY, right=True)
    c.showPage()


def appendices(c, images, folds):
    for i, r in enumerate(folds):
        n = int(r["pdf_page"])
        target = f"spread-{n}"
        if not i:
            c.bookmarkPage("foldouts")
            c.addOutlineEntry("Full foldout photographs", "foldouts", 0, closed=True)
        c.bookmarkPage(target)
        c.addOutlineEntry(f"Scan {n}  /  {r['surface']}", target, 1)
        fill(c, 0, 0, W, H, MAT)
        label(c, 29, 598, "Full foldout", 25, "Display")
        label(c, W-29, 601, f"Facsimile scan {n}", 12, color=SECONDARY, right=True)
        base.image(c, *images.get(n), 28, 70, W-28, 565, r["yale_url"])
        x = 29
        for panel in r["interpreted_panels"].split("|"):
            x = link(c, x, 32, panel, panel, size=11) + 17
        link(c, x+9, 32, "Yale image", r["yale_url"], external=True)
        link(c, W-147, 32, "Contents", "contents")
        label(c, W-29, 32, str(c.getPageNumber()), 10, color=SECONDARY, right=True)
        c.showPage()


def verify_navigation(path, entries):
    positions = {e.panel: i for i, e in enumerate(entries, 3)}
    with pymupdf.open(path) as doc:
        for entry in entries:
            number = positions[entry.panel]
            page = doc[number-1]
            destinations = set()
            for item in page.get_links():
                if item["kind"] == pymupdf.LINK_GOTO:
                    destinations.add(int(item["page"]) + 1)
                elif item["kind"] == pymupdf.LINK_NAMED and "page" in item:
                    destinations.add(int(item["page"]))
            expected = {2, number+1}
            if entry.panel in SCENE_STEP:
                i, scene = SCENE_STEP[entry.panel]
                expected.add(positions[scene[(i+1) % len(scene)]])
            if not expected <= destinations:
                raise ValueError(f"Missing reading navigation on {entry.panel}")
            if entry.quire and reading_form(entry).upper() not in page.get_text():
                raise ValueError(f"Missing reading form on {entry.panel}")


def main():
    entries, scans = base.load_entries(HERE/"entries")
    folds = [r for r in scans if "|" in r["interpreted_panels"]]
    fold_numbers = {int(r["pdf_page"]) for r in folds}
    register_fonts()
    rl_config.useA85 = 0
    c = Canvas(str(PDF), pagesize=(W,H), pageCompression=1, invariant=1, initialFontName="Interface")
    c.setTitle(f"{TITLE} · The Voynich Manuscript, Astra edition")
    c.setAuthor("Astra · Voynich Manuscript Research")
    c.setSubject("An imagined English reading of Beinecke MS 408")
    with pymupdf.open(atlas.PAPER) as source:
        if len(source) != len(scans):
            raise ValueError("Facsimile and scan register differ")
        images = base.Images(source)
        cover(c, images, entries)
        contents(c, entries)
        following = dict(zip([e.panel for e in entries], [e.panel for e in entries[1:]] + ["foldouts"], strict=True))
        for group, items in base.choice_rows(entries).items():
            for i, e in enumerate(items):
                entry_page(c, images, e, scans, fold_numbers, following[e.panel], not i, group)
        appendices(c, images, folds)
    c.save()
    base.verify(PDF, entries, folds)
    verify_navigation(PDF, entries)
    with (HERE/"page-index.csv").open("w", encoding="utf-8", newline="") as f:
        table = csv.writer(f, lineterminator="\n")
        table.writerow(("edition_page", "panel", "section", "quire", "facsimile_scans", "title", "reading_form", "scene_in_reading_order", "yale_url"))
        for i, e in enumerate(entries, 3):
            scene = "|".join(SCENE_STEP[e.panel][1]) if e.panel in SCENE_STEP else ""
            table.writerow((i, e.panel, e.section, e.quire, "|".join(map(str,e.scans)),
                            e.title, reading_form(e), scene, e.yale))


if __name__ == "__main__":
    main()
