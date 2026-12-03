"""Render the botanical panel catalogue and its contact sheets from local sources."""
import argparse
import csv
import hashlib
import io
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EXPECTED_PDF = "4a74ebc44b92b09b93c1461974b1c432b7a62f30bd80ef89bba9517c4bf8224b"

# Horizontal fractions in the full imaged spreads, from the printed PDF scan.
# The original labelled folio is the authority for its exact physical boundaries.
SPREADS = {
    162: (("f88v", "f89r1", "f89r2"), (.07, .325, .595, .995)),
    164: (("f89v1", "f90r1", "f90r2"), (.07, .391, .705, .99)),
    170: (("f94v", "f95r1", "f95r2"), (.07, .390, .710, .99)),
    178: (("f100v", "f101r"), (.07, .407, .99)),
    180: (("f101v", "f102r1", "f102r2"), (.06, .370, .665, .99)),
}


def guide(rows, output):
    section = rows[0]["section"]
    title = ("Whole-plant portraits" if section == "herbal" else "Vessels and plant-part arrays")
    lines = [f"# {title}", "",
             f"{len(rows)} panels. Each entry links to the manuscript and gives the scan number in the supplied PDF. "
             "The interpretation is an inference from the drawing and writing arrangement. "
             "The comparison IDs refer to the [historical witnesses](sources.md). "
             "[Image contact sheets](contact-sheets.pdf) · [Combined register](panels.csv)", ""]
    quire = ""
    for row in rows:
        if row["quire"] != quire:
            quire = row["quire"]
            lines.extend([f"## Quire {quire}", ""])
        locus = row["text_layout"].replace("; ", ". ").replace("separate short loci:", "Separate short loci include")
        extra = (" · [Other half on scan 179](https://collections.library.yale.edu/catalog/2002046?child_oid=1006250)"
                 if row["folio"] == "f101v" else "")
        lines.extend([f'### {row["folio"]}' , "",
                      row["visible_features"], "",
                      row["proposed_reading"] + " " + row["alternative_or_limit"], "",
                      f'**Writing and location.** {locus} PDF scan {row["pdf_page"]}, {row["scan_region"]}. '
                      f'[Yale photograph]({row["yale_url"]}) · [Folio guide]({row["folio_reference"]}) · '
                      f'[Comparisons {row["comparison_ids"].replace(";", ", ")}](sources.md){extra}', ""])
    output.write_text("\n".join(lines), encoding="utf-8")


def contacts(all_rows, path):
    import pymupdf
    from PIL import Image
    source = ROOT / "inputs/facsimile/Voynich_Manuscript.pdf"
    if hashlib.sha256(source.read_bytes()).hexdigest() != EXPECTED_PDF:
        raise ValueError("Unexpected facsimile checksum")
    with pymupdf.open(source) as book, pymupdf.open() as dest:
        for section, cols in (("herbal", 5), ("pharmaceutical", 3)):
            rows = [r for r in all_rows if r["section"] == section]
            per_screen = cols * 2
            for index in range(0, len(rows), per_screen):
                page = dest.new_page(width=890, height=585)
                group = rows[index:index + per_screen]
                page.insert_text((14, 22), f'{section.capitalize()} | {group[0]["folio"]} to {group[-1]["folio"]}',
                                 fontname="hebo", fontsize=14)
                for i, row in enumerate(group):
                    n = int(row["pdf_page"])
                    embedded = book.extract_image(book[n - 1].get_images()[0][0])["image"]
                    image = Image.open(io.BytesIO(embedded)).convert("RGB")
                    if n in SPREADS:
                        names, cuts = SPREADS[n]
                        j = names.index(row["folio"])
                        image = image.crop((round(image.width * cuts[j]), 0,
                                            round(image.width * cuts[j + 1]), image.height))
                    scan_label = str(n)
                    if row["folio"] == "f101v":
                        # Separate exposures show opposite halves of one continuous design.
                        other = book.extract_image(book[178].get_images()[0][0])["image"]
                        left = Image.open(io.BytesIO(other)).convert("RGB")
                        left = left.crop((round(.2*left.width), 0, round(.99*left.width), left.height))
                        left = left.resize((round(left.width*image.height/left.height), image.height))
                        combined = Image.new("RGB", (left.width+15+image.width, image.height), "white")
                        combined.paste(left, (0, 0))
                        combined.paste(image, (left.width+15, 0))
                        image = combined
                        scan_label = "179 + 180"
                    cw = (890 - 24) / cols
                    x, y = 12 + (i % cols) * cw, 35 + (i // cols)*271
                    image.thumbnail((int(cw * 1.9), 493), Image.Resampling.LANCZOS)
                    buffer = io.BytesIO()
                    image.save(buffer, format="JPEG", quality=69, optimize=True)
                    page.insert_text((x + 3, y + 12), f"{row['folio']}  |  scan {scan_label}", fontsize=9)
                    target = pymupdf.Rect(x + 2, y + 17, x + cw - 4, y + 263)
                    page.insert_image(target, stream=buffer.getvalue(), keep_proportion=True)
                    if row["folio"] == "f101v":
                        split = (target.x0 + target.x1) / 2
                        left_area = pymupdf.Rect(target.x0, target.y0, split, target.y1)
                        url = "https://collections.library.yale.edu/catalog/2002046?child_oid=1006250"
                        page.insert_link({"kind": pymupdf.LINK_URI, "from": left_area, "uri": url})
                        target = pymupdf.Rect(split, target.y0, target.x1, target.y1)
                    page.insert_link({"kind": pymupdf.LINK_URI, "from": target, "uri": row["yale_url"]})
        dest.set_metadata(dict(title="Botanical contact sheets | Beinecke MS 408",
                               subject="ZL herbal and pharmaceutical panels | 145 views"))
        dest.save(path, deflate=True, no_new_id=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE)
    parser.add_argument("--images", action="store_true")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    with (HERE / "panels.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    for section in ("herbal", "pharmaceutical"):
        guide([r for r in rows if r["section"] == section], args.output / (section + ".md"))
    if args.images:
        contacts(rows, args.output / "contact-sheets.pdf")


if __name__ == "__main__":
    main()
