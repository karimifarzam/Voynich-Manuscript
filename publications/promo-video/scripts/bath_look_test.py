#!/usr/bin/env python3
"""Look test for the bath scene: the f78r pool with the figures made modest.

Two things are done to the scan, and nothing else:

1. The small ink arcs that mark the chests are painted out with the
   surrounding vellum (OpenCV inpainting).
2. Leaves cut from one of the manuscript's own plants (the fan leaves at
   the foot of f40v) are laid over the hips, stem up.

Variants written to out/look/:
    bath_original.jpg   the untouched pool, for comparison
    bath_a.jpg          chest marks removed, leaves only where hips show above the water
    bath_b.jpg          chest marks removed, a leaf on every figure
    bath_c.jpg          as B, plus leaves across the chests
    bath_compare.jpg    the three side by side with captions

Usage:
    python3 scripts/fetch_sources.py f78r f40v
    python3 scripts/bath_look_test.py

All coordinates are pixels in the full-size Yale scans.
Images: Beinecke Rare Book and Manuscript Library, Yale University.
"""
from __future__ import annotations

import sys
from pathlib import Path

import cv2
import numpy as np

PROJECT = Path(__file__).resolve().parent.parent
SOURCE = PROJECT / "assets" / "source"
OUT = PROJECT / "out" / "look"

POOL_SCAN = "f78r_1006214.png"
LEAF_SCAN = "f40v_1006153.png"

# The pool on f78r: left, top, width, height.
POOL = (1080, 1220, 1240, 900)
SCALE = 2  # the test frames are made at twice scan size

# Chest marks to paint out: left, top, right, bottom.
CHEST_MARKS = [
    (1422, 1473, 1444, 1508),  # upright figure 1, arc
    (1359, 1456, 1371, 1465),  # upright figure 1, ticks
    (1358, 1469, 1364, 1473),
    (1364, 1473, 1384, 1481),
    (1594, 1463, 1617, 1496),  # upright figure 2
    (1795, 1441, 1827, 1478),  # upright figure 3
    (2050, 1549, 2081, 1590),  # upright figure 4
    (1495, 1841, 1530, 1871),  # reclining figure 1
    (1624, 1745, 1667, 1778),  # reclining figure 2
    (1840, 1748, 1878, 1769),  # reclining figure 3
]

# Fan leaves at the foot of f40v. Each is an outline drawn loosely round one
# leaf, and the turn (degrees, anticlockwise) that brings its stem to the top.
# Every leaf is also available mirrored, as "<name>-mirrored".
LEAVES = {
    "fan": (
        [(628, 2500), (628, 2283), (720, 2183), (820, 2183), (928, 2200), (1017, 2275), (1017, 2475),
         (973, 2530), (870, 2667), (803, 2758), (750, 2758), (695, 2650), (653, 2575)],
        180,
    ),
    "broad": ([(1317, 2050), (1862, 2050), (1862, 2817), (1317, 2817)], 90),
}
RANDOM = np.random.default_rng(408)  # fixed, so the test frames are repeatable
INK = (62, 78, 104)  # the brown of the manuscript's pen lines, as blue, green, red

# Leaf placements: leaf, centre x, centre y, length from stem to tip in scan
# pixels, and a tilt in degrees away from stem-up.
HIPS_SHOWING = [
    ("fan", 1425, 1623, 72, 0),             # upright figure 1
    ("broad", 1640, 1590, 52, -8),          # upright figure 2
    ("fan-mirrored", 1851, 1582, 62, 8),    # upright figure 3
]
HIPS_IN_WATER = [
    ("fan", 2088, 1668, 60, 0),             # upright figure 4
    ("fan-mirrored", 1592, 1884, 58, 60),   # reclining figure 1
    ("broad-mirrored", 1775, 1825, 48, -50),  # reclining figure 2
    ("fan", 1972, 1800, 58, 50),            # reclining figure 3
]
CHESTS = [
    ("fan", 1433, 1492, 44, -10),           # upright figure 1
    ("fan-mirrored", 1372, 1472, 44, 10),
    ("fan", 1606, 1482, 46, 0),             # upright figure 2
    ("fan-mirrored", 1812, 1462, 46, 0),    # upright figure 3
    ("fan", 2066, 1572, 46, 0),             # upright figure 4
    ("fan-mirrored", 1513, 1857, 44, 60),   # reclining figure 1
    ("fan", 1646, 1763, 44, -30),           # reclining figure 2
    ("fan-mirrored", 1859, 1760, 44, 20),   # reclining figure 3
]

