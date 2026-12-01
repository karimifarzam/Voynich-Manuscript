"""Extract the Brescia edition’s ten nodes, seventeen channel endpoints and tabular labels."""

import argparse
import csv
import itertools
import json
import math
from pathlib import Path
import urllib.request
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
SOURCE = (
    "https://ilanot.info/en/shapesjson2/"
    "?id=https%3A%2F%2Filanot.org%2Fresource%2Fitem%2Fdiagram_00326"
)


def write(path, columns, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(columns)
        writer.writerows(rows)


def extract(data, out):
    out.mkdir(parents=True, exist_ok=True)
    (surface,) = json.loads(data)
    features = surface["text"]
    nodes = {}
    for key, item in features.items():
        if item["zoneName"].isdecimal():
            shape = ET.fromstring(surface["svg"][key])
            nodes[int(item["zoneName"])] = (
                item["feature"],
                (int(shape.get("cx")), int(shape.get("cy"))),
            )
    write(
        out / "medallions.csv",
        ["zone", "name", "image_x", "image_y"],
        ((n, name, *point) for n, (name, point) in sorted(nodes.items())),
    )

    edges = []
    for key, item in features.items():
        if item["feature"] != "Channel":
            continue
        shape = ET.fromstring(surface["svg"][key])
        vertices = [
            tuple(map(int, xy.split(","))) for xy in shape.get("points").split()
        ]
        # The annotation traces a narrow strip. Its maximally separated vertices
        # approximate two ends. Each end meets one medallion in the manuscript.
        ends = max(itertools.combinations(vertices, 2), key=lambda pts: math.dist(*pts))
        a, b = sorted(min(nodes, key=lambda n: math.dist(nodes[n][1], p)) for p in ends)
        edges.append((int(item["zoneName"].split(".")[1]), a, b))
    write(
        out / "channels.csv",
        ["zone", "node_a", "node_b"],
        ((f"11.{i}", a, b) for i, a, b in sorted(edges)),
    )
    region = next(x for x in features.values() if x["zoneName"] == "6.7")
    tei = ET.fromstring(region["text"])
    rows = [list(row) for row in tei.iter() if row.tag.rsplit("}", 1)[-1] == "row"]
    series = ("divine_name", "tribe", "month", "zodiac")
    write(
        out / "wheel-rows.csv",
        ["row", "series", "position", "hebrew"],
        (
            (n, name, pos, cell.text)
            for n, (name, row) in enumerate(zip(series, rows, strict=True), 1)
            for pos, cell in enumerate(row, 1)
        ),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--source",
        type=Path,
        help="Read the official source JSON from an existing file",
    )
    p.add_argument("--output", type=Path, default=HERE)
    args = p.parse_args()
    if args.source:
        raw = args.source.read_bytes()
    else:
        with urllib.request.urlopen(SOURCE, timeout=30) as response:
            raw = response.read()
    extract(raw, args.output)
