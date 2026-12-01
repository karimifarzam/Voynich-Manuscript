"""Build and verify the side-by-side speculative edition of Beinecke MS 408."""
from __future__ import annotations

import argparse
import csv
import io
import json
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

import pymupdf
from PIL import Image
from reportlab import rl_config
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfgen import canvas

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "interpretation/reader"))
import atlas

W, H = 864, 612
LEFT, IMAGE_RIGHT, TEXT_X, RIGHT = 34, 442, 478, 830
TOP, BOTTOM = 497, 78
INK, MUTED, ACCENT = "#232b27", "#525f54", "#345949"
PAPER, RULE, PANEL = "#fcfaf6", "#bfbfb0", "#f0eee6"
BOOK_TITLE = "The Voynich Manuscript"
SUBTITLE = "An imagined mystical reading"
DEFAULT_PDF = HERE / "voynich-imagined-mystical-reading.pdf"


@dataclass(frozen=True)
class Entry:
    panel: str
    section: str
    quire: str
    scans: tuple[int, ...]
    yale: str
    title: str
    reading: str
    anchor: str

    @property
    def heading(self):
        if self.section == "physical":
            return self.title
        return "Rosettes foldout" if self.panel == "fRos" else self.panel


def load_entries(folder):
    writings = {}
    for path in sorted(folder.glob("*.json")):
        for entry in json.loads(path.read_text(encoding="utf-8")):
            panel = entry["panel"]
            if panel in writings:
                raise ValueError(f"Duplicate reading {panel}")
            for key in ("title", "reading", "anchor"):
                if not isinstance(entry[key], str) or not entry[key].strip():
                    raise ValueError(f"Missing {key} on {panel}")
            writings[panel] = entry

    reader = ROOT / "interpretation/reader"
    scans = atlas.read(reader / "scans.csv")
    panels = {r["panel"]: r for r in atlas.read(reader / "panels.csv")}
    entries = []
    for scan in scans:
        number = int(scan["pdf_page"])
        for panel in scan["interpreted_panels"].split("|"):
            if panel and number != int(panels[panel]["pdf_pages"].split("|")[0]):
                continue
            key = panel or f"surface-{number}"
            if key not in writings:
                raise ValueError(f"No reading for {key}")
            reading = writings.pop(key)
            row = panels.get(panel)
            numbers = tuple(map(int, row["pdf_pages"].split("|"))) if row else (number,)
            entries.append(Entry(
                key, row["section"] if row else "physical", row["quire"] if row else "",
                numbers, scan["yale_url"], reading["title"], reading["reading"], reading["anchor"],
            ))

    encountered = {entry.panel for entry in entries if entry.quire}
    if writings or encountered != panels.keys():
        raise ValueError(f"Coverage mismatch: {sorted(writings)}, {sorted(panels.keys() - encountered)}")
    if len({entry.reading for entry in entries}) != len(entries):
        raise ValueError("More than one panel shares the same reading")
    if {i for e in entries for i in e.scans} != {int(r["pdf_page"]) for r in scans}:
        raise ValueError("At least one facsimile scan is missing")
    return entries, scans


class Images(atlas.Images):
    def get(self, scan, folio="", box=None):
        key = (scan, folio == "f72r3", box)
        if key not in self.cache:
            if folio == "f72r3":
                # The full opened Yale photo shows the rim of Cancer, obscured in scan 130.
                raw = (atlas.ART / "unfolded.jpg").read_bytes()
                box = (.675, 0, 1, 1)
            else:
                page = self.doc[scan - 1]
                raw = self.doc.extract_image(page.get_images()[0][0])["image"]
            with Image.open(io.BytesIO(raw)) as source:
                picture = source.convert("RGB")
            if box:
                picture = picture.crop(tuple(round(edge * dimension) for edge, dimension
                                             in zip(box, (*picture.size, *picture.size), strict=True)))
            limit = 1536 if scan == 158 else 1280
            picture.thumbnail((limit, limit), Image.Resampling.LANCZOS)
            stream = io.BytesIO()
            picture.save(stream, format="JPEG", quality=79, optimize=True)
            self.cache[key] = stream.getvalue(), picture.size
        return self.cache[key]


def text(c, x, y, value, size=10, font="AtlasSans", color=INK, right=False):
    atlas.text(c, x, y, value, size, font, color, right)


