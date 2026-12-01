"""Compare scale-free centre separations with two fixed Pleiades sky templates."""
import argparse
import csv
import math
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
RADIUS_PX = 4


def rows(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write(out, name, records):
    with (out / name).open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=records[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


def angle(s):
    hours_or_degrees, minutes, seconds = map(float, s.split())
    return math.radians(abs(hours_or_degrees) + minutes / 60 + seconds / 3600) * (-1 if s.startswith("-") else 1)


def sky_vec(star):
    ra = 15 * angle(star["ra_j2000_hms"])
    dec = angle(star["dec_j2000_dms"])
    return (math.cos(ra)*math.cos(dec), math.sin(ra)*math.cos(dec), math.sin(dec))


def sky_degrees(a, b):
    return math.degrees(2 * math.asin(math.dist(a, b) / 2))


def build(out):
    drawing = {r["point"]: (float(r["x_px"]), float(r["y_px"])) for r in rows(HERE / "drawing.csv")}
    stars = rows(HERE / "stars.csv")
    sisters = [s for s in stars if s["name"] not in ("Atlas", "Pleione")]
    brightest = sorted(stars, key=lambda s: float(s["vmag"]))[:7]
    templates = [("manuscript", drawing, math.dist, "px")]
    for name, selection in (("seven sisters", sisters), ("brightest seven of nine", brightest)):
        templates.append((name, {s["name"]: sky_vec(s) for s in selection}, sky_degrees, "deg"))
    scores = []
    distances = []
    for name, points, metric, unit in templates:
        assert len(points) == 7
        pairs = sorted((metric(points[a], points[b]), a, b) for a, b in combinations(points, 2))
        low, high = pairs[0][0], pairs[-1][0]
        err = RADIUS_PX * 2
        scores.append(dict(template=name, closest="/".join(pairs[0][1:]), farthest="/".join(pairs[-1][1:]),
                           min_distance=f"{low:.6f}", max_distance=f"{high:.6f}", unit=unit,
                           min_over_max=f"{low/high:.6f}",
                           lower_bound=f"{max(0,low-err)/(high+err):.6f}" if unit == "px" else "",
                           upper_bound=f"{min(1,(low+err)/(high-err)):.6f}" if unit == "px" else ""))
        for rank, (d, a, b) in enumerate(pairs, 1):
            distances.append(dict(template=name, rank=rank, point_a=a, point_b=b,
                                  distance=f"{d:.6f}", unit=unit, fraction_of_diameter=f"{d/high:.6f}"))
    out.mkdir(exist_ok=True, parents=True)
    write(out, "results.csv", scores)
    write(out, "pairwise.csv", distances)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE)
    build(parser.parse_args().output)
