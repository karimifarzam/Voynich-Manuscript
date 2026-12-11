#!/usr/bin/env python3
"""Cut the garden's plants out of their pages as layers with transparency.

A plant is kept as paint plus every pen line joined to it, so stems and roots
come along. The writing round it is dropped: writing runs in long thin rows of
small marks that touch no paint, and that is how it is told apart from the
loose outline strokes of an unpainted flower.

In the film the plants stand in a field, so each is cut off where it would
meet the ground: its roots stay on the page. The cut is soft, a short fade,
so that a stem goes into the ground and does not end on a line.

Usage:
    python3 scripts/fetch_sources.py --all
    python3 scripts/cut_garden.py            # every plant
    python3 scripts/cut_garden.py f9v f2v    # only these

Writes public/layers/garden/<plant>.png (git-ignored) with smaller copies of
it for when the plant stands far off, a contact sheet in out/garden/, and
src/garden.manifest.json, which the film reads. The manifest gives each
layer's size, where its foot is and how far down the layer the ground lies,
and the box it came from in the scan. Two extra layers are saved: the great
round leaf of f2v on its own, for the wipe that ends the garden, and the top
of f9v at nearly full size, for the close view that opens the film.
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
SMALLER = (2, 4, 8, 16, 32)  # each layer is also saved at a half, a quarter, and so on
SINK = 36            # how far below the ground line a plant fades out, in scan pixels

# Plant: scan file, then the box that holds it (left, top, right, bottom).
PLANTS = {
    "f2v": ("f2v_1006079.png", (813, 108, 2494, 3484)),
    "f9v": ("f9v_1006093.png", (1298, 574, 2698, 3618)),
    "f16v": ("f16v_1006105.png", (1029, 217, 2705, 3641)),
    "f25v": ("f25v_1006123.png", (889, 781, 2747, 3623)),
    "f56r": ("f56r_1006184.png", (688, 688, 2436, 3561)),
    "f3r": ("f3r_1006080.png", (1239, 189, 2640, 3623)),
    "f11v": ("f11v_1006097.png", (1132, 108, 2690, 3585)),
    "f33v": ("f33v_1006139.png", (377, 54, 2747, 3622)),
    "f35v": ("f35v_1006143.png", (592, 160, 2745, 3620)),
    "f93r": ("f93r_1006238.png", (1045, 402, 2468, 3609)),
    "f34v": ("f34v_1006141.png", (541, 1244, 2746, 3638)),
    "f46v": ("f46v_1006165.png", (377, 807, 2314, 3619)),
    "f6v": ("f6v_1006087.png", (1150, 620, 2600, 3620)),
    "f17r": ("f17r_1006106.png", (780, 690, 2420, 3560)),
    "f33r": ("f33r_1006138.png", (240, 752, 2450, 3590)),
    "f40v": ("f40v_1006153.png", (1215, 225, 2640, 3640)),
    "f40v_b": ("f40v_1006153.png", (300, 2150, 1310, 3640)),
    "f39r": ("f39r_1006150.png", (140, 940, 2425, 2960)),
    "f31v": ("f31v_1006135.png", (1700, 1540, 2768, 2730)),
    "f14v": ("f14v_1006101.png", (1000, 1085, 2725, 3200)),
    "f13r": ("f13r_1006098.png", (410, 1440, 2300, 2905)),
    "f38v": ("f38v_1006149.png", (1400, 176, 2735, 3260)),
    "f47v": ("f47v_1006167.png", (1180, 984, 2960, 3080)),
    "f55v": ("f55v_1006183.png", (1230, 230, 2620, 3040)),
    "f56v": ("f56v_1006185.png", (1250, 684, 2960, 3330)),
    "f87v": ("f87v_1043429.png", (1330, 1120, 2794, 2700)),
    "f96r": ("f96r_1006244.png", (240, 1345, 2420, 2960)),
}

# Where each plant meets the ground: the height in its scan at which the stem
# ends and the root begins. What lies below stays out of the film.
GROUND = {
    "f2v": 3240,
    "f9v": 3125,
    "f16v": 2955,
    "f25v": 2930,
    "f56r": 2745,
    "f3r": 2955,
    "f11v": 1850,
    "f33v": 3035,
    "f35v": 3175,
    "f93r": 3015,
    "f34v": 2990,
    "f46v": 2545,
    "f6v": 3150,
    "f17r": 2745,
    "f33r": 3035,
    "f40v": 2955,
    "f40v_b": 2795,
    "f39r": 2895,
    "f31v": 2700,
    "f14v": 3080,
    "f13r": 2850,
    "f38v": 3205,
    "f47v": 2680,
    "f55v": 2950,
    "f56v": 3010,
    "f87v": 2505,
    "f96r": 2880,
}

# Plants painted in pale washes close to the vellum's own colour need a lower
# bar for what counts as paint (the default is 15).
PAINT_BAR = {"f93r": 8, "f35v": 10, "f9v": 9, "f33r": 9, "f14v": 10, "f38v": 8, "f13r": 10}

# Patches to blank before cutting, for writing that touches a plant:
# plant -> list of (left, top, right, bottom).
ERASE: dict[str, list[tuple[int, int, int, int]]] = {
    "f9v": [
        (2005, 574, 2430, 660), (2070, 655, 2400, 705), (1630, 815, 1800, 890),
        (1630, 885, 1700, 915), (1795, 915, 1908, 975), (1598, 915, 1715, 1050),
        (1612, 1065, 1745, 1125), (1596, 1135, 1780, 1198), (1370, 860, 1625, 942),
        (1298, 3470, 1765, 3618),
        (1736, 680, 1792, 745), (1992, 858, 2140, 912),  # beside the top flower
        (1835, 560, 1872, 590), (2072, 690, 2108, 728), (1724, 868, 1795, 906),
    ],
    "f17r": [(2050, 3100, 2420, 3560)],
    "f33r": [(240, 752, 1690, 866)],
    "f40v_b": [(470, 2080, 690, 2215)],
    "f40v": [(1200, 2250, 1310, 2800)],  # the tips of the plant beside it
    "f47v": [(1100, 850, 1372, 1016), (1700, 850, 2000, 992), (2000, 850, 2400, 1030)],
    "f93r": [(1045, 402, 1092, 3609), (1045, 2620, 1135, 3480)],
    "f39r": [(140, 940, 2012, 1322), (2012, 1150, 2062, 1260), (140, 1322, 1870, 1500)],
    "f14v": [(900, 1085, 1270, 1235), (1330, 1085, 1872, 1232), (2075, 1085, 2800, 1200)],
    "f38v": [(350, 2380, 1965, 3050), (2105, 2380, 2770, 2960)],
    "f55v": [
        (850, 380, 1672, 900), (2240, 380, 2700, 860), (2150, 560, 2240, 860),
        (2160, 2530, 2700, 2700), (2125, 2700, 2700, 2990),
    ],
    "f56v": [
        (1250, 2090, 1840, 2330), (1250, 2330, 1885, 2420), (1250, 2420, 1925, 2520),
        (1250, 2520, 1975, 2620), (1250, 2620, 2025, 2900),
        (1250, 650, 1788, 728), (1250, 728, 1690, 830), (1250, 830, 1552, 900),
    ],
    "f87v": [(1250, 2265, 2045, 2760), (1250, 1950, 1440, 2265), (2300, 2330, 2960, 2760)],
}

def oval(x: int, y: int, across: int, down: int) -> list[tuple[int, int]]:
    """The outline of an oval, given its centre and its two half-widths."""
    turn = np.linspace(0, 2 * np.pi, 48, endpoint=False)
    return [(int(x + across * np.cos(angle)), int(y + down * np.sin(angle))) for angle in turn]


def stalk(points: list[tuple[int, int]], width: int) -> list[tuple[int, int]]:
    """The outline of a band of this width that follows a line through the points."""
    line = np.array(points, np.float64)
    along = np.gradient(line, axis=0)
    across = np.stack([-along[:, 1], along[:, 0]], axis=1)
    across *= width / 2 / np.linalg.norm(across, axis=1, keepdims=True)
    return [(int(x), int(y)) for x, y in np.vstack([line + across, (line - across)[::-1]])]


# Outlines to keep whole whatever their colour, for petals left unpainted or
# washed so thinly that they read as bare vellum, and for stems drawn as two
# faint pen lines: plant -> list of outlines.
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
        # The film opens close on the top of this plant, so what follows is
        # traced whole: the cut-out must lift off the page in one piece.
        [  # the top flower, washed in very pale blue, with its sepals
            (1880, 588), (1930, 578), (1978, 580), (2004, 596), (2010, 630), (2004, 672), (2030, 680),
            (2056, 690), (2068, 710), (2066, 738), (2044, 756), (2010, 764), (2030, 792), (2040, 826),
            (2034, 846), (2006, 854), (1978, 854), (1976, 884), (1960, 892), (1944, 876), (1940, 900),
            (1912, 900), (1904, 884), (1898, 908), (1880, 906), (1874, 880), (1850, 876), (1826, 872),
            (1812, 850), (1818, 815), (1838, 792), (1815, 780), (1800, 760), (1797, 735), (1804, 706),
            (1824, 692), (1846, 690), (1846, 650), (1854, 612),
        ],
        [  # the flower on the right
            (2392, 800), (2430, 784), (2472, 780), (2508, 794), (2530, 822), (2556, 838), (2560, 850),
            (2538, 868), (2534, 900), (2548, 908), (2578, 912), (2598, 934), (2612, 962), (2610, 984),
            (2580, 994), (2540, 996), (2512, 1004), (2536, 1048), (2550, 1092), (2544, 1128), (2516, 1150),
            (2470, 1158), (2438, 1146), (2424, 1120), (2400, 1130), (2370, 1140), (2335, 1140), (2308, 1124),
            (2300, 1090), (2315, 1045), (2342, 1005), (2362, 985), (2330, 972), (2308, 945), (2308, 900),
            (2330, 876), (2362, 872), (2384, 888), (2384, 840),
        ],
        [  # its sepals
            (2286, 1222), (2305, 1175), (2335, 1140), (2360, 1125), (2425, 1125), (2414, 1185), (2412, 1242),
            (2396, 1248), (2376, 1205), (2362, 1195), (2345, 1195), (2330, 1175), (2300, 1215),
        ],
        stalk(  # and its stem, down to the main stem
            [
                (2352, 1150), (2350, 1200), (2338, 1250), (2318, 1300), (2296, 1345), (2270, 1388), (2232, 1436),
                (2198, 1474), (2162, 1508), (2130, 1533), (2102, 1562), (2066, 1610), (2028, 1672), (2000, 1730),
                (1980, 1785), (1974, 1810),
            ],
            30,
        ),
        [  # the sepals of the flower on the left
            (1505, 1245), (1535, 1185), (1575, 1200), (1625, 1240), (1612, 1280), (1570, 1290), (1560, 1305),
            (1528, 1305), (1512, 1280),
        ],
        stalk(  # and its stem
            [
                (1562, 1262), (1590, 1300), (1632, 1350), (1672, 1400), (1706, 1445), (1733, 1478), (1755, 1515),
                (1780, 1560), (1812, 1610), (1835, 1650), (1862, 1695), (1890, 1740), (1917, 1790), (1930, 1815),
            ],
            42,
        ),
        [  # the main stem, from the top flower down
            (1912, 870), (1912, 1000), (1908, 1180), (1898, 1200), (1900, 1300), (1904, 1400), (1908, 1470),
            (1913, 1520), (1918, 1580), (1924, 1640), (1930, 1700), (1938, 1760), (1944, 1810), (1978, 1810),
            (1970, 1760), (1964, 1700), (1958, 1640), (1954, 1580), (1950, 1520), (1948, 1470), (1945, 1400),
            (1944, 1300), (1943, 1200), (1942, 1185), (1940, 1000), (1940, 870),
        ],
        [  # the upper petals of the flower at the foot of the opening view
            (1375, 1815), (1378, 1788), (1420, 1770), (1447, 1772), (1446, 1722), (1466, 1684), (1505, 1666),
            (1540, 1678), (1548, 1660), (1572, 1632), (1615, 1618), (1652, 1638), (1674, 1690), (1672, 1732),
            (1702, 1726), (1742, 1728), (1784, 1748), (1802, 1784), (1798, 1815),
        ],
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
    "f3r": [
        [  # the stem where it passes the writing
            (1915, 2300), (1850, 2400), (1790, 2450), (1725, 2500), (1650, 2550), (1602, 2600), (1590, 2700),
            (1690, 2700), (1702, 2600), (1790, 2550), (1852, 2500), (1900, 2450), (1937, 2400), (1987, 2300),
        ],
    ],
    "f14v": [oval(1970, 1200, 95, 105), oval(1770, 1335, 95, 70), oval(2090, 1360, 95, 65)],  # the curled flower heads
    "f38v": [[(1985, 2300), (2085, 2300), (2085, 3215), (1985, 3215)]],  # the trunk, two red lines
    "f16v": [  # the stems, drawn in pale pen with hardly any wash
        [
            (1962, 1250), (1958, 1800), (1950, 2200), (1938, 2600), (1925, 2960),
            (1995, 2960), (2002, 2600), (2012, 2200), (2022, 1800), (2038, 1250),
        ],
        [
            (2015, 1990), (2040, 1830), (2085, 1710), (2180, 1630), (2280, 1575),
            (2290, 1610), (2200, 1665), (2120, 1740), (2075, 1850), (2050, 1990),
        ],
        [(1790, 1940), (1880, 2010), (1950, 2110), (1970, 2200), (1940, 2210), (1915, 2130), (1850, 2050), (1775, 1975)],
        [
            (1730, 2520), (1800, 2570), (1855, 2650), (1885, 2800), (1895, 2960),
            (1855, 2960), (1848, 2800), (1822, 2680), (1770, 2605), (1715, 2555),
        ],
        [
            (2365, 2540), (2395, 2545), (2385, 2660), (2310, 2720), (2170, 2770), (2075, 2870), (2040, 2960),
            (2005, 2960), (2045, 2850), (2150, 2740), (2295, 2690), (2355, 2640),
        ],
    ],
}

# A single leaf saved as its own layer: plant -> the box that holds the leaf.
LEAVES = {"f2v": (813, 108, 2494, 2300)}

# A plant seen close: plant -> (top, bottom) of the stretch to save, and the
# scale to save it at. It must reach past the opening view in make_plate.py.
CLOSE = {"f9v": (574, 2200)}
CLOSE_SCALE = 0.9
PER_ROW = 8  # plants in a row of the contact sheet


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
        rows = slice(max(y0 - top, 0), max(y1 - top, 0))
        columns = slice(max(x0 - left, 0), max(x1 - left, 0))
        ink[rows, columns] = 0
        paint[rows, columns] = 0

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


def rooted(layer: np.ndarray, bounds: tuple[int, int, int, int], ground: int) -> tuple[np.ndarray, tuple[int, int, int, int]]:
    """Cut a plant off where it meets the ground, with a short fade below the line."""
    left, top, right, bottom = bounds
    end = min(bottom, ground + SINK)
    layer = layer[: end - top].copy()
    below = np.arange(top, end, dtype=np.float32) - ground
    layer[..., 3] = (layer[..., 3] * np.clip(1 - below / SINK, 0, 1)[:, None]).astype(np.uint8)
    return layer, (left, top, right, end)


def foot(layer: np.ndarray, ground: float) -> float:
    """Where the plant stands: the middle of what it shows just above the ground, 0 to 1."""
    alpha = layer[..., 3]
    line = int(alpha.shape[0] * ground)
    base = alpha[max(line - max(alpha.shape[0] // 40, 4), 0) : max(line, 1)]
    columns = base.sum(axis=0).astype(np.float64)
    if columns.sum() == 0:
        columns = alpha.sum(axis=0).astype(np.float64)
    return float((columns * np.arange(columns.size)).sum() / max(columns.sum(), 1) / columns.size)


def save(
    name: str,
    layer: np.ndarray,
    bounds: tuple[int, int, int, int],
    scale: float | None = None,
    ground: int | None = None,
    smaller: bool = False,
) -> dict:
    """Write a layer, shrunk to fit, and return its entry for the manifest."""
    line = 1.0 if ground is None else min(1.0, (ground - bounds[1]) / (bounds[3] - bounds[1]))
    if scale is None:
        scale = min(1.0, MAX_HEIGHT / layer.shape[0])
    if scale < 1:
        layer = cv2.resize(layer, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(LAYERS / f"{name}.png"), layer)
    copies = []
    for share in SMALLER if smaller else ():
        copy = cv2.resize(layer, None, fx=1 / share, fy=1 / share, interpolation=cv2.INTER_AREA)
        cv2.imwrite(str(LAYERS / f"{name}_{share}.png"), copy)
        copies.append(f"layers/garden/{name}_{share}.png")
    print(f"cut {name}: {layer.shape[1]}x{layer.shape[0]}")
    return {
        "file": f"layers/garden/{name}.png",
        "smaller": copies,
        "width": layer.shape[1],
        "height": layer.shape[0],
        "foot": round(foot(layer, line), 3),
        "ground": round(line, 3),
        "box": list(bounds),
    }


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
        if name in CLOSE:
            top, bottom = CLOSE[name]
            rows = layer[max(top - bounds[1], 0) : bottom - bounds[1]]
            stretch = (bounds[0], max(top, bounds[1]), bounds[2], min(bottom, bounds[3]))
            manifest[f"{name}_close"] = save(f"{name}_close", rows, stretch, CLOSE_SCALE)
        ground = GROUND.get(name)
        if ground is not None:
            layer, bounds = rooted(layer, bounds, ground)
        manifest[name] = save(name, layer, bounds, ground=ground, smaller=True)
        if name in LEAVES:
            leaf, bounds = cut(scan, LEAVES[name], [], PAINT_BAR.get(name, 15), largest_only=True)
            manifest[f"{name}_leaf"] = save(f"{name}_leaf", leaf, bounds)
    MANIFEST.write_text(json.dumps(dict(sorted(manifest.items())), indent=2) + "\n")

    plants = sorted(name for name in manifest if name in PLANTS)
    tiles = [on_colour(cv2.imread(str(LAYERS / f"{name}.png"), cv2.IMREAD_UNCHANGED), 700) for name in plants]
    for tile, name in zip(tiles, plants):
        cv2.putText(tile, name, (8, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2, cv2.LINE_AA)
    rows = []
    for start in range(0, len(tiles), PER_ROW):
        row = np.hstack([part for tile in tiles[start : start + PER_ROW] for part in (tile, np.full((700, 10, 3), 40, np.uint8))])
        rows.append(row)
    across = max(row.shape[1] for row in rows)
    rows = [cv2.copyMakeBorder(row, 0, 10, 0, across - row.shape[1], cv2.BORDER_CONSTANT, value=(40, 40, 40)) for row in rows]
    cv2.imwrite(str(SHEET / "cutouts.jpg"), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88])
    print(f"wrote {SHEET / 'cutouts.jpg'}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