def line(c, x1, y, x2):
    c.setStrokeColor(HexColor(RULE))
    c.setLineWidth(.55)
    c.line(x1, y, x2, y)


def paragraph(c, value, x, top, width, size, leading, font="AtlasSerif", color=INK):
    p = atlas.paragraph(value, size, leading, font, color)
    return atlas.draw_paragraph(c, p, x, top, width)


def link(c, x, y, label, target, internal=False):
    text(c, x, y, label, 9, "AtlasBold", ACCENT)
    width = pdfmetrics.stringWidth(label, "AtlasBold", 9)
    bounds = x, y - 3, x + width, y + 11
    if internal:
        c.linkRect("", target, bounds, relative=0, thickness=0)
    else:
        c.linkURL(target, bounds, relative=0, thickness=0)
    return x + width


def backdrop(c):
    c.setFillColor(HexColor(PAPER))
    c.rect(0, 0, W, H, stroke=0, fill=1)


def footer(c, label):
    line(c, LEFT, 41, RIGHT)
    link(c, LEFT, 23, "Contents", "contents", True)
    text(c, LEFT + 67, 23, label, 8.5, color=MUTED)
    text(c, RIGHT, 23, str(c.getPageNumber()), 8.5, color=MUTED, right=True)


def image(c, raw, dimensions, left, bottom, right, top, url):
    iw, ih = dimensions
    scale = min((right - left) / iw, (top - bottom) / ih)
    w, h = iw * scale, ih * scale
    x, y = left + (right - left - w) / 2, bottom + (top - bottom - h) / 2
    c.drawImage(ImageReader(io.BytesIO(raw)), x, y, w, h)
    c.linkURL(url, (x, y, x + w, y + h), relative=0, thickness=0)


def choice_rows(entries):
    groups = defaultdict(list)
    for e in entries:
        group = f"Quire {e.quire}" if e.quire else (
            "Front binding" if e.scans[0] <= 2 else "Rear binding and flyleaves"
        )
        groups[group].append(e)
    return groups


def cover(c, images, entries, scans, foldouts):
    backdrop(c)
    c.bookmarkPage("title")
    c.addOutlineEntry("About this edition", "title", 0)
    text(c, LEFT, H - 54, "BEINECKE MS 408", 10, "AtlasBold", ACCENT)
    text(c, LEFT, H - 118, BOOK_TITLE, 35, "AtlasSerif")
    text(c, LEFT, H - 157, SUBTITLE, 25, "AtlasSerif", ACCENT)
    line(c, LEFT, H - 177, 472)
    y = paragraph(c, (
        "What might this book say if its writers used Hebrew or Aramaic and worked within a "
        "Kabbalistic tradition? This edition answers one folio at a time. Its English passages "
        "are original reconstructions guided by the pictures, the position of the writing "
        "and comparisons with historical mystical texts. The Voynich script remains undeciphered."
    ), LEFT, H - 204, 410, 13.5, 19)
    y = paragraph(c, (
        f"The edition follows all {len(scans)} scans in the supplied public facsimile. "
        f"There are {len([e for e in entries if e.quire])} manuscript-panel readings alongside "
        "their images and five notes for the bindings and flyleaves. Text-only pages give "
        "the writer fewer clues. In each entry a short note identifies what can actually "
        "be seen on the page."
    ), LEFT, y - 17, 410, 11.5, 16, "AtlasSans", MUTED)
    y = paragraph(c, (
        f"The {len(foldouts)} foldout views at the end preserve the layouts of shared "
        "photographs. Select any individual image to open its Yale record."
    ), LEFT, y - 14, 410, 11.5, 16, "AtlasSans", MUTED)
    x = link(c, LEFT, y - 24, "Browse the folios", "contents", True)
    link(c, x + 24, y - 24, "Yale manuscript record", atlas.YALE)
    raw, dim = images.get(158)
    image(c, raw, dim, 498, 139, RIGHT, 479, atlas.YALE)
    text(c, 502, 119, "The opened Rosettes foldout", 9, color=MUTED)
    footer(c, "A speculative English edition")
    c.showPage()


