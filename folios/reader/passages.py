"""Map each edition's full text to locally checkable blocks, labels, radii, and rings."""
import argparse
from collections import Counter, defaultdict
from pathlib import Path

from build import HERE, INDEX, PLACEMENTS, read, write

TITLES = {"herbal": "Herbal plates", "astronomical": "Astronomical diagrams", "zodiac": "Zodiac",
          "biological": "Figures, pools and channels", "cosmological": "Cosmological diagrams",
          "pharmaceutical": "Ingredients and containers", "stars": "Starred passages", "text": "Text pages"}


def blocks(lines, tokens):
    current = []
    for line in lines:
        prose = line["register"] in ("paragraph", "other paragraph")
        key = line["edition"], line["locus"]
        start = any(t["para_start"] == "1" for t in tokens[key])
        if current and (start or not prose):
            yield current
            current = []
        if prose:
            current.append(line)
            if any(t["para_end"] == "1" for t in tokens[key]):
                yield current
                current = []
        else:
            yield [line]
    if current:
        yield current


def build(out):
    regions = defaultdict(list)
    for r in read(HERE / "regions.csv"):
        regions[r["panel"]].append(r)
    loci = defaultdict(list)
    for r in read(INDEX / "loci.csv.gz"):
        loci[r["edition"], r["folio"]].append(r)
    tokens = defaultdict(list)
    for r in read(INDEX / "occurrences.csv.gz"):
        tokens[r["edition"], r["locus"]].append(r)
    passages = []
    by_panel = defaultdict(list)
    for (edition, panel), lines in loci.items():
        for num, group in enumerate(blocks(lines, tokens), 1):
            first, last = group[0], group[-1]
            all_tokens = [t for line in group for t in tokens[edition, line["locus"]]]
            clean = [t["word"] for t in all_tokens if t["clean"] == "1"]
            counts = Counter(clean)
            repeated = [f"{w} ×{n}" for w, n in counts.most_common() if n >= 2]
            prose = first["register"] in ("paragraph", "other paragraph")
            marked = any(t["para_start"] == "1" for t in tokens[edition, first["locus"]])
            kind = ("marked prose block" if marked else "prose run") if prose else first["kind"]
            record = dict(edition=edition, panel=panel, block=num, type=kind, first_locus=first["locus"],
                          last_locus=last["locus"], loci=len(group), token_slots=len(all_tokens), clean_tokens=len(clean),
                          clean_first=clean[0] if clean else "", clean_last=clean[-1] if clean else "",
                          repeated_clean_spellings=" | ".join(repeated),
                          page_role=regions[panel][0]["reader_message"] if prose else PLACEMENTS.get(first["kind"]) or PLACEMENTS[first["register"]])
            passages.append(record)
            if edition == "ZL":
                by_panel[panel].append(record)
    out.mkdir(exist_ok=True, parents=True)
    write(out / "passages.csv.gz", passages)
    section_dir = out / "sections"
    section_dir.mkdir(exist_ok=True)
    for section, title in TITLES.items():
        panels = [p for p, rs in regions.items() if rs[0]["section"] == section]
        md = [f"# {title}", "", f"{len(panels)} panels in ZL transcription order. "
              "Each entry gives the photographed evidence, a proposed use and an alternative. "
              "The text index follows the ZL ordering. Paragraph divisions are editorial. "
              "In the index, bold numbers count token slots including uncertain readings. "
              "Repeated spellings use clean tokens with doubtful spaces split. A dash means no clean spelling repeats in that unit.",
              "", "[Full guide](../../../interpretation/README.md) · [Look up a spelling](../../../text-analysis/lexicon/README.md) · [Passage data for both editions](../passages.csv.gz)", "",
              " · ".join(f"[{p}](#{p.lower()})" for p in panels), ""]
        for p in panels:
            md.extend([f"## {p}", ""])
            for r in regions[p]:
                md += [f"**{r['region'].capitalize()}.** {r['observation']}", ""]
                if r["text_region"]:
                    md += [r["text_region"], ""]
                md += [f"*Proposed reading.* {r['reader_message']}", "",
                       f"*Other possibilities.* {r['counterreading']} "
                       f"[Yale image, facsimile scan {r['pdf_page']}]({r['yale_url']})", ""]
            if by_panel[p]:
                md += ["| ZL locus or span | Physical unit | Slots | First / last clean form | Most frequent repetitions within the unit |",
                       "|---|---|---:|---|---|"]
                for b in by_panel[p]:
                    span = b["first_locus"]
                    if span != b["last_locus"]:
                        span += "–" + b["last_locus"].rsplit(".", 1)[-1]
                    forms = " / ".join(f"`{b[k]}`" for k in ("clean_first","clean_last") if b[k]) or "—"
                    repeats = ", ".join(b["repeated_clean_spellings"].split(" | ")[:3]) or "—"
                    md += [f"| {span} | {b['type']} | **{b['token_slots']}** | {forms} | {repeats} |"]
                md.append("")
        (section_dir / f"{section}.md").write_text("\n".join(md).rstrip() + "\n", encoding="utf8")
    print(f"{len(passages)} passage records; {sum(r['loci'] for r in passages)} source loci accounted for.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE)
    build(parser.parse_args().output)
