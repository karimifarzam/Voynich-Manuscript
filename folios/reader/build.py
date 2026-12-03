"""Join folio interpretations to the published facsimile and both diplomatic editions."""
import argparse
import csv
import gzip
import io
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
ROOT = STUDY.parent
INDEX = ROOT / "text-analysis/lexicon/index-data"

# In each row the edition supplies the physical relationship. The last field is
# a research question a reader can actually test, rather than a supplied gloss.
PLACEMENTS = {
    "Lz": "Caption beside a zodiac figure. Compare its form at other positions around the wheel.",
    "Lf": "Caption beside a depicted plant part. Compare the same spelling beside differently drawn parts.",
    "Lc": "Caption beside a container. Compare marks on other containers and in the adjoining prose.",
    "Ln": "Caption by a human figure. Check whether the same wording also occurs beside an object.",
    "Lt": "Caption by a tube or tub. Compare its wording across components and human figures.",
    "Ls": "Caption by a star. Compare with the other labelled stars and with ordinary text.",
    "Lp": "Caption associated with a plant. Compare its wording with captions on other plant plates.",
    "L0": "Freestanding short inscription without an assigned object. Inspect its placement in the image.",
    "Lx": "Short inscription with exceptional or ambiguous placement. Inspect its script and immediate setting.",
    "La": "Short inscription attached to a diagram. Use its local position to compare similar inscriptions.",
    "circular": "Writing follows a circular layout. Compare its position to adjacent arcs and repeated sectors.",
    "radial": "Writing lies along a radius. Compare its place and direction with neighboring sectors.",
    "paragraph": "Line of grouped writing. Read in sequence within the transcribed block and compare the page guide.",
    "other paragraph": "Paragraph-like writing in a special layout. Check its local block, margins and adjacent image.",
}


def read(path):
    with (gzip.open(path, "rt", encoding="utf8", newline="") if path.suffix == ".gz"
          else path.open(encoding="utf8", newline="")) as stream:
        return list(csv.DictReader(stream))


def write(path, rows):
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=rows[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    data = buffer.getvalue().encode()
    if path.suffix == ".gz":
        data = gzip.compress(data, mtime=0)
    path.write_bytes(data)


def region_source(origin, cols):
    keys = ("panel", "region", "observation", "text_region", "reader_message", "counterreading")
    for row in read(STUDY / origin):
        result = {k: row[c] if c else "" for k, c in zip(keys, cols, strict=True)}
        yield {**result, "yale_url": row["yale_url"], "pdf_page": row["pdf_page"], "origin": origin}


def build(out):
    folios = {r["folio"]: r for r in read(INDEX / "folios.csv") if r["edition"] == "ZL"}
    scans = defaultdict(list)
    for s in read(INDEX / "folio-scans.csv"):
        scans[s["folio"]].append(s)
    regions = defaultdict(list)
    sources = {
        "botany/panels.csv": ("folio", "scan_region", "visible_features", "text_layout", "proposed_reading", "alternative_or_limit"),
        "baths-text/panels.csv": ("folio", "region", "observation", None, "reader_function", "alternative"),
        "wheels/register.csv": ("panel", "region", "observation", "text_region", "reader_message", "counterreading"),
    }
    for origin, cols in sources.items():
        for r in region_source(origin, cols):
            f = r["panel"]
            if not any(r["pdf_page"] == s["pdf_page"] and r["yale_url"] == s["yale_url"] for s in scans[f]):
                raise ValueError(f"Image location disagrees with scan register: {f} {r['pdf_page']}")
            regions[f].append(dict(panel=f, section=folios[f]["section"], **{k: v for k, v in r.items() if k != "panel"}))
    if set(regions) != set(folios):
        raise ValueError(f"Missing or extra interpreted panels: {set(folios) ^ set(regions)}")
    ordered = sorted(folios, key=lambda f: int(folios[f]["panel_order"]))
    flattened = [r for f in ordered for r in regions[f]]
    loci_by_panel = defaultdict(list)
    placements = []
    for r in read(INDEX / "loci.csv.gz"):
        f = r["folio"]
        p = PLACEMENTS.get(r["kind"]) or PLACEMENTS[r["register"]]
        placements.append(dict(edition=r["edition"], panel=f, section=folios[f]["section"], locus=r["locus"],
                               kind=r["kind"], locator=r["locator"], source_line=r["source_line"],
                               raw=r["raw"], placement_guide=p, yale_url=regions[f][0]["yale_url"]))
        loci_by_panel[r["edition"], f].append(r)
    panels = []
    for f in ordered:
        zl = loci_by_panel["ZL", f]
        it = loci_by_panel["IT", f]
        primary = regions[f][0]
        panels.append(dict(panel=f, section=folios[f]["section"], quire=folios[f]["quire"],
                           pdf_pages="|".join(s["pdf_page"] for s in scans[f]), region_entries=len(regions[f]),
                           zl_loci=len(zl), it_loci=len(it), zl_first=zl[0]["locus"] if zl else "",
                           zl_last=zl[-1]["locus"] if zl else "", primary_message=primary["reader_message"],
                           yale_url=primary["yale_url"]))
    physical = read(STUDY / "baths-text/physical-matter.csv")
    by_scan = defaultdict(list)
    for f in ordered:
        for s in scans[f]:
            by_scan[s["pdf_page"]].append(f)
    exterior = {r["pdf_page"]: r for r in physical}
    scan_guide = []
    for s in read(ROOT / "inputs/facsimile/scan-register.csv"):
        page = s["pdf_page"]
        panels_here = by_scan.get(page, [])
        if bool(panels_here) == (page in exterior):
            raise ValueError(f"Expected manuscript or physical matter on scan {page}")
        scan_guide.append(dict(pdf_page=page, surface=s["folio_or_panels"], interpreted_panels="|".join(panels_here),
                               observation=s["visual_observation"] if panels_here else exterior[page]["observation"],
                               physical_function=exterior[page]["reader_function"] if page in exterior else "",
                               yale_url=s["yale_image_record"]))
    out.mkdir(parents=True, exist_ok=True)
    for name, rows in (("regions.csv", flattened), ("panels.csv", panels), ("loci.csv.gz", placements), ("scans.csv", scan_guide)):
        write(out / name, rows)
    print(f"{len(panels)} panels, {len(flattened)} spatial entries, {len(scan_guide)} scans, "
          f"{dict(Counter(r['edition'] for r in placements))} indexed loci")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE)
    build(parser.parse_args().output)