def contents(c, groups, positions):
    backdrop(c)
    c.bookmarkPage("contents")
    c.addOutlineEntry("Contents", "contents", 0)
    text(c, LEFT, H - 58, "Contents", 31, "AtlasSerif")
    y = paragraph(c, "Choose a gathering here or an individual folio in the PDF bookmarks.",
                  LEFT, H - 79, RIGHT - LEFT, 12, 16, "AtlasSans", MUTED)
    line(c, LEFT, y - 12, RIGHT)
    rows = list(groups.items()) + [("Foldout photographs", None)]
    first_column = (len(rows) + 1) // 2
    for i, (group, group_entries) in enumerate(rows):
        column, offset = divmod(i, first_column)
        left = LEFT + column * 409
        yy = y - 45 - offset * 31
        if group_entries is None:
            label, target, description = group, "foldouts", "Full spread views"
        else:
            first, last = group_entries[0], group_entries[-1]
            label, target = group, first.panel
            description = f"{first.panel}–{last.panel}" if first.quire else "Physical surfaces"
        link(c, left, yy, label, target, True)
        text(c, left + 153, yy, description, 9.3, color=MUTED)
        text(c, left + 369, yy, str(positions[target]), 9.5, right=True)
        line(c, left, yy - 11, left + 369)
    footer(c, "Beinecke MS 408")
    c.showPage()


def entry_page(c, images, entry, group, previous, next_panel, foldout_scans):
    backdrop(c)
    c.bookmarkPage(entry.panel)
    if previous != group:
        c.addOutlineEntry(group, entry.panel, 0, closed=True)
    c.addOutlineEntry(f"{entry.heading} · {entry.title}" if entry.quire else entry.title, entry.panel, 1)
    text(c, LEFT, H - 46, entry.heading, 26 if entry.quire else 21, "AtlasSerif")
    text(c, RIGHT, H - 42, atlas.SECTION[entry.section], 10, "AtlasBold", ACCENT, right=True)
    line(c, LEFT, H - 59, RIGHT)
    text(c, LEFT, H - 85, "MANUSCRIPT IMAGE", 9, "AtlasBold", ACCENT)
    text(c, TEXT_X, H - 85, "SPECULATIVE ENGLISH" if entry.quire else "SURFACE NOTE",
         9, "AtlasBold", ACCENT)
    scan = entry.scans[0]
    image_row = dict(panel=entry.panel, pdf_page=scan, yale_url=entry.yale, region="Entire panel")
    images.draw(c, image_row, LEFT, BOTTOM, IMAGE_RIGHT, TOP)
    x = link(c, LEFT, 60, "Yale source", entry.yale)
    for n in entry.scans:
        x = link(c, x + 18, 60, f"Scan {n}", atlas.BASE_URL + f"#page={n}")
        if n in foldout_scans:
            x = link(c, x + 18, 60, "Full spread", f"spread-{n}", True)

    width = RIGHT - TEXT_X
    y = TOP + 5
    if entry.quire:
        y = paragraph(c, entry.title, TEXT_X, y, width, 22.5, 26, color=ACCENT) - 14
    anchor = atlas.paragraph(entry.anchor, 10, 14, "AtlasSans", MUTED)
    _, ah = anchor.wrap(width - 28, H)
    paragraphs = entry.reading.split("\n\n")
    for fontsize, leading in ((14, 19), (13.5, 18), (12.5, 16.7)):
        body = [atlas.paragraph(part, fontsize, leading, "AtlasSerif", INK) for part in paragraphs]
        heights = [p.wrap(width, H)[1] for p in body]
        if y - sum(heights) - 10 * len(body) >= 112 + ah:
            break
    else:
        raise ValueError(f"Reading exceeds the available space on {entry.panel}")
    for p, height in zip(body, heights, strict=True):
        p.drawOn(c, TEXT_X, y - height)
        y -= height + 10
    box_top = min(192, y - 7)
    box_bottom = box_top - ah - 41
    c.setFillColor(HexColor(PANEL))
    c.rect(TEXT_X, box_bottom, width, ah + 41, stroke=0, fill=1)
    text(c, TEXT_X + 14, box_top - 18, "WHAT THE IMAGE SHOWS", 8, "AtlasBold", ACCENT)
    anchor.drawOn(c, TEXT_X + 14, box_bottom + 12)

    footer(c, "Imagined text under the Hebrew or Aramaic mystical premise" if entry.quire else "Binding and flyleaves")
    if next_panel:
        link(c, RIGHT - 153, 23, "Next page", next_panel, True)
    c.showPage()


