"""Test an order-independent necessary condition from Barb. lat. 3589 f. 31v."""
import argparse
import csv
import hashlib
import re
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PANELS = {"f70v1": "Aries", "f71r": "Aries", "f71v": "Taurus", "f72r1": "Taurus"}
EDITIONS = ("ZL3b-n.txt", "IT2a-n.txt")
EXPECTED = {
    fn: sha for fn, sha in (
        ("ZL3b-n.txt", "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"),
        ("IT2a-n.txt", "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5"),
    )
}
# Every circle label and other text block is excluded by the IVTFF Lz code.
LOCUS = re.compile(r"<(f70v1|f71r|f71v|f72r1)\.(\d+),[@&]Lz>\s*(.+)")


def manuscript():
    with (HERE / "source-columns.csv").open(encoding="utf8") as f:
        rows = list(csv.DictReader(f))
    assert [int(r["degree"]) for r in rows] == list(range(1, 31))
    thresholds = []
    for sign, letter in (("Aries", "a"), ("Taurus", "e")):
        degrees = [int(r["degree"]) for r in rows if r[sign].startswith(letter)]
        assert degrees == list(range(1, 25))
        thresholds.append(len(degrees))
    return min(thresholds)


def read_transcription(edition):
    contents = (ROOT / "inputs/transcriptions" / edition).read_bytes()
    assert hashlib.sha256(contents).hexdigest() == EXPECTED[edition]
    labels = {}
    for line in contents.decode("utf8").splitlines():
        match = LOCUS.fullmatch(line)
        if match:
            panel, n, body = match.groups()
            # Remove explicit ! comments, then only inter-word separator symbols.
            compact = re.sub(r"<![^>]*>", "", body).replace(".", "").replace(",", "")
            key = (panel, int(n))
            assert key not in labels
            labels[key] = compact
    assert Counter(panel for panel, n in labels) == dict.fromkeys(PANELS, 15)
    return labels


def edge(word, side, length):
    if not re.fullmatch(r"[a-z]+", word):
        return None  # Any unresolved markup makes the entire slot a wildcard.
    return word[:length] if side == "start" else word[-length:]


def write_csv(path, rows):
    with path.open("w", encoding="utf8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE)
    output = parser.parse_args().output
    output.mkdir(parents=True, exist_ok=True)
    need = manuscript()
    data = {name: read_transcription(name) for name in EDITIONS}
    assert data[EDITIONS[0]].keys() == data[EDITIONS[1]].keys()
    results = []
    flags = []
    for side in ("start", "end"):
        for length in (1, 2):
            for sign in ("Aries", "Taurus"):
                views = defaultdict(list)
                for key, raw in data[EDITIONS[0]].items():
                    panel, n = key
                    if PANELS[panel] != sign:
                        continue
                    readings = [data[name][key] for name in EDITIONS]
                    edges = [edge(reading, side, length) for reading in readings]
                    for name, boundary in zip(EDITIONS, edges):
                        views[name].append(boundary)
                    agreed = edges[0] if edges[0] == edges[1] else None
                    views["conservative_union"].append(agreed)
                    if agreed is None:
                        flags.append(dict(locus=f"{panel}.{n}", sign=sign, side=side,
                                          length=length, ZL=raw, IT=readings[1]))
                for name, units in views.items():
                    assert len(units) == 30
                    counts = Counter(x for x in units if x is not None)
                    wild = units.count(None)
                    assert wild < need  # An entirely unseen string cannot pass.
                    max_count = max(counts.values())
                    candidates = sorted(x for x, c in counts.items() if c + wild >= need)
                    results.append(dict(view=name, sign=sign, side=side, length=length,
                                        slots=len(units), wildcards=wild,
                                        most_frequent="|".join(sorted(x for x, c in counts.items() if c == max_count)),
                                        observed_max=max_count, generous_upper=max_count + wild,
                                        possible_at_24="|".join(candidates)))
    write_csv(output / "counts.csv", results)
    write_csv(output / "wildcards.csv", flags)
    for name in (*EDITIONS, "conservative_union"):
        start = [r for r in results if r["view"] == name and r["side"] == "start"]
        end = [r for r in results if r["view"] == name and r["side"] == "end"]
        assert all(not r["possible_at_24"] for r in start if r["length"] == 2)
        assert set(r["possible_at_24"] for r in start if r["length"] == 1) <= {"", "o"}
        assert all(not r["possible_at_24"] for r in end)
    print("No distinct pair of fixed edge strings reaches 24 Aries and 24 Taurus slots.")


if __name__ == "__main__":
    main()
