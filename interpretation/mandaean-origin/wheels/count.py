"""Compare the ordinary Mandaean month with each surviving Voynich sign."""
import argparse
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDIES = HERE.parents[1]


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE)
    out = parser.parse_args().output
    bands = read_csv(STUDIES / "bridal-ornaments/counts/zodiac-figures.csv")
    groups = read_csv(STUDIES.parent / "folios/zodiac-sequence/results.csv")
    out.mkdir(parents=True, exist_ok=True)
    with (out / "calendar.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["sign", "panels", "people", "people_above_main_rings_included",
                         "ordinary_days", "people_minus_ordinary_days"])
        for group in groups:
            if group["mode"] != "distinct-group":
                continue
            panels = group["masked_panels"].split("+")
            selected = [row for row in bands if row["folio"] in panels]
            whole = [row for row in selected if row["band"] == "whole panel"]
            if sorted(row["folio"] for row in whole) != sorted(panels):
                raise ValueError(f"Unexpected panel coverage for {panels}")
            total = sum(int(row["figure_positions"]) for row in whole)
            top = sum(int(row["figure_positions"]) for row in selected if row["band"] == "top")
            writer.writerow([group["reference_path"], "+".join(panels), total, top, 30, total - 30])


if __name__ == "__main__":
    main()
