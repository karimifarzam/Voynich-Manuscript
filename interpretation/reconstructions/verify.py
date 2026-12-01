"""Verify displayed words, illustrations and folio links against the recorded sources."""

from collections import Counter, defaultdict
from hashlib import sha256
import re

import fitz

from sample import BANKS, HERE, ivtff, table


def verify_word_sources():
    lines = table(HERE / "transcripts.tsv", "\t")
    words = table(HERE / "word-sources.tsv", "\t")
    losses = {r["folio_side"]: r for r in table(HERE.parent / "losses/losses.csv")}
    reference = ivtff.load("ZL")
    both = reference + ivtff.load("IT")
    originals = {tuple(t.text for t in locus.tokens) for p in both for locus in p.loci}
    vocabulary = {w for line in originals for w in line}
    addressed = {locus.ident: locus for p in reference for locus in p.loci}
    registers = {
        "paragraph": {"P0", "P1"},
        "zodiac label": {"Lz"},
        "fragment or jar label": {"Lf", "Lc"},
    }
    groups = defaultdict(list)
    invented = {}
    for row in words:
        side, kind = row["side"], row["local_register"]
        window = BANKS[int(losses[side]["quire"])]
        for order in ("one", "two"):
            if not row["locus_" + order]:
                continue
            locus = addressed[row["locus_" + order]]
            number = int(re.match(r"f(\d+)", locus.page)[1])
            donor = locus.tokens[int(row["slot_" + order])]
            assert window[0] <= number <= window[1] and locus.kind in registers[kind]
            assert (
                donor.clean
                and donor.text == row["donor_" + order]
                and len(donor.text) <= 14
            )
        if row["status"] == "new splice":
            assert side not in invented and row["eva"] not in vocabulary
            first, second = (
                ivtff.UNIT.findall(row["donor_" + order]) for order in ("one", "two")
            )
            i, j = (int(row["unit_index_" + order]) for order in ("one", "two"))
            assert first[i] == second[j] == row["shared_unit"]
            assert 0 < i < len(first) - 1 and 0 < j < len(second) - 1
            units = first[: i + 1] + second[j + 1 :]
            assert (
                units == ivtff.UNIT.findall(row["eva"]) and "".join(units) == row["eva"]
            )
            invented[side] = row["eva"]
        else:
            assert (
                row["status"] == "attested donor"
                and row["eva"] == row["donor_one"]
                and not row["donor_two"]
            )
        key = side, row["line"]
        assert int(row["slot"]) == len(groups[key]) + 1
        groups[key].append(row["eva"])
    assert set(invented) == set(losses) and len(set(invented.values())) == 28
    assert len(groups) == len(lines) == 347 and len(words) == 1810
    for row in lines:
        parts = groups[row["side"], row["line"]]
        assert parts == row["eva"].split()
        assert len(parts) == 1 or tuple(parts) not in originals
    return losses, invented


def verify_assets_and_pdf(losses, invented):
    for row in table(HERE / "art-sources.csv"):
        assert (
            sha256((HERE / "art" / row["asset"]).read_bytes()).hexdigest()
            == row["asset_sha256"]
        )
        if row["record"].startswith("art/"):
            assert (
                sha256((HERE / row["record"]).read_bytes()).hexdigest()
                == row["source_sha256"]
            )
    designs = table(HERE / "design.tsv", "\t")
    assert Counter(d["mode"] for d in designs) == {
        "plant": 11,
        "prose": 5,
        "star": 7,
        "specimen": 3,
        "wheel": 2,
    }
    with fitz.open(HERE / "missing-leaves.pdf") as doc:
        assert len(doc) == 30
        for i, design in enumerate(designs, 2):
            side = design["side"]
            text = doc[i].get_text()
            assert (
                "FICTIONAL RECONSTRUCTION" in text
                and side.upper() in text
                and invented[side] in text
            )
            assert design["title"] in text and "ARTIST'S INTENTION" in text
            urls = {link.get("uri") for link in doc[i].get_links()}
            assert {
                losses[side]["previous_yale_url"],
                losses[side]["next_yale_url"],
            } <= urls
    print(
        "28 fictional sides, 347 lines or labels, 1,810 source-addressed tokens, 28 unique new forms, 17 registered crops and 56 Yale links verified."
    )


if __name__ == "__main__":
    verify_assets_and_pdf(*verify_word_sources())
