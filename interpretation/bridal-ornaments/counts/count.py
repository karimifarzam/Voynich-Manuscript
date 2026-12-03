"""Audit the fixed group counts against 24 on bathing faces and neighboring wheels."""

import argparse
import csv
import itertools
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "text-analysis"))
from boundaries import ivtff


def read(path):
    with path.open(newline="") as source:
        return list(csv.DictReader(source))


def write(path, rows):
    with path.open("w", newline="") as dest:
        writer = csv.DictWriter(dest, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)


def run(out):
    out.mkdir(parents=True, exist_ok=True)
    figures = read(ROOT / "folios/baths-text/dimperio/figure-13.csv")
    figure_by_face = {r["folio"]: r for r in figures}
    source_faces = {
        r["folio"]
        for r in read(ROOT / "interpretation/feminine/pools/observations.csv")
    }
    assert set(figure_by_face) == source_faces
    transcript = {k: {p.name: p for p in ivtff.load(k)} for k in ivtff.EDITIONS}
    baths = []
    for folio in sorted([f"f{n}{side}" for n in range(75, 85) for side in ("r", "v")]):
        row = figure_by_face.get(folio)
        labels = []
        for pages in transcript.values():
            page = pages[folio]
            assert page.quire == "M"
            labels.append(sum(l.kind == "Ln" for l in page.loci))
        assert len(set(labels)) == 1
        baths.append(
            dict(
                folio=folio,
                illustrated=int(row is not None),
                human_figures=int(row["all_figures"]) if row else "",
                figure_label_loci=labels[0],
                published_grouping=row["reported_grouping"] if row else "text face",
            )
        )
    # Only explicit pool/tub compartments in her published caption, including one
    # all-occupant tub and the explicitly specified group amid scattered figures.
    pools = {
        "f75r": (8, 6),
        "f75v": (10, 19),
        "f78r": (7, 8),
        "f78v": (9,),
        "f81r": (7, 6),
        "f81v": (16,),
        "f82r": (11,),
        "f84r": (12, 10, 11),
        "f84v": (7, 8),
    }
    entries = []
    for f, sizes in pools.items():
        face = figure_by_face[f]
        assert sum(sizes) + (4 if f == "f82r" else 0) == int(face["all_figures"])
        for n, occupancy in enumerate(sizes, 1):
            entries.append(
                dict(
                    folio=f,
                    basin_from_top=n,
                    human_figures=occupancy,
                    published_grouping=face["reported_grouping"],
                )
            )
    band_data = read(ROOT / "interpretation/sefer-ha-razim/text/groups.csv")
    bands = []
    panel_counts = Counter()
    for (f, b), match in itertools.groupby(
        sorted(band_data, key=lambda r: (r["face"], r["band"])),
        key=lambda r: (r["face"], r["band"]),
    ):
        positions = {int(r["figure_positions"]) for r in match}
        assert len(positions) == 1
        n = positions.pop()
        panel_counts[f] += n
        bands.append(dict(folio=f, band=b, figure_positions=n))
    wheels = bands + [
        dict(folio=f, band="whole panel", figure_positions=n)
        for f, n in panel_counts.items()
    ]
    points = read(HERE / "f68r2-points.csv")
    fields = []
    for edition, pages in transcript.items():
        for f in ("f68r1", "f68r2", "f68r3"):
            loci = [l for l in pages[f].loci if l.kind == "Ls"]
            fields.append(
                dict(
                    edition=edition,
                    folio=f,
                    star_label_loci=len(loci),
                    split_token_slots=sum(len(l.tokens) for l in loci),
                    addresses=" ".join(l.ident for l in loci),
                )
            )

    def summary(unit, items):
        series = [(key, int(value)) for key, value in items]
        nearest = min(abs(v - 24) for _, v in series)
        return dict(
            unit=unit,
            number_of_units=len(series),
            sum_of_counts=sum(v for _, v in series),
            min=min(v for _, v in series),
            max=max(v for _, v in series),
            exact_24=" ".join(k for k, v in series if v == 24),
            near_23_or_25=" ".join(k for k, v in series if abs(v - 24) == 1),
            closest=" ".join(f"{k}={v}" for k, v in series if abs(v - 24) == nearest),
        )

    aggregates = [
        summary(
            "human figures per illustrated bathing face",
            [(r["folio"], r["all_figures"]) for r in figures],
        ),
        summary(
            "occupants per explicitly inventoried pool",
            [
                (r["folio"] + "-" + str(r["basin_from_top"]), r["human_figures"])
                for r in entries
            ],
        ),
        summary(
            "Ln figure-label loci per illustrated bathing face",
            [(r["folio"], r["figure_label_loci"]) for r in baths if r["illustrated"]],
        ),
        summary(
            "figure positions per zodiac ring or top row",
            [(r["folio"] + "-" + r["band"], r["figure_positions"]) for r in bands],
        ),
        summary("figure positions per whole zodiac panel", panel_counts.items()),
        summary(
            "Ls star-label loci per f68 recto panel (both editions agree)",
            [
                (r["folio"], r["star_label_loci"])
                for r in fields
                if r["edition"] == "IT"
            ],
        ),
    ]
    zones = Counter(r["zone"] for r in points)
    near = Counter(r["zone"] for r in points if int(r["nearby_inscription"]))
    assert zones == {
        "left border": 11,
        "right border": 12,
        "interior": 36,
    } and near == {"interior": 24}
    image = [
        dict(
            zone=name,
            star_motifs=z,
            with_nearby_inscription=n,
            without_nearby_inscription=z - n,
        )
        for name, z, n in (
            (zone, zones[zone], near[zone])
            for zone in ("left border", "right border", "interior")
        )
    ]
    image.append(
        dict(
            zone="whole field",
            star_motifs=len(points),
            with_nearby_inscription=sum(near.values()),
            without_nearby_inscription=len(points) - sum(near.values()),
        )
    )
    for name, rows in (
        ("summary", aggregates),
        ("bathing-faces", baths),
        ("bathing-pools", entries),
        ("zodiac-figures", wheels),
        ("f68r-labels", fields),
        ("f68r2-image", image),
    ):
        write(out / (name + ".csv"), rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE)
    run(parser.parse_args().output)
