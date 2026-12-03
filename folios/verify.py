"""Independently audit the surviving manuscript reader and its conjectural missing sides offline.

Run python folios/verify.py. Add --pdf to check both navigable PDFs (PyMuPDF)
and --rebuild to regenerate the machine-derived interpretation tables in a temporary directory.
Use --docs-only to check local Markdown links across the repository with the standard library.
"""
import argparse
import csv
import gzip
import hashlib
import os
import re
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
STUDY = ROOT / "folios"
TESTS = ROOT / "interpretation"
INDEX = ROOT / "text-analysis/lexicon/index-data"
EDITIONS = {
    "IT": ("IT2a-n.txt", "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5", 225, 5214),
    "ZL": ("ZL3b-n.txt", "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc", 227, 5385),
}
LOST = [f"f{n}{s}" for n in (12, 59, 60, 61, 62, 63, 64, 74, 91, 92, 97, 98, 109, 110) for s in "rv"]
LAYERS = {"grouped": 31, "extended code": 90, "explicit ligature": 107,
          "modifier": 1, "unreadable": 1, "literal other": 1}
REGIONS = {
    "botany/panels.csv": ("folio", "scan_region", "visible_features", "text_layout", "proposed_reading", "alternative_or_limit"),
    "baths-text/panels.csv": ("folio", "region", "observation", None, "reader_function", "alternative"),
    "wheels/register.csv": ("panel", "region", "observation", "text_region", "reader_message", "counterreading"),
}


class AuditError(Exception):
    pass


def require(condition, message):
    if not condition:
        raise AuditError(message)