VARIANTS = {
    "a": ("A. Leaves only where the hips show", HIPS_SHOWING),
    "b": ("B. A leaf on every figure", HIPS_SHOWING + HIPS_IN_WATER),
    "c": ("C. Leaves at hips and chest", HIPS_SHOWING + HIPS_IN_WATER + CHESTS),
}


def load(name: str) -> np.ndarray:
    path = SOURCE / name
    image = cv2.imread(str(path))
    if image is None:
        sys.exit(f"missing {path}; run scripts/fetch_sources.py first")
    return image


def luminance(image: np.ndarray) -> np.ndarray:
    return image.astype(np.float32) @ np.array([0.114, 0.587, 0.299], np.float32)


def paint_out(scan: np.ndarray, boxes: list[tuple[int, int, int, int]]) -> np.ndarray:
    """Replace the ink inside each box with the vellum around it."""
    result = scan.copy()
    for left, top, right, bottom in boxes:
        pad = 14
        x0, y0, x1, y1 = left - pad, top - pad, right + pad, bottom + pad
        patch = result[y0:y1, x0:x1]
        lum = luminance(patch)
        local = luminance(cv2.medianBlur(patch, 31))
        ink = (lum < local - 10).astype(np.uint8)
        inside = np.zeros_like(ink)
        inside[pad - 2 : -(pad - 2), pad - 2 : -(pad - 2)] = 1
        mask = cv2.dilate(ink * inside, np.ones((5, 5), np.uint8))
        filled = cv2.inpaint(patch, mask * 255, 4, cv2.INPAINT_TELEA)
        # Inpainting is smooth; put a matching grain back so the patch does not read as a smear.
        clean = cv2.dilate(ink, np.ones((15, 15), np.uint8)) == 0
        fine = lum - cv2.GaussianBlur(lum, (0, 0), 2)
        strength = float(fine[clean].std()) if clean.sum() > 50 else 3.0
        noise = cv2.GaussianBlur(RANDOM.standard_normal(lum.shape).astype(np.float32), (0, 0), 0.7)
        noise *= strength / float(noise.std())
        soft = cv2.GaussianBlur(mask.astype(np.float32), (0, 0), 1.2)[..., None]
        textured = np.clip(filled.astype(np.float32) + noise[..., None], 0, 255)
        patch[:] = (patch * (1 - soft) + textured * soft).astype(np.uint8)
    return result