def appendix(c, images, foldouts):
    for i, record in enumerate(foldouts):
        backdrop(c)
        scan = int(record["pdf_page"])
        c.bookmarkPage(f"spread-{scan}")
        if i == 0:
            c.bookmarkPage("foldouts")
            c.addOutlineEntry("Full spread photographs", "foldouts", 0, closed=True)
        c.addOutlineEntry(f"Scan {scan} · {record['surface']}", f"spread-{scan}", 1)
        text(c, LEFT, H - 47, f"Full spread · Scan {scan}", 26, "AtlasSerif")
        text(c, RIGHT, H - 42, "FACSIMILE APPENDIX", 9, "AtlasBold", ACCENT, right=True)
        line(c, LEFT, H - 60, RIGHT)
        raw, dim = images.get(scan)
        image(c, raw, dim, LEFT, 94, RIGHT, H - 77, record["yale_url"])
        x = LEFT
        for panel in record["interpreted_panels"].split("|"):
            x = link(c, x, 73, panel, panel, True) + 19
        link(c, x + 15, 73, "Yale source", record["yale_url"])
        footer(c, "Complete photographed spread")
        c.showPage()


def build(output, entries, scans):
    folds = [r for r in scans if "|" in r["interpreted_panels"]]
    positions = {e.panel: i for i, e in enumerate(entries, 3)}
    positions["foldouts"] = len(entries) + 3
    groups = choice_rows(entries)
    atlas.register_fonts()
    rl_config.useA85 = 0
    c = canvas.Canvas(str(output), pagesize=(W, H), pageCompression=1, invariant=1)
    c.setTitle(f"{BOOK_TITLE} · {SUBTITLE}")
    c.setSubject("Original speculative English passages alongside their manuscript images")
    c.setAuthor("Voynich Manuscript Research")
    foldout_scans = {int(r["pdf_page"]) for r in folds}
    with pymupdf.open(atlas.PAPER) as source:
        if len(source) != len(scans):
            raise ValueError("The facsimile and its scan register differ")
        images = Images(source)
        cover(c, images, entries, scans, folds)
        contents(c, groups, positions)
        previous = None
        for group, group_entries in groups.items():
            for e in group_entries:
                next_index = positions[e.panel] - 2
                next_name = entries[next_index].panel if next_index < len(entries) else None
                entry_page(c, images, e, group, previous, next_name, foldout_scans)
                previous = group
        appendix(c, images, folds)
    c.save()
    verify(output, entries, folds)
    return positions


def verify(path, entries, folds):
    with pymupdf.open(path) as pdf:
        if len(pdf) != len(entries) + len(folds) + 2:
            raise ValueError("Unexpected number of PDF pages")
        targets = {p for _, _, p in pdf.get_toc()}
        for i, entry in enumerate(entries, 2):
            page = pdf[i]
            content = atlas.normalize(page.get_text())
            if (
                not page.get_images()
                or i + 1 not in targets
                or not all(atlas.normalize(part) in content
                           for part in (entry.title, entry.reading, entry.anchor))
            ):
                raise ValueError(f"PDF entry {entry.panel} is missing its image, bookmark or text")
            urls = {item.get("uri") for item in page.get_links()}
            if entry.yale not in urls or any(atlas.BASE_URL + f"#page={n}" not in urls for n in entry.scans):
                raise ValueError(f"Missing source link on {entry.panel}")
            if entry.panel == "f101v" and len(page.get_images()) != 2:
                raise ValueError("Both exposures are required for f101v")
        for i, fold in enumerate(folds, len(entries) + 2):
            page = pdf[i]
            if not page.get_images() or i + 1 not in targets:
                raise ValueError(f"Missing appendix image or bookmark at scan {fold['pdf_page']}")
        print(f"Verified {len(entries)} paired entries and {len(folds)} foldout views "
              f"in {len(pdf)} PDF pages ({path.stat().st_size / 2**20:.1f} MiB).")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--entries", type=Path, default=HERE / "entries")
    parser.add_argument("--output", type=Path, default=DEFAULT_PDF)
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    entries, scans = load_entries(args.entries)
    pages = build(args.output, entries, scans)
    with args.output.with_name("page-index.csv").open("w", encoding="utf-8", newline="") as stream:
        table = csv.writer(stream, lineterminator="\n")
        table.writerow(("edition_page", "panel", "section", "quire", "facsimile_scans", "title", "yale_url"))
        for e in entries:
            table.writerow((pages[e.panel], e.panel, e.section, e.quire,
                            "|".join(map(str, e.scans)), e.title, e.yale))


if __name__ == "__main__":
    main()