def rows(path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8-sig", newline="") as handle:
        yield from csv.DictReader(handle, delimiter="\t" if path.suffix == ".tsv" else ",")


def web(url):
    parsed = urlsplit(url)
    return parsed.scheme in ("https", "http") and bool(parsed.netloc)


def read_sources():
    headers, loci = {}, {}
    for ed, (filename, digest, panel_total, locus_total) in EDITIONS.items():
        data = (ROOT / "inputs/transcriptions" / filename).read_bytes()
        require(hashlib.sha256(data).hexdigest() == digest, f"{ed} source digest")
        panels, exclusions = [], []
        for line_no, line in enumerate(data.decode("utf-8-sig").splitlines(), 1):
            header = re.match(r"^<(f\w+)>", line)
            if header:
                panels.append(header[1])
            elif line.startswith("<f"):
                match = re.fullmatch(r"<(f\w+)\.(\d+),(.)([A-Z][a-z0-9])>\s*(.*)", line)
                require(match, f"{ed} unexpected source marker on line {line_no}")
                panel, n, locator, kind, raw = match.groups()
                locus = panel + "." + n
                if locator == "!":
                    exclusions.append(locus)
                    continue
                require(panels and panel == panels[-1] and (ed, locus) not in loci, f"{ed} misplaced/duplicate {locus}")
                loci[ed, locus] = (panel, kind, locator, str(line_no), raw)
        require(exclusions == (["f89v2.26"] if ed == "IT" else []), f"{ed} deletion markers")
        require(len(panels) == len(set(panels)) == panel_total, f"{ed} panel count")
        require(sum(e == ed for e, _ in loci) == locus_total, f"{ed} locus count")
        headers[ed] = panels
    return headers, loci


def scan_coverage(headers, loci):
    source = list(rows(ROOT / "inputs/facsimile/scan-register.csv"))
    guide = list(rows(STUDY / "reader/scans.csv"))
    require(len(source) == len(guide) == 209, "scan register length")
    image = {r["pdf_page"]: r["yale_image_record"] for r in source}
    require(len(set(image.values())) == 209 and all(web(url) for url in image.values()), "duplicate or malformed scan URLs")
    panels = defaultdict(list)
    by_scan = defaultdict(list)
    for r in rows(INDEX / "folio-scans.csv"):
        panel, page = r["folio"], r["pdf_page"]
        require(image[page] == r["yale_url"] and page not in panels[panel], f"physical scan link for {panel}")
        panels[panel].append(page)
        by_scan[page].append(panel)
    require(set(panels) == set(headers["ZL"]), "folio-to-scan coverage")
    for i, (r, g) in enumerate(zip(source, guide), 1):
        page = str(i)
        require(r["pdf_page"] == g["pdf_page"] == page and r["folio_or_panels"] == g["surface"] and
                g["yale_url"] == image[page] and g["observation"], f"reader/scans.csv scan {page}")
        listed = g["interpreted_panels"].split("|") if g["interpreted_panels"] else []
        require(Counter(listed) == Counter(by_scan[page]) and bool(listed) != bool(g["physical_function"]),
                f"panel or exterior coverage on scan {page}")

    outputs = list(rows(STUDY / "reader/regions.csv"))
    fields = ("panel", "region", "observation", "text_region", "reader_message", "counterreading")
    observed = Counter((r["origin"], *(r[k] for k in fields), r["pdf_page"], r["yale_url"]) for r in outputs)
    expected = Counter()
    for name, columns in REGIONS.items():
        for r in rows(STUDY / name):
            values = tuple(r[k] if k else "" for k in columns)
            require(all(values[i] for i in (0, 1, 2, 4, 5)) and web(r["folio_reference"]), f"{name} evidence {values[:2]}")
            require(r["pdf_page"] in panels[values[0]] and image[r["pdf_page"]] == r["yale_url"], f"{name} photo for {values[:2]}")
            expected[(name, *values, r["pdf_page"], r["yale_url"])] += 1
    require(observed == expected, "region content, sources or multiplicity differ from sectional registers")
    counts = Counter(r["panel"] for r in outputs)
    per_panel = defaultdict(list)
    for (ed, loc), (panel, *_) in loci.items():
        per_panel[ed, panel].append(loc)
    panel_guide = list(rows(STUDY / "reader/panels.csv"))
    require([r["panel"] for r in panel_guide] == headers["ZL"], "panel register coverage/order")
    for r in panel_guide:
        p = r["panel"]
        z, it = per_panel["ZL", p], per_panel["IT", p]
        require(int(r["region_entries"]) == counts[p] > 0 and int(r["zl_loci"]) == len(z) and
                int(r["it_loci"]) == len(it) and r["zl_first"] == next(iter(z), "") and
                r["zl_last"] == (z[-1] if z else "") and r["pdf_pages"].split("|") == panels[p] and
                r["yale_url"] in {image[v] for v in panels[p]} and r["primary_message"], f"reader/panels.csv {p}")
    for r in rows(STUDY / "motifs/motifs.csv"):
        for folio_col, url_col in (("folio", "image_url"), ("second_folio", "second_image_url")):
            p = r[folio_col]
            zoom = urlsplit(r[url_col])
            zoom_panels = zoom.fragment.split("/")[0].split("_")
            exact_zoom = zoom.netloc == "www.jasondavies.com" and zoom.path == "/voynich/" and p in zoom_panels
            require((not p and not r[url_col]) or (p in panels and (exact_zoom or r[url_col] in {image[v] for v in panels[p]})),
                    f"motif {r['id']} source at {p}")
        require(web(r["folio_guide_url"]), f"motif {r['id']} folio guide")
    return {p: {image[n] for n in nums} for p, nums in panels.items()}, image, len(outputs)


def passages(loci, photos):
    locus_rows = list(rows(STUDY / "reader/loci.csv.gz"))
    keys = list(loci)
    require([(r["edition"], r["locus"]) for r in locus_rows] == keys, "reader/loci.csv.gz source order or coverage")
    for key, r in zip(keys, locus_rows):
        require(tuple(r[k] for k in ("panel", "kind", "locator", "source_line", "raw")) == loci[key] and
                r["placement_guide"] and r["yale_url"] in photos[r["panel"]], f"reader locus {key}")
    slots = defaultdict(list)
    positions = Counter()
    position_in_source = {key: i for i, key in enumerate(keys)}
    previous_locus = -1
    for r in rows(INDEX / "occurrences.csv.gz"):
        ed, loc = key = r["edition"], r["locus"]
        require(key in loci and loci[key][0] == r["folio"] and position_in_source[key] >= previous_locus and
                int(r["slot"]) == len(slots[key]) and int(r["edition_position"]) == positions[ed] and
                r["clean"] in ("0", "1"), f"lexicon occurrence address {key} slot {r['slot']}")
        previous_locus = position_in_source[key]
        slots[key].append((r["word"], r["clean"] == "1"))
        positions[ed] += 1
    require(sum(positions.values()) == 76944, "source occurrence count")
    cursor = slot_total = blocks = 0
    previous_blocks = Counter()
    for r in rows(STUDY / "reader/passages.csv.gz"):
        ed, p = r["edition"], r["panel"]
        group = keys[cursor:cursor + int(r["loci"])]
        previous_blocks[ed, p] += 1
        require(group and len(group) == int(r["loci"]) and all(k[0] == ed and loci[k][0] == p for k in group)
                and (group[0][1], group[-1][1]) == (r["first_locus"], r["last_locus"])
                and previous_blocks[ed, p] == int(r["block"]) and r["page_role"], f"passage limits at {ed} {r['first_locus']}")
        contents = [token for key in group for token in slots[key]]
        clean = [word for word, keep in contents if keep]
        repeated = " | ".join(f"{w} ×{n}" for w, n in Counter(clean).most_common() if n > 1)
        require(int(r["token_slots"]) == len(contents) and int(r["clean_tokens"]) == len(clean) and
                (r["clean_first"], r["clean_last"]) == ((clean[0], clean[-1]) if clean else ("", "")) and
                r["repeated_clean_spellings"] == repeated, f"passage tokens at {ed} {r['first_locus']}")
        slot_total += len(contents)
        cursor += len(group)
        blocks += 1
    require(cursor == len(keys) and slot_total == sum(positions.values()), "passage coverage of source loci or slots")
    return slots, blocks, slot_total


def signs(loci, photos, image):
    catalog = list(rows(STUDY / "signs/sign-catalog.csv"))
    require(Counter(r["layer"] for r in catalog) == LAYERS and
            len({(r["layer"], r["sign"]) for r in catalog}) == 231, "sign inventory by role")
    for r in catalog:
        layer, sign = r["layer"], r["sign"]
        patterns = {"extended code": r"@\d+;", "explicit ligature": r"\{.+\}", "modifier": "'", "unreadable": r"\?", "literal other": "I"}
        require((layer == "grouped" or re.fullmatch(patterns[layer], sign)) and r["structural_interpretation"] and
                r["value_status"], f"sign role for {sign}")
        for ed in EDITIONS:
            example, url = r[ed + "_example_locus"], r[ed + "_yale"]
            if example:
                require((ed, example) in loci and url in photos[loci[ed, example][0]], f"{ed} cited sign example {example} {sign}")
            elif url:
                require(int(r[ed + "_file_comment_mention"]) > 0 and url in image.values(), f"{ed} unlocated sign link {sign}")


def missing(slots, photos):
    loss = {r["folio_side"]: r for r in rows(STUDY / "losses/losses.csv")}
    require([r["folio_side"] for r in rows(STUDY / "losses/losses.csv")] == LOST, "numbered lost sides in folio order")
    for side, r in loss.items():
        require(r["folio"] + r["side"] == side and web(r["source_url"]), f"loss register {side}")
        for direction in ("previous", "next"):
            require(r[direction + "_yale_url"] in photos[r[direction + "_surviving_anchor"]], f"{side} {direction} anchor")
    require([r["folio_side"] for r in rows(STUDY / "calibration/gap-predictions.csv")] == LOST, "numbered gap predictions")
    designs = list(rows(STUDY / "reconstructions/design.tsv"))
    require([r["side"] for r in designs] == LOST, "fictional reconstruction coverage/order")
    groups, new = defaultdict(list), {}
    observed_words = {word for tokens in slots.values() for word, _ in tokens}
    for r in rows(STUDY / "reconstructions/word-sources.tsv"):
        side, word = r["side"], r["eva"]
        key = side, r["line"]
        require(side in loss and int(r["slot"]) == len(groups[key]) + 1, f"sample line/slot {key}")
        groups[key].append(word)
        for suffix in ("one", "two"):
            if suffix == "two" and r["status"] == "attested donor":
                require(not r["donor_two"] and not r["locus_two"] and word == r["donor_one"], f"attested sample {key}")
                continue
            loc, pos = r["locus_" + suffix], int(r["slot_" + suffix])
            require(0 <= pos < len(slots["ZL", loc]) and slots["ZL", loc][pos] == (r["donor_" + suffix], True), f"sample donor {loc}:{pos}")
        if r["status"] == "new splice":
            require(side not in new and word not in observed_words, f"unattested splice {side} {word}")
            new[side] = word
        else:
            require(r["status"] == "attested donor", f"unknown sample origin {key}")
    transcripts = list(rows(STUDY / "reconstructions/transcripts.tsv"))
    require([(r["side"], r["line"]) for r in transcripts] == list(groups) and list(new) == LOST and
            len(set(new.values())) == 28, "sample records and new spellings per side")
    for r in transcripts:
        require(r["eva"].split() == groups[r["side"], r["line"]], f"sample transcript {r['side']} line {r['line']}")
    return loss, designs, new


def source_tables():
    guides = {
        "comparisons/comparanda.csv": ("reference", "additional_reference"),
        "baths-text/comparisons.csv": ("url",),
        "signs/comparisons.csv": ("visual_source",),
    }
    for filename, columns in guides.items():
        records = list(rows(STUDY / filename))
        require(records, f"empty source table {filename}")
        for i, r in enumerate(records, 2):
            require(all(web(r[key]) for key in columns), f"invalid comparative witness URL in {filename}:{i}")
    base = STUDY / "reconstructions"
    for r in rows(base / "art-sources.csv"):
        asset = base / "art" / r["asset"]
        require(hashlib.sha256(asset.read_bytes()).hexdigest() == r["asset_sha256"] and r["rights_or_origin"],
                f"art attribution or image hash for {r['asset']}")
        if web(r["record"]):
            require(web(r["image_url"]), f"external art source for {r['asset']}")
        else:
            require(hashlib.sha256((base / r["record"]).read_bytes()).hexdigest() == r["source_sha256"],
                    f"art source hash for {r['asset']}")


def markdown_files(scope):
    """Check working files, including new documentation and files extracted from source archives."""
    excluded = {".git", ".venv", ".ruff_cache", ".pytest_cache", ".mypy_cache", "__pycache__",
                "build", "replay", "node_modules", "venv"}
    for folder, dirs, files in os.walk(scope):
        if "pyvenv.cfg" in files:
            dirs.clear()
            continue
        dirs[:] = sorted(d for d in dirs if d not in excluded)
        for name in sorted(files):
            if name.lower().endswith(".md"):
                yield Path(folder) / name


def markdown_lines(md):
    fence = None
    for n, line in enumerate(md.read_text(encoding="utf-8").splitlines(), 1):
        marker = re.match(r"^\s*(`{3,}|~{3,})(.*)$", line)
        if fence:
            if marker and marker[1].startswith(fence) and not marker[2].strip():
                fence = None
        elif marker:
            fence = marker[1]
        else:
            yield n, line


def markdown_links(scope=STUDY):
    """Accept ordinary inline and reference-definition destinations, including local image assets."""
    inline = re.compile(r"\]\(\s*(?:<([^>]+)>|((?:\\.|[^()\s]|\([^()\s]*\))+))")
    definition = re.compile(r"^\s*\[[^\]]+\]:\s*(?:<([^>]+)>|(\S+))")
    origins = defaultdict(list)
    local_links = 0
    anchors_cache = {}
    for md in markdown_files(scope):
        for n, line in markdown_lines(md):
            line = re.sub(r"(`+)(.+?)\1", " ", line)
            for pattern in (inline, definition):
                for match in pattern.finditer(line):
                    ref = urlsplit(match[1] or match[2])
                    if ref.scheme or ref.netloc:
                        continue
                    local_links += 1
                    path = unquote(ref.path)
                    base = ROOT if path.startswith("/") else md.parent
                    target = (base / path.lstrip("/")).resolve() if path else md
                    if not target.exists():
                        origins[str(target)].append(f"{md.relative_to(ROOT)}:{n}")
                        continue
                    if ref.fragment and target.is_dir():
                        target = target / "README.md"
                        if not target.is_file():
                            origins[f"{target}#{ref.fragment}"].append(f"{md.relative_to(ROOT)}:{n}")
                            continue
                    if ref.fragment and target.suffix.lower() == ".md":
                        if target not in anchors_cache:
                            anchors_cache[target] = markdown_anchors(target)
                        if unquote(ref.fragment) not in anchors_cache[target]:
                            origins[f"{target}#{ref.fragment}"].append(f"{md.relative_to(ROOT)}:{n}")
    if origins:
        raise AuditError("local markdown destinations: " + ", ".join(f"{name} from {locs[0]}" for name, locs in origins.items()))
    return local_links


def markdown_anchors(path):
    text = "\n".join(line for _, line in markdown_lines(path))
    results = set(re.findall(r'<(?:a|span)\s+(?:name|id)=["\']([^"\']+)', text))
    seen = Counter()
    for heading in re.findall(r"^#{1,6}\s+(.+?)\s*#*\s*$", text, re.M):
        heading = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", heading)
        base = re.sub(r"[^\w -]", "", heading.lower()).replace(" ", "-")
        results.add(f"{base}-{seen[base]}" if seen[base] else base)
        seen[base] += 1
    return results


def pdf_labels(loss, designs, invented, image):
    try:
        import pymupdf
    except ImportError as exc:
        raise AuditError("--pdf requires PyMuPDF; core checks use the standard library") from exc
    with pymupdf.open(STUDY / "reconstructions/missing-leaves.pdf") as doc:
        require(len(doc) == len(designs) + 2, "reconstruction PDF page count")
        for i, design in enumerate(designs, 2):
            side = design["side"]
            page = doc[i]
            text = page.get_text()
            require(all(label in text for label in (side.upper(), "FICTIONAL RECONSTRUCTION", "ARTIST'S INTENTION",
                                                    design["title"], invented[side])), f"reconstruction PDF labels on {side}")
            urls = {link.get("uri") for link in page.get_links()}
            require({loss[side]["previous_yale_url"], loss[side]["next_yale_url"]} <= urls, f"reconstruction PDF source links on {side}")
    with pymupdf.open(STUDY / "reader-atlas.pdf") as doc:
        toc = doc.get_toc()
        urls = set()
        entry_count = 0
        for _, name, number in toc:
            page = doc[number - 1]
            text = page.get_text()
            if number == 1:
                require("A folio-by-folio reader" in text, "atlas title page")
                continue
            scan_numbers = re.findall(r"^(?:Facsimile )?p\.\s*(\d+)$", text, re.M)
            require(scan_numbers and all(n in image for n in scan_numbers), f"atlas scan label at bookmark {name}")
            uris = {link.get("uri") for link in page.get_links()}
            require({image[n] for n in scan_numbers} <= uris and len(page.get_images()) >= len(scan_numbers),
                    f"atlas scan image or link at bookmark {name}")
            entry_count += 1
            urls.update(uris)
        require(entry_count >= len(image) and set(image.values()) <= urls, "atlas bookmarks do not link all 209 scan photographs")


def home(rel):
    """The star-cluster generators live with the tests of proposals; the rest are in the folio reference."""
    return (TESTS if Path(rel).parts[0] == "pleiades" else STUDY) / rel


def artifact_bytes(path):
    data = path.read_bytes()
    return gzip.decompress(data) if path.suffix == ".gz" else data


def rebuild():
    """Run each generator in isolation; ignore gzip container metadata, compare the complete payload."""
    jobs = [
        ("pleiades/text/compare.py", "pleiades/text"),
        ("pleiades/geometry/compare.py", "pleiades/geometry"),
        ("reader/build.py", "reader"), ("reader/passages.py", "reader"),
        ("zodiac-sequence/check.py", "zodiac-sequence/results.csv"),
        ("signs/build.py", "signs"), ("calibration/check.py", "calibration"),
        ("baths-text/star-counts.py", "baths-text/star-counts.csv"), ("wheels/lunar_stations.py", "wheels/lunar-stations.csv"),
    ]
    with tempfile.TemporaryDirectory() as tmp:
        dest = Path(tmp)
        for script, arg in jobs:
            output = dest / arg
            output.parent.mkdir(parents=True, exist_ok=True)
            result = subprocess.run([sys.executable, "-B", str(home(script)), "--output", str(output)], cwd=ROOT,
                                    env={**os.environ, "PYTHONHASHSEED": "0", "PYTHONDONTWRITEBYTECODE": "1"},
                                    capture_output=True, text=True)
            require(result.returncode == 0, f"generator {script}: {(result.stderr or result.stdout).strip()}")
        files = sorted(p for p in dest.rglob("*") if p.is_file())
        expected = {
            "reader/panels.csv", "reader/regions.csv", "reader/loci.csv.gz", "reader/scans.csv", "reader/passages.csv.gz",
            "signs/sign-catalog.csv", "signs/editorial-notation.csv", "signs/CATALOG.md", "signs/marked-sites.csv.gz",
            "calibration/hidden-sides.csv", "calibration/results.csv", "calibration/gap-predictions.csv",
            "baths-text/star-counts.csv", "wheels/lunar-stations.csv", "zodiac-sequence/results.csv",
            "pleiades/geometry/pairwise.csv", "pleiades/geometry/results.csv",
            "pleiades/text/summary.csv", "pleiades/text/matches.csv", "pleiades/text/coverage.csv",
            "pleiades/text/order.csv", "pleiades/text/baseline.csv", "pleiades/text/substring.csv",
        }
        expected.update(f"reader/sections/{section}.md" for section in
                        ("astronomical", "biological", "cosmological", "herbal", "pharmaceutical", "stars", "text", "zodiac"))
        require({str(p.relative_to(dest)) for p in files} == expected, "regenerated artifact manifest")
        for path in files:
            rel = path.relative_to(dest)
            require(artifact_bytes(path) == artifact_bytes(home(rel)), f"rebuild differs: {rel}")
        return len(files)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--docs-only", action="store_true", help="check repository-wide local Markdown links, image paths and Markdown fragments offline")
    parser.add_argument("--pdf", action="store_true", help="read reconstruction labels and both PDFs' scan links with PyMuPDF")
    parser.add_argument("--rebuild", action="store_true", help="regenerate and compare produced tables and section guides in a temporary directory")
    args = parser.parse_args()
    if args.docs_only and (args.pdf or args.rebuild):
        parser.error("--docs-only runs separately from --pdf and --rebuild")
    try:
        if args.docs_only:
            links = markdown_links(ROOT)
            print(f"PASS | {links:,} repository-wide local Markdown link occurrences")
            return 0
        headers, loci = read_sources()
        photos, image, region_count = scan_coverage(headers, loci)
        slots, block_count, slot_count = passages(loci, photos)
        signs(loci, photos, image)
        loss, designs, new = missing(slots, photos)
        source_tables()
        links = markdown_links(STUDY) + markdown_links(TESTS)
        extras = []
        if args.pdf:
            pdf_labels(loss, designs, new, image)
            extras.append("atlas and reconstruction PDFs checked")
        if args.rebuild:
            extras.append(f"{rebuild()} artifacts rebuilt")
        suffix = " | " + " | ".join(extras) if extras else ""
        print(f"PASS | 209 scans | 227 ZL / 225 IT panels | {region_count} regions | {len(loci):,} loci | "
              f"{block_count:,} passages / {slot_count:,} occurrence slots | 28 missing-side samples | "
              f"231 sign entries | {links:,} local link occurrences{suffix}")
    except (AuditError, OSError, KeyError, ValueError, IndexError) as exc:
        print(f"FAIL | {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