def cut_leaf(scan: np.ndarray, outline: list[tuple[int, int]], turn: float) -> np.ndarray:
    """Cut one painted leaf out of its page, with transparency, turned stem-up."""
    points = np.array(outline, np.int32)
    left, top = points.min(axis=0)
    right, bottom = points.max(axis=0)
    patch = scan[top:bottom, left:right]
    allowed = np.zeros(patch.shape[:2], np.uint8)
    cv2.fillPoly(allowed, [points - (left, top)], 1)
    hsv = cv2.cvtColor(patch, cv2.COLOR_BGR2HSV)
    green = ((hsv[..., 0] > 40) & (hsv[..., 0] < 95) & (hsv[..., 1] > 45)).astype(np.uint8) * allowed
    # Opening breaks the thin bridges to a neighbouring leaf before the largest piece is taken.
    core = cv2.morphologyEx(green, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
    count, labels, stats, _ = cv2.connectedComponentsWithStats(core, connectivity=8)
    biggest = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    body = (labels == biggest).astype(np.uint8)
    for _ in range(4):  # grow back into the fine teeth the opening trimmed
        body = cv2.dilate(body, np.ones((9, 9), np.uint8)) & green
    body = cv2.morphologyEx(body, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    # Take the brown outline with the paint: ink that touches the leaf's edge.
    lum = luminance(patch)
    ink = (lum < luminance(cv2.medianBlur(patch, 51)) - 25).astype(np.uint8) * allowed
    near = cv2.dilate(body, np.ones((9, 9), np.uint8))
    shape = cv2.morphologyEx(body | (ink & near), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    alpha = cv2.GaussianBlur(shape.astype(np.float32) * 255, (0, 0), 1.0)
    ys, xs = np.nonzero(shape)
    cut = np.dstack([patch, alpha.astype(np.uint8)])[ys.min() : ys.max() + 1, xs.min() : xs.max() + 1]
    return rotate(cut, turn)


def rotate(image: np.ndarray, angle: float) -> np.ndarray:
    """Turn an image with transparency about its centre without clipping it."""
    h, w = image.shape[:2]
    side = int(np.ceil(np.hypot(h, w))) + 4
    tile = np.zeros((side, side, 4), np.uint8)
    oy, ox = (side - h) // 2, (side - w) // 2
    tile[oy : oy + h, ox : ox + w] = image
    matrix = cv2.getRotationMatrix2D((side / 2, side / 2), angle, 1.0)
    tile = cv2.warpAffine(tile, matrix, (side, side), flags=cv2.INTER_CUBIC)
    ys, xs = np.nonzero(tile[..., 3] > 8)
    return tile[ys.min() : ys.max() + 1, xs.min() : xs.max() + 1]


def place(canvas: np.ndarray, leaf: np.ndarray, cx: float, cy: float, length: float, tilt: float) -> None:
    """Lay a stem-up leaf on the canvas with a soft cut-paper shadow. Canvas pixels, in place."""
    scale = length / leaf.shape[0]
    small = cv2.resize(leaf, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    tile = cv2.copyMakeBorder(rotate(small, tilt), 8, 8, 8, 8, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
    h, w = tile.shape[:2]
    x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    region = canvas[y0 : y0 + h, x0 : x0 + w].astype(np.float32)
    alpha = tile[..., 3:4].astype(np.float32) / 255
    shadow = cv2.GaussianBlur(np.roll(alpha[..., 0], (3, 2), axis=(0, 1)), (0, 0), 2.5)[..., None]
    region *= 1 - 0.38 * shadow
    # A thin pen line round the leaf, as every painted thing in the manuscript has.
    rim = cv2.GaussianBlur(cv2.dilate(alpha[..., 0], np.ones((5, 5), np.uint8)), (0, 0), 0.8)[..., None]
    region = region * (1 - 0.75 * rim) + np.array(INK, np.float32) * 0.75 * rim
    region = region * (1 - alpha) + tile[..., :3].astype(np.float32) * alpha
    canvas[y0 : y0 + h, x0 : x0 + w] = np.clip(region, 0, 255).astype(np.uint8)


def frame(scan: np.ndarray) -> np.ndarray:
    left, top, width, height = POOL
    crop = scan[top : top + height, left : left + width]
    return cv2.resize(crop, None, fx=SCALE, fy=SCALE, interpolation=cv2.INTER_LANCZOS4)


def caption(image: np.ndarray, text: str) -> np.ndarray:
    band = np.full((90, image.shape[1], 3), (214, 226, 232), np.uint8)
    cv2.putText(band, text, (30, 60), cv2.FONT_HERSHEY_DUPLEX, 1.5, (40, 40, 60), 2, cv2.LINE_AA)
    return np.vstack([band, image])


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    pool_scan = load(POOL_SCAN)
    leaf_scan = load(LEAF_SCAN)
    leaves = {name: cut_leaf(leaf_scan, outline, turn) for name, (outline, turn) in LEAVES.items()}
    leaves.update({f"{name}-mirrored": leaf[:, ::-1].copy() for name, leaf in list(leaves.items())})
    for name in LEAVES:
        cv2.imwrite(str(OUT / f"leaf_{name}.png"), leaves[name])

    original = frame(pool_scan)
    cv2.imwrite(str(OUT / "bath_original.jpg"), original, [cv2.IMWRITE_JPEG_QUALITY, 92])
    retouched = frame(paint_out(pool_scan, CHEST_MARKS))
    cv2.imwrite(str(OUT / "bath_retouched.jpg"), retouched, [cv2.IMWRITE_JPEG_QUALITY, 92])

    panels = []
    for key, (title, placements) in VARIANTS.items():
        canvas = retouched.copy()
        for leaf_name, x, y, length, tilt in placements:
            place(
                canvas,
                leaves[leaf_name],
                (x - POOL[0]) * SCALE,
                (y - POOL[1]) * SCALE,
                length * SCALE,
                tilt,
            )
        cv2.imwrite(str(OUT / f"bath_{key}.jpg"), canvas, [cv2.IMWRITE_JPEG_QUALITY, 92])
        panels.append(caption(canvas, title))
        print(f"wrote bath_{key}.jpg")
    gap = np.full((panels[0].shape[0], 24, 3), 255, np.uint8)
    sheet = np.hstack([panels[0], gap, panels[1], gap, panels[2]])
    sheet = cv2.resize(sheet, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(OUT / "bath_compare.jpg"), sheet, [cv2.IMWRITE_JPEG_QUALITY, 90])
    print("wrote bath_compare.jpg")
    return 0


if __name__ == "__main__":
    sys.exit(main())
