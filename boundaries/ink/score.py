"""Summarize blind decisions and pixel measurements using the Python standard library."""
import argparse
import csv
import statistics
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
CLASSES = ("favoured", "avoided", "neutral")


def read(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def write(path, rows):
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def registration(landmarks, heights):
    output = []
    for row in landmarks:
        x = row["manual_x_at720"]
        y = row["manual_y_at64"]
        dx = dy = ""
        if x and y:
            measured_x = int(row["crop_x"]) + int(x)*int(row["crop_w"])/720
            measured_y = int(row["crop_y"]) + int(y)*int(row["crop_h"])/64
            scale = 1536/heights[row["folio"]]
            dx = round((float(row["model_native_x"]) - measured_x)*scale, 2)
            dy = round((float(row["model_native_y"]) - measured_y)*scale, 2)
        passes = row["review"] == "clear" and max(abs(dx), abs(dy)) <= 12
        output.append(dict(folio=row["folio"], line=row["line"], review=row["review"],
                           predicted_minus_manual_x_at1536=dx, predicted_minus_manual_y_at1536=dy,
                           clear_and_within_tolerance=int(passes)))
    return output


def same_interval(row, threshold):
    """A sensitivity run must have a blank column in common with the reviewed valley."""
    if not row["gap"+str(threshold)] or not row["gap24"]:
        return False
    left = max(int(row["ink_left"+str(threshold)]), int(row["ink_left24"]))
    right = min(int(row["ink_right"+str(threshold)]), int(row["ink_right24"]))
    return right-left > 1


def summarize(data, scope, group):
    rows = [row for row in data if row["edge_class"] == group]
    kept = [row for row in rows if row["status"] == "retained"]
    result = dict(scope=scope, edge_class=group, sampled=len(rows), retained=len(kept))
    for threshold in (16,24,32):
        vals = [int(row["gap"+str(threshold)])*1536/int(row["native_height"])
                for row in kept if same_interval(row, threshold)]
        result["same_interval_n"+str(threshold)] = len(vals)
        result["median_at1536_t"+str(threshold)] = statistics.median(vals) if vals else ""
    vals = [int(row["gap24"]) for row in kept]
    result["median_native_t24"] = statistics.median(vals) if vals else ""
    result["editorial_nonpositive_n"] = sum(int(row["box_gap"]) <= 0 for row in rows)
    result["editorial_nonpositive_separated_n"] = sum(int(row["box_gap"]) <= 0 for row in kept)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=HERE, help="directory containing measurements.csv")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    measurements = read(args.input/"measurements.csv")
    review = {r["blind_id"]:r for r in read(HERE/"blind-review.csv")}
    if len(review) != len(measurements) or len(review) != 111:
        raise ValueError("Incomplete panel")
    rows = [dict(row, **{"status":review[row["blind_id"]]["status"]}) for row in measurements]
    if any(r["status"] == "retained" and not r["gap24"] for r in rows):
        raise ValueError("A retained entry lacks a flanked primary gap")
    heights = {r["folio"]:int(r["native_height"]) for r in rows}
    checks = registration(read(HERE/"heldout-landmarks.csv"), heights)
    passes = Counter(r["folio"] for r in checks if r["clear_and_within_tolerance"])
    scopes = {"all": rows, "both_ordinal_checks_clear": [r for r in rows if passes[r["folio"]]==2]}
    for folio in sorted(heights):
        scopes[folio] = [r for r in rows if r["folio"] == folio]
    args.output.mkdir(parents=True, exist_ok=True)
    write(args.output/"summary.csv", [summarize(rows,scope,c) for scope,rows in scopes.items() for c in CLASSES])
    write(args.output/"registration-checks.csv",checks)


if __name__ == "__main__":
    main()
