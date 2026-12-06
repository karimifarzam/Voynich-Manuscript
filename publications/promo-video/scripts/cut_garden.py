#!/usr/bin/env python3
"""Cut the garden's plants out of their pages as layers with transparency.

A plant is kept as paint plus every pen line joined to it, so stems and roots
come along. The writing round it is dropped: writing runs in long thin rows of
small marks that touch no paint, and that is how it is told apart from the
loose outline strokes of an unpainted flower.

Usage:
    python3 scripts/fetch_sources.py --all
    python3 scripts/cut_garden.py            # every plant
    python3 scripts/cut_garden.py f9v f2v    # only these

Writes public/layers/garden/<folio>.png (git-ignored), a contact sheet in
out/garden/, and src/garden.manifest.json, which the film reads. The manifest
gives each layer's size, where its foot is, and the box it came from in the
scan. Two extra layers are saved: the great round leaf of f2v on its own, for
the wipe that ends the garden, and the top of f9v at nearly full size, for the
close view that opens the film.
All coordinates are pixels in the full-size Yale scans.
Images: Beinecke Rare Book and Manuscript Library, Yale University.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import cv2
import numpy as np

PROJECT = Path(__file__).resolve().parent.parent
SOURCE = PROJECT / "assets" / "source"
LAYERS = PROJECT / "public" / "layers" / "garden"
SHEET = PROJECT / "out" / "garden"
MANIFEST = PROJECT / "src" / "garden.manifest.json"
MAX_HEIGHT = 1600  # layers are saved no taller than this; the frame is 1080 high

# Plant: scan file, then the box that holds it (left, top, right, bottom).
PLANTS = {
    "f2v": ("f2v_1006079.png", (813, 108, 2494, 3484)),
    "f9v": ("f9v_1006093.png", (1298, 574, 2698, 3618)),
    "f16v": ("f16v_1006105.png", (1029, 217, 2653, 3641)),
    "f25v": ("f25v_1006123.png", (889, 781, 2747, 3623)),
    "f56r": ("f56r_1006184.png", (688, 688, 2436, 3561)),
    "f3r": ("f3r_1006080.png", (1239, 189, 2640, 3623)),
    "f11v": ("f11v_1006097.png", (1132, 108, 2642, 3585)),
    "f33v": ("f33v_1006139.png", (377, 54, 2747, 3622)),
    "f35v": ("f35v_1006143.png", (592, 160, 2745, 3620)),
    "f93r": ("f93r_1006238.png", (1045, 402, 2468, 3609)),
    "f34v": ("f34v_1006141.png", (541, 1244, 2746, 3638)),
    "f46v": ("f46v_1006165.png", (377, 807, 2314, 3619)),
    "f6v": ("f6v_1006087.png", (1150, 620, 2600, 3620)),
    "f17r": ("f17r_1006106.png", (880, 690, 2420, 3560)),
    "f33r": ("f33r_1006138.png", (240, 880, 2450, 3590)),
    "f40v": ("f40v_1006153.png", (1215, 225, 2640, 3640)),
    "f40v_b": ("f40v_1006153.png", (300, 2230, 1215, 3640)),
}

# Plants painted in pale washes close to the vellum's own colour need a lower
# bar for what counts as paint (the default is 15).
PAINT_BAR = {"f93r": 8, "f35v": 10, "f9v": 9, "f33r": 9}

# Patches to blank before cutting, for writing that touches a plant:
# plant -> list of (left, top, right, bottom).
ERASE: dict[str, list[tuple[int, int, int, int]]] = {
    "f9v": [
        (2005, 574, 2430, 660), (2070, 655, 2400, 705), (1630, 815, 1800, 890),
        (1630, 885, 1700, 915), (1795, 915, 1898, 975), (1598, 915, 1715, 1050),
        (1612, 1065, 1745, 1125), (1596, 1135, 1780, 1198), (1370, 860, 1625, 942),
        (1298, 3470, 1765, 3618),
    ],
    "f17r": [(2050, 3100, 2420, 3560)],
}

def oval(x: int, y: int, across: int, down: int) -> list[tuple[int, int]]:
    """The outline of an oval, given its centre and its two half-widths."""
    turn = np.linspace(0, 2 * np.pi, 48, endpoint=False)
    return [(int(x + across * np.cos(angle)), int(y + down * np.sin(angle))) for angle in turn]


# Outlines to keep whole whatever their colour, for petals left unpainted or
# washed so thinly that they read as bare vellum: plant -> list of outlines.
KEEP: dict[str, list[list[tuple[int, int]]]] = {
    "f9v": [
        [
            (2540, 1805), (2580, 1830), (2625, 1900), (2660, 1880), (2682, 1960), (2660, 2010),
            (2692, 2060), (2685, 2110), (2640, 2135), (2580, 2125), (2545, 2090), (2530, 2110),
            (2500, 2130), (2440, 2150), (2380, 2140), (2362, 2100), (2370, 2050), (2420, 2025),
            (2360, 1990), (2352, 1930), (2380, 1900), (2440, 1900), (2480, 1930), (2490, 1900),
            (2482, 1840), (2500, 1808),
        ],
        [(2505, 2095), (2545, 2100), (2478, 2300), (2440, 2420), (2400, 2415), (2445, 2290)],
    ],
    "f40v": [
        oval(1870, 720, 650, 490),  # the flower head
        [  # the stem and the spread of roots, drawn in pen with almost no paint
            (1895, 1880), (1995, 1880), (1995, 2400), (2005, 2700), (2005, 2900), (2060, 3000), (2200, 3180),
            (2200, 3230), (1830, 3230), (1830, 3180), (1930, 3000), (1955, 2900), (1945, 2700), (1925, 2400),
        ],
        [(1790, 2320), (1840, 2300), (1950, 2460), (1950, 2760), (1770, 2600), (1760, 2480)],  # leaf stalks, left
        [(2000, 2460), (2110, 2300), (2140, 2330), (2120, 2500), (2200, 2620), (2000, 2760)],  # leaf stalks, right
    ],
}

# A single leaf saved as its own layer: plant -> the box that holds the leaf.
LEAVES = {"f2v": (813, 108, 2494, 2300)}

# A plant seen close: plant -> (top, bottom) of the stretch to save, and the
# scale to save it at. It must reach past the opening view in make_plate.py.
CLOSE = {"f9v": (574, 2200)}
CLOSE_SCALE = 0.9


def ellipse(size: int) -> np.ndarray:
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (size, size))


def cut(
    scan: np.ndarray,
    box: tuple[int, int, int, int],
    erase: list[tuple[int, int, int, int]],
    paint_bar: float = 15,
    keep: list[list[tuple[int, int]]] | None = None,
    largest_only: bool = False,
) -> tuple[np.ndarray, tuple[int, int, int, int]]:
    """Return the layer at the scan's own size and the box it fills in the scan."""
    left, top, right, bottom = box
    patch = scan[top:bottom, left:right]
    lab = cv2.cvtColor(patch, cv2.COLOR_BGR2LAB).astype(np.float32)
    light = lab[..., 0]
    vellum = light > np.percentile(light, 60)  # the bare page is the light part of any crop
    chroma = np.hypot(
        lab[..., 1] - np.median(lab[..., 1][vellum]),
        lab[..., 2] - np.median(lab[..., 2][vellum]),
    )
    paint = ((chroma > paint_bar) & (light > 60)).astype(np.uint8)
    paint = cv2.morphologyEx(paint, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    for outline in keep or []:
        cv2.fillPoly(paint, [np.array(outline, np.int32) - (left, top)], 1)

    gray = cv2.cvtColor(patch, cv2.COLOR_BGR2GRAY)
    ink = ((cv2.medianBlur(gray, 75).astype(np.int32) - gray) > 24).astype(np.uint8)
    ink = cv2.morphologyEx(ink, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    for x0, y0, x1, y1 in erase:
        ink[y0 - top : y1 - top, x0 - left : x1 - left] = 0
        paint[y0 - top : y1 - top, x0 - left : x1 - left] = 0

    # Writing: small marks with no paint beside them, lying in long thin rows.
    beside_paint = cv2.dilate(paint, ellipse(17))
    count, labels, stats, _ = cv2.connectedComponentsWithStats(ink, connectivity=8)
    touching = np.bincount(labels.ravel(), weights=beside_paint.ravel().astype(np.float64), minlength=count)
    small = (
        (touching == 0)
        & (stats[:, cv2.CC_STAT_HEIGHT] < 90)
        & (stats[:, cv2.CC_STAT_WIDTH] < 280)
        & (stats[:, cv2.CC_STAT_AREA] < 3000)
    )
    small[0] = False
    marks = small[labels].astype(np.uint8)
    bars = cv2.morphologyEx(marks, cv2.MORPH_CLOSE, np.ones((1, 161), np.uint8))
    clumps = cv2.dilate(cv2.morphologyEx(bars, cv2.MORPH_OPEN, np.ones((121, 1), np.uint8)), np.ones((61, 61), np.uint8))
    rows = cv2.morphologyEx(bars, cv2.MORPH_OPEN, np.ones((1, 321), np.uint8))
    writing_zone = cv2.dilate(rows & (1 - clumps), np.ones((9, 9), np.uint8))
    in_zone = np.bincount(labels.ravel(), weights=writing_zone.ravel().astype(np.float64), minlength=count)
    writing = small & (in_zone > 0.5 * stats[:, cv2.CC_STAT_AREA])
    ink = (ink & ~writing[labels]).astype(np.uint8)

    # The plant: what is joined to a real amount of paint.
    joined = cv2.morphologyEx(paint | ink, cv2.MORPH_CLOSE, ellipse(11))
    count, labels, stats, _ = cv2.connectedComponentsWithStats(joined, connectivity=8)
    painted = np.bincount(labels.ravel(), weights=paint.ravel().astype(np.float64), minlength=count)
    painted[0] = 0
    plant = (painted > 1500)[labels].astype(np.uint8)
    # Fill the vellum the pen lines enclose (stems drawn as two lines, pale
    # petals), but not the big gaps between branches.
    filled = plant.copy()
    outlines, _ = cv2.findContours(plant, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(filled, outlines, -1, 1, cv2.FILLED)
    count, labels, stats, _ = cv2.connectedComponentsWithStats(filled & (1 - plant), connectivity=4)
    gaps = stats[:, cv2.CC_STAT_AREA] > 9000
    gaps[0] = False
    filled[gaps[labels]] = 0
    if largest_only:  # a leaf alone: the broadest piece, without the stem it hangs on
        count, labels, stats, _ = cv2.connectedComponentsWithStats(
            cv2.morphologyEx(filled, cv2.MORPH_OPEN, ellipse(61)), connectivity=8
        )
        biggest = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
        filled = cv2.dilate((labels == biggest).astype(np.uint8), ellipse(21)) & filled

    shape = cv2.dilate(filled, ellipse(5))
    alpha = cv2.GaussianBlur(shape.astype(np.float32) * 255, (0, 0), 1.0).astype(np.uint8)
    ys, xs = np.nonzero(shape)
    layer = np.dstack([patch, alpha])[ys.min() : ys.max() + 1, xs.min() : xs.max() + 1]
    bounds = (left + int(xs.min()), top + int(ys.min()), left + int(xs.max()) + 1, top + int(ys.max()) + 1)
    return layer, bounds


def save(name: str, layer: np.ndarray, bounds: tuple[int, int, int, int], scale: float | None = None) -> dict:
    """Write a layer, shrunk to fit, and return its entry for the manifest."""
    if scale is None:
        scale = min(1.0, MAX_HEIGHT / layer.shape[0])
    if scale < 1:
        layer = cv2.resize(layer, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(LAYERS / f"{name}.png"), layer)
    print(f"cut {name}: {layer.shape[1]}x{layer.shape[0]}")
    return {
        "file": f"layers/garden/{name}.png",
        "width": layer.shape[1],
        "height": layer.shape[0],
        "foot": round(foot(layer), 3),
        "box": list(bounds),
    }


def foot(layer: np.ndarray) -> float:
    """Where the plant stands: the horizontal centre of its lowest tenth, 0 to 1."""
    alpha = layer[..., 3]
    base = alpha[int(alpha.shape[0] * 0.9) :]
    columns = base.sum(axis=0).astype(np.float64)
    return float((columns * np.arange(columns.size)).sum() / max(columns.sum(), 1) / columns.size)


def on_colour(layer: np.ndarray, height: int) -> np.ndarray:
    scale = height / layer.shape[0]
    small = cv2.resize(layer, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA).astype(np.float32)
    alpha = small[..., 3:4] / 255
    backing = np.full(small.shape[:2] + (3,), (255, 0, 255), np.float32)
    return (backing * (1 - alpha) + small[..., :3] * alpha).astype(np.uint8)


def main(args: list[str]) -> int:
    wanted = args or list(PLANTS)
    LAYERS.mkdir(parents=True, exist_ok=True)
    SHEET.mkdir(parents=True, exist_ok=True)
    manifest = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    for name in wanted:
        file, box = PLANTS[name]
        scan = cv2.imread(str(SOURCE / file))
        if scan is None:
            sys.exit(f"missing {SOURCE / file}; run scripts/fetch_sources.py first")
        layer, bounds = cut(scan, box, ERASE.get(name, []), PAINT_BAR.get(name, 15), KEEP.get(name))
        manifest[name] = save(name, layer, bounds)
        if name in CLOSE:
            top, bottom = CLOSE[name]
            rows = layer[max(top - bounds[1], 0) : bottom - bounds[1]]
            stretch = (bounds[0], max(top, bounds[1]), bounds[2], min(bottom, bounds[3]))
            manifest[f"{name}_close"] = save(f"{name}_close", rows, stretch, CLOSE_SCALE)
        if name in LEAVES:
            leaf, bounds = cut(scan, LEAVES[name], [], PAINT_BAR.get(name, 15), largest_only=True)
            manifest[f"{name}_leaf"] = save(f"{name}_leaf", leaf, bounds)
    MANIFEST.write_text(json.dumps(dict(sorted(manifest.items())), indent=2) + "\n")

    plants = sorted(name for name in manifest if name in PLANTS)
    tiles = [on_colour(cv2.imread(str(LAYERS / f"{name}.png"), cv2.IMREAD_UNCHANGED), 900) for name in plants]
    for tile, name in zip(tiles, plants):
        cv2.putText(tile, name, (8, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2, cv2.LINE_AA)
    gap = np.full((900, 10, 3), 40, np.uint8)
    row = np.hstack([part for tile in tiles for part in (tile, gap)][:-1])
    cv2.imwrite(str(SHEET / "cutouts.jpg"), row, [cv2.IMWRITE_JPEG_QUALITY, 88])
    print(f"wrote {SHEET / 'cutouts.jpg'}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
