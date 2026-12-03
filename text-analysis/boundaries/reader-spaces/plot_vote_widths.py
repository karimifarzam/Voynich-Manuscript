"""Plot reader votes for all 47 measured r·a clips and print class summaries as CSV.

Run from the checkout root with: python text-analysis/boundaries/reader-spaces/plot_vote_widths.py
Requires Pillow and the DejaVu Sans regular and bold fonts for rendering.
"""

import argparse
import csv
import math
import statistics
import sys
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ITEMS = HERE.parents[2] / "inputs/reader-spaces/items.csv"
STYLES = {
    "joined": ("Joined", "#21577e", "circle"),
    "uncertain": ("Uncertain", "#b04b17", "diamond"),
    "space": ("Space", "#257461", "triangle"),
}


@dataclass(frozen=True)
class Clip:
    label: str
    reading: str
    gap: float
    n_two: int
    answers: int

    @property
    def percent_two(self):
        return 100 * self.n_two / self.answers


def read_items(path):
    with path.open(encoding="utf-8", newline="") as stream:
        rows = [r for r in csv.DictReader(stream) if r["case"] == "or-aiin"]
    clips = [
        Clip(
            r["folio"] + "." + r["line"],
            r["zl_class"],
            float(r["gap_px"]),
            int(r["n_two"]),
            int(r["n_answers"]),
        )
        for r in rows
    ]
    if len(clips) != 47 or set(c.reading for c in clips) != set(STYLES):
        raise ValueError("Expected 47 measured or·aiin clips in the three ZL classes")
    return clips


def tabulate(clips, stream):
    out = csv.writer(stream, lineterminator="\n")
    out.writerow(
        ["zl_class", "clips", "median_gap_px", "minimum_gap_px", "maximum_gap_px", "majority_two"]
    )
    for key in STYLES:
        subset = [c for c in clips if c.reading == key]
        gaps = [c.gap for c in subset]
        out.writerow(
            [
                key,
                len(subset),
                f"{statistics.median(gaps):.2f}",
                f"{min(gaps):.2f}",
                f"{max(gaps):.2f}",
                sum(2 * c.n_two > c.answers for c in subset),
            ]
        )


def plot(clips, path):
    width, height, scale = 1250, 820, 2
    paper, ink, muted, grid = "#fbfaf6", "#183036", "#42565c", "#cfd8d6"
    image = Image.new("RGB", (width * scale, height * scale), paper)
    draw = ImageDraw.Draw(image)

    @lru_cache(maxsize=None)
    def font(size, bold):
        return ImageFont.truetype("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf", size * scale)

    def text(x, y, s, size=18, color=ink, anchor="la", bold=False):
        draw.text((x * scale, y * scale), s, font=font(size, bold), fill=color, anchor=anchor)

    def line(x1, y1, x2, y2, color, weight=1):
        draw.line(
            [(round(x1 * scale), round(y1 * scale)), (round(x2 * scale), round(y2 * scale))],
            fill=color,
            width=round(weight * scale),
        )

    def dashed(x1, y1, x2, y2, color):
        length = math.hypot(x2 - x1, y2 - y1)
        for n in range(0, math.ceil(length), 11):
            a, b = n / length, min(n + 6, length) / length
            line(
                x1 + a * (x2 - x1),
                y1 + a * (y2 - y1),
                x1 + b * (x2 - x1),
                y1 + b * (y2 - y1),
                color,
                1.4,
            )

    def mark(x, y, reading, radius=6.5):
        _, color, shape = STYLES[reading]
        x, y, r = x * scale, y * scale, radius * scale
        if shape == "circle":
            draw.ellipse((x - r, y - r, x + r, y + r), fill=color, outline=paper, width=2)
            return
        points = (
            [(x, y - r - 1), (x + r + 1, y), (x, y + r + 1), (x - r - 1, y)]
            if shape == "diamond"
            else [(x, y - r - 2), (x + r + 2, y + r), (x - r - 2, y + r)]
        )
        draw.polygon(points, fill=color, outline=paper, width=2)

    text(62, 30, "Where readers saw two words", 39, bold=True)
    text(
        64,
        92,
        "47 or·aiin clips from the Voynich manuscript, one point per marked r–a gap.",
        22,
        muted,
    )
    text(64, 145, "Zandbergen–Landini reading", 18, bold=True)
    for key, x in zip(STYLES, (384, 572, 795)):
        label = STYLES[key][0]
        mark(x, 158, key, 7)
        text(x + 17, 158, f"{label}  ({sum(c.reading==key for c in clips)})", 18, anchor="lm")
    left, right, top, bottom = 111, 1196, 258, 662

    def xcoord(v):
        return left + (right - left) * v / 46

    def ycoord(v):
        return bottom - (bottom - top) * v / 100

    text(left, 206, "Readers choosing “two words”", 18, bold=True)
    for t in (0, 25, 50, 75, 100):
        y = ycoord(t)
        if t == 50:
            dashed(left, y, right, y, "#64787b")
        else:
            line(left, y, right, y, grid)
        text(left - 16, y, f"{t}%", 18, muted, "rm")
    for t in range(0, 46, 5):
        x = xcoord(t)
        line(x, bottom, x, bottom + 7, muted)
        text(x, bottom + 15, str(t), 17, muted, "mt")
    line(left, top, left, bottom, muted)
    line(left, bottom, right, bottom, muted)
    cutoff = xcoord(10.9)
    dashed(cutoff, top, cutoff, bottom, "#64787b")
    text(cutoff, top - 8, "10.9 px cutoff", 16, muted, "mb", True)
    for c in clips:
        mark(xcoord(c.gap), ycoord(c.percent_two), c.reading)
    focus = next(c for c in clips if c.label == "f33v.9")
    xx, yy = xcoord(focus.gap), ycoord(focus.percent_two)
    draw.ellipse(
        ((xx - 10) * scale, (yy - 10) * scale, (xx + 10) * scale, (yy + 10) * scale),
        outline=ink,
        width=scale,
    )
    tx, ty = xcoord(22), ycoord(33.5)
    line(xx + 9, yy + 5, tx - 10, ty + 2, ink, 1)
    text(tx, ty, "f33v.9", 18, ink, "lm", True)
    text(tx, ty + 23, f"{focus.gap:.2f} px  ·  {focus.percent_two:.1f}% chose two", 17, muted, "lm")
    text(
        (left + right) / 2,
        721,
        "Horizontal gap between the r and a ink edges (scan pixels)",
        20,
        ink,
        "mm",
        True,
    )
    line(64, 751, 1196, 751, grid)
    text(
        64,
        769,
        "Source data by Koen Gheuens, One word or two? (2026), CC BY 4.0. First presentations only.",
        16,
        muted,
    )
    text(
        64,
        792,
        "The dashed guides show a 50% vote and the study’s fitted 10.9 px crowd threshold.",
        15,
        muted,
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    image.resize((width, height), Image.Resampling.LANCZOS).save(path, format="PNG")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--items", type=Path, default=ITEMS)
    parser.add_argument("--output", type=Path, default=HERE / "vote-widths.png")
    args = parser.parse_args()
    data = read_items(args.items)
    plot(data, args.output)
    tabulate(data, sys.stdout)
