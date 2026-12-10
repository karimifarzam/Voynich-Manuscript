#!/usr/bin/env python3
"""Build the five bath shots: the figures as cut-outs, and the water they sit in.

Each shot is one stretch of a page. Three things are done to it:

1. The small ink marks on the chests and at the groin are painted out with
   the surrounding vellum. Nothing is added.
2. Each figure is cut out along its own outline, so that the film can let it
   drift a little, like a paper figure laid on the page. The place it leaves
   is filled from the water or the vellum next to it.
3. The page without the figures is written out as a short run of poses in
   which the painted water ripples slightly. Nothing else on the page moves.

A bather's outline is found from the page itself: the pen lines and the paint
divide the vellum into closed cells, and the cells along the line from her
head to her body, with the small cells that touch them (arms, hair), are her.
Where the pen is too faint to close the outline, it is traced by hand. Where
she stands on bare vellum, as the crowned women of f82r do, a loose outline
is drawn round her and the cut follows her own pen lines inside it.

The fourth shot has no bathers. It is the roundel of the Rosettes foldout
with thirteen blue rays, and its painted star is cut out so that the film
can turn it.

Usage:
    python3 scripts/fetch_sources.py f78r f75r f82r f84r 1006231
    python3 scripts/build_baths.py              # all five shots
    python3 scripts/build_baths.py crowns rose  # only these
    python3 scripts/build_baths.py --check      # also write check sheets to out/baths/

Writes the cut-outs and the water poses to public/layers/baths/<shot>/
(git-ignored) and src/baths.manifest.json, which tells the film where each
piece belongs. All coordinates are pixels in the full-size Yale scans.
Images: Beinecke Rare Book and Manuscript Library, Yale University.
"""
from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np

PROJECT = Path(__file__).resolve().parent.parent
SOURCE = PROJECT / "assets" / "source"
LAYERS = PROJECT / "public" / "layers" / "baths"
MANIFEST = PROJECT / "src" / "baths.manifest.json"
CHECK = PROJECT / "out" / "baths"
POSES = 23      # water poses in a shot; the film holds each for three frames
RIPPLE = 1.6    # how far the painted water wanders, in pixels

Point = tuple[float, float]
Box = tuple[int, int, int, int]


# Chest marks on the f78r pool: left, top, right, bottom.
POOL_MARKS: list[Box] = [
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


# ---------------------------------------------------------------------------
# The retouch
# ---------------------------------------------------------------------------

def luminance(image: np.ndarray) -> np.ndarray:
    return image.astype(np.float32) @ np.array([0.114, 0.587, 0.299], np.float32)


def paint_out(scan: np.ndarray, boxes: list[Box]) -> np.ndarray:
    """Replace the ink inside each box with the vellum around it.

    The fill has two parts, both taken from the page next to the mark: the
    tone is the average of the bare vellum round it, and the grain is lifted
    from the nearest stretch of bare vellum the mark's shape fits into. Lines
    that pass close by, outside the box, are left exactly as they are.
    """
    result = scan.copy()
    reach = 40  # how far round the box the page is read
    for left, top, right, bottom in boxes:
        x0, y0 = max(left - reach, 0), max(top - reach, 0)
        patch = result[y0 : bottom + reach, x0 : right + reach]
        colour = patch.astype(np.float32)
        lum = luminance(patch)
        around = luminance(cv2.medianBlur(patch, 31))
        ink = (lum < around - 10).astype(np.uint8)
        inside = np.zeros_like(ink)
        inside[top - 2 - y0 : bottom + 2 - y0, left - 2 - x0 : right + 2 - x0] = 1
        mask = cv2.dilate(ink * inside, np.ones((5, 5), np.uint8))

        # Bare vellum: no line on it and no paint. The dark flecks of the
        # skin's own grain count as bare; only strokes of the pen do not.
        lab = cv2.cvtColor(patch, cv2.COLOR_BGR2LAB).astype(np.float32)
        light = lab[..., 0] > np.percentile(lab[..., 0], 50)
        chroma = np.hypot(lab[..., 1] - np.median(lab[..., 1][light]), lab[..., 2] - np.median(lab[..., 2][light]))
        stroke = (lum < around - 18).astype(np.uint8)
        bare = (cv2.dilate(stroke, np.ones((5, 5), np.uint8)) == 0) & (chroma < 9)
        weight = bare.astype(np.float32)
        tone = np.zeros_like(colour)
        seen = np.full(lum.shape, 1e-4, np.float32)
        for step, sigma in enumerate((5, 14)):
            share = 0.02**step
            tone += share * cv2.GaussianBlur(colour * weight[..., None], (0, 0), sigma)
            seen += share * cv2.GaussianBlur(weight, (0, 0), sigma)
        tone /= seen[..., None]

        # Grain: the fine detail of the page, read from the nearest place
        # where the whole mark fits on bare vellum.
        detail = colour - cv2.GaussianBlur(colour, (0, 0), 2.5)
        rows, columns = np.nonzero(mask)
        grain = np.zeros_like(colour)
        if len(rows):
            best, fewest = (0, 0), None
            for distance in range(6, reach, 2):
                for turn in range(0, 360, 30):
                    dx = round(distance * np.cos(np.radians(turn)))
                    dy = round(distance * np.sin(np.radians(turn)))
                    from_rows, from_columns = rows + dy, columns + dx
                    if from_rows.min() < 0 or from_columns.min() < 0 or from_rows.max() >= lum.shape[0] or from_columns.max() >= lum.shape[1]:
                        continue
                    spoiled = int((~bare[from_rows, from_columns]).sum())
                    if fewest is None or spoiled < fewest:
                        best, fewest = (dx, dy), spoiled
                if fewest == 0:
                    break
            shifted = np.roll(detail * weight[..., None], (-best[1], -best[0]), axis=(0, 1))
            grain = shifted

        soft = cv2.GaussianBlur(mask.astype(np.float32), (0, 0), 1.2)[..., None]
        filled = np.clip(tone + grain, 0, 255)
        patch[:] = (colour * (1 - soft) + filled * soft).astype(np.uint8)
    return result


# The pool at the foot of f82r: eleven women, most of them crowned, in and
# round the green water. They stand on bare vellum, so each is given a loose
# outline that keeps her apart from her neighbours and from the labels.
CROWNED: tuple[tuple[Point, ...], ...] = (
    # 1: crowned, standing in a tub, one arm pointing at her label
    ((236, 2622), (352, 2622), (354, 2700), (338, 2734), (398, 2740), (436, 2704), (464, 2706), (464, 2746),
     (420, 2766), (342, 2792), (338, 2860), (324, 2900), (332, 2950), (334, 3004), (246, 3004), (238, 2962),
     (200, 2992), (126, 3000), (128, 2940), (174, 2860), (204, 2770), (226, 2700)),
    # 2: both arms raised, behind the reed
    ((862, 2706), (862, 2656), (900, 2638), (934, 2640), (954, 2608), (992, 2602), (1046, 2616), (1098, 2616), (1102, 2670), (1090, 2716),
     (1080, 2768), (1014, 2794), (1006, 2850), (1034, 2930), (1036, 2984), (944, 2990), (930, 2960), (926, 2856),
     (900, 2840), (896, 2760)),
    # 3: the tall one standing in the pool
    ((1278, 2716), (1300, 2696), (1380, 2696), (1408, 2720), (1412, 2790), (1440, 2812), (1476, 2850), (1476, 3040),
     (1420, 3066), (1300, 3066), (1264, 3044), (1274, 2990), (1278, 2800)),
    # 4: crowned, seated on the blue tub
    ((1800, 2728), (1905, 2728), (1940, 2770), (1946, 2836), (1990, 2840), (2020, 2862), (2032, 2896), (2032, 2976),
     (1978, 2976), (1984, 2930), (1990, 2906), (1976, 2898), (1950, 2896), (1950, 2960), (1975, 3020), (1980, 3075), (1900, 3085), (1895, 3145), (1830, 3145),
     (1825, 3085), (1800, 3070), (1795, 3012), (1726, 3012), (1728, 2970), (1750, 2910), (1778, 2850), (1788, 2840),
     (1790, 2760)),
    # 5: the small one who reaches for the sixth
    ((288, 3232), (352, 3228), (372, 3262), (372, 3306), (446, 3304), (452, 3342), (374, 3352), (372, 3384),
     (350, 3396), (348, 3466), (262, 3466), (262, 3360), (290, 3320)),
    # 6: under the tall crown, one hand raised
    ((362, 3130), (412, 3128), (430, 3082), (446, 3024), (540, 3024), (566, 3078), (590, 3120), (598, 3200), (650, 3290), (668, 3352),
     (640, 3372), (640, 3440), (600, 3452), (430, 3458), (404, 3400), (414, 3352), (452, 3346), (452, 3300),
     (420, 3296), (404, 3290), (398, 3240), (364, 3200)),
    # 7: the small head by the reed
    ((778, 3236), (846, 3232), (852, 3300), (836, 3318), (800, 3330), (776, 3322)),
    # 8: crowned and veiled in blue, holding up a ring
    ((852, 3140), (906, 3140), (912, 3090), (926, 3050), (972, 3050), (990, 3120), (1050, 3140), (1080, 3200), (1088, 3300),
     (1082, 3360), (1078, 3396), (920, 3396), (914, 3340), (900, 3262), (870, 3250), (852, 3200)),
    # 9, 10, 11: the three heads at the pool's edge
    ((1254, 3200), (1300, 3186), (1352, 3192), (1362, 3250), (1352, 3292), (1300, 3300), (1262, 3290)),
    ((1432, 3190), (1470, 3176), (1530, 3180), (1556, 3230), (1552, 3290), (1505, 3306), (1462, 3300), (1440, 3262)),
    ((1622, 3160), (1700, 3158), (1722, 3190), (1722, 3262), (1712, 3296), (1700, 3296), (1640, 3262), (1628, 3240)),
)


@dataclass(frozen=True)
class Figure:
    head: Point
    body: Point
    # Traced by hand where the pen is too faint to close the outline. It only
    # has to be right where the figure meets bare vellum: water is left out.
    outline: tuple[Point, ...] = ()
    # A figure that carries paint of its own (a blue veil) keeps it: blue
    # inside her outline is not water.
    painted: bool = False
    # Drawn loosely round a figure that stands on bare vellum, only to keep
    # her apart from the writing and the drawings next to her. The cut then
    # follows her own pen lines inside it.
    loose: bool = False


@dataclass(frozen=True)
class Shot:
    scan: str
    view: Box                # the stretch of the page the shot covers
    marks: list[Box]         # chest marks to paint out
    figures: list[Figure]
    leave: tuple[Box, ...] = ()                  # stretches of the page that belong to no figure
    together: tuple[tuple[int, int], ...] = ()   # (a, b): figure b is cut as part of figure a
    star: Point | None = None                    # the hub of a painted star that is cut out to turn


def upright(heads: list[Point], drop: float, outlines: dict[int, tuple[Point, ...]] | None = None) -> list[Figure]:
    """Figures standing in the water: the body is straight below the head.
    `outlines` gives a hand-traced outline for some of them, by number from 1."""
    outlines = outlines or {}
    return [
        Figure(head, (head[0] + 8, head[1] + drop), outlines.get(number, ()))
        for number, head in enumerate(heads, start=1)
    ]


SHOTS: dict[str, Shot] = {
    "pool": Shot(
        scan="f78r_1006214.png",
        view=(900, 1150, 2560, 2110),
        marks=POOL_MARKS,
        figures=[
            Figure((1425, 1379), (1390, 1530)),
            Figure((1584, 1371), (1607, 1530)),
            Figure((1762, 1387), (1824, 1546)),
            Figure((2022, 1445), (2080, 1584)),
            Figure((1545, 1701), (1623, 1763)),
            Figure((1747, 1704), (1855, 1755)),
            Figure((1421, 1778), (1468, 1840)),
        ],
        leave=((1560, 1260, 1605, 1314),),   # the rim of the pool above the second head
    ),
    "slide": Shot(
        scan="f75r_1006208.png",
        view=(330, 140, 2230, 2030),
        marks=[
            (1299, 506, 1330, 537),
            (1275, 721, 1300, 751),
            (1275, 947, 1308, 970),
            (1249, 963, 1269, 979),
            (1251, 1099, 1277, 1127),
            (1361, 1487, 1369, 1495),
            (1765, 1324, 1785, 1353),
            (1747, 1333, 1757, 1343),
        ],
        figures=[
            Figure((1285, 440), (1305, 545)),
            Figure((1272, 655), (1295, 765)),
            Figure((1250, 890), (1285, 965)),
            Figure((1262, 1045), (1280, 1120)),
            Figure((1270, 1195), (1290, 1270)),
            Figure((1265, 1425), (1350, 1560)),   # the one plunging in
            Figure(                               # seated on the rim
                (1765, 1255), (1775, 1350),
                ((1712, 1236), (1724, 1220), (1748, 1211), (1778, 1212), (1798, 1226), (1810, 1256), (1812, 1278),
                 (1836, 1306), (1856, 1338), (1866, 1362), (1860, 1382), (1846, 1396), (1836, 1412), (1822, 1436),
                 (1812, 1462), (1770, 1468), (1740, 1462), (1716, 1494), (1678, 1500), (1670, 1482), (1700, 1446),
                 (1724, 1416), (1742, 1398), (1738, 1372), (1742, 1352), (1734, 1340), (1746, 1318), (1752, 1306),
                 (1738, 1296), (1728, 1280), (1730, 1262), (1716, 1252)),
            ),
            Figure((1665, 1860), (1670, 1960)),   # in the basin below
        ],
    ),
    "crowns": Shot(
        scan="f82r_1006222.png",
        view=(90, 2500, 2240, 3570),
        marks=[
            (291, 2780, 311, 2820),    # 1, chest
            (279, 2899, 292, 2931),    # 1, groin
            (918, 2784, 946, 2832),    # 2
            (1312, 2844, 1350, 2896),  # 3, chest
            (1303, 2948, 1332, 3034),  # 3, groin
            (1832, 2889, 1866, 2937),  # 4
            (338, 3346, 356, 3373),    # 5
            (482, 3246, 510, 3288),    # 6
            (520, 3250, 550, 3270),
            (970, 3264, 1000, 3308),   # 8, chest
            (966, 3350, 996, 3413),    # 8, groin
            (1481, 3274, 1503, 3301),  # 10
        ],
        figures=[
            Figure((300, 2715), (285, 2900), CROWNED[0], loose=True),
            Figure((935, 2715), (950, 2900), CROWNED[1], loose=True),
            Figure((1350, 2760), (1330, 2950), CROWNED[2], loose=True),
            Figure((1850, 2800), (1890, 2980), CROWNED[3], loose=True),
            Figure((345, 3285), (330, 3400), CROWNED[4], loose=True),
            Figure((470, 3190), (490, 3330), CROWNED[5], loose=True),
            Figure((815, 3275), (815, 3300), CROWNED[6], loose=True),
            Figure((975, 3200), (985, 3320), CROWNED[7], loose=True, painted=True),
            Figure((1310, 3245), (1312, 3270), CROWNED[8], loose=True),
            Figure((1480, 3230), (1490, 3270), CROWNED[9], loose=True),
            Figure((1660, 3200), (1672, 3262), CROWNED[10], loose=True),
        ],
    ),
    # The Rosettes foldout, upper middle: the roundel with thirteen blue rays.
    # No bathers; its star is cut out so that it can turn.
    "rose": Shot(
        scan="img_1006231.png",
        view=(2280, 260, 6640, 2740),
        marks=[],
        figures=[],
        star=(4407, 1275),
    ),
    "arcade": Shot(
        scan="f84r_1006226.png",
        view=(130, 130, 2400, 1190),
        marks=[
            (297, 638, 319, 669),
            (329, 645, 339, 655),
            (473, 585, 499, 615),
            (558, 580, 577, 606),
            (1005, 632, 1031, 660),
            (1371, 643, 1392, 671),
            (1343, 650, 1353, 660),
            (1711, 621, 1733, 648),
            (1691, 637, 1701, 647),
            (2007, 620, 2027, 647),
            (1993, 633, 2003, 643),
            (2268, 600, 2292, 630),
            (2248, 610, 2258, 620),
        ],
        figures=upright(
            [(327, 548), (466, 513), (583, 507), (751, 519), (868, 536), (1036, 548),
             (1147, 560), (1385, 554), (1507, 548), (1711, 548), (2001, 542), (2275, 530)],
            drop=125.0,
            outlines={
                5: ((800, 602), (804, 572), (820, 536), (848, 506), (884, 489), (904, 500), (903, 530), (899, 560),
                    (893, 586), (906, 596), (940, 592), (974, 593), (986, 606), (976, 620), (940, 620), (906, 624),
                    (886, 634), (872, 662), (870, 700), (852, 738), (834, 732), (844, 690), (850, 650), (846, 616),
                    (832, 602)),
                10: ((1670, 510), (1698, 493), (1744, 497), (1776, 524), (1784, 564), (1772, 596), (1800, 594),
                     (1802, 624), (1778, 640), (1792, 690), (1786, 732), (1760, 754), (1700, 762), (1654, 750),
                     (1652, 700), (1684, 642), (1690, 606), (1680, 586), (1668, 552)),
                11: ((1966, 502), (1998, 484), (2060, 490), (2092, 528), (2092, 584), (2108, 600), (2112, 640),
                     (2106, 700), (2116, 746), (2060, 772), (2010, 752), (1992, 700), (1988, 640), (1976, 602),
                     (1964, 560)),
                12: ((2242, 494), (2288, 482), (2328, 506), (2346, 548), (2340, 578), (2330, 590), (2352, 612),
                     (2362, 660), (2360, 716), (2340, 752), (2300, 762), (2262, 756), (2236, 744), (2228, 700),
                     (2238, 650), (2232, 612), (2246, 588), (2238, 552), (2240, 512)),
            },
        ),
        leave=((1568, 470, 1640, 665),),   # the post beside the ninth figure
        together=((4, 5),),                # the fifth leans on the fourth; no line parts them
    ),
}


# ---------------------------------------------------------------------------
# Cutting the bathers out
# ---------------------------------------------------------------------------

BODY_MAX = 45000   # a closed cell larger than this is not a body: the outline has leaked
SMALL_MAX = 7000   # arms, hair and the like: cells this small join the body they touch
REACH = 105        # ... if they lie within this distance of the line from head to body
HAT = 62           # hair and head-dress are looked for this far round the head
SEAL = 7           # half the widest gap in a pen line that still holds the vellum out
SPECK = 30         # ink smaller than this is the skin's own grain, not a pen line


def round_brush(size: int) -> np.ndarray:
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (size, size))


def read_page(view: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Where the page carries water (green or blue paint) and where it carries pen."""
    lab = cv2.cvtColor(view, cv2.COLOR_BGR2LAB).astype(np.float32)
    bare = lab[..., 0] > np.percentile(lab[..., 0], 60)
    green = lab[..., 1] - np.median(lab[..., 1][bare]) < -5
    blue = lab[..., 2] - np.median(lab[..., 2][bare]) < -9
    water = cv2.morphologyEx((green | blue).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    pen = (luminance(view) < luminance(cv2.medianBlur(view, 31)) - 13).astype(np.uint8)
    return water, pen


def away_from(across: np.ndarray, down: np.ndarray, figure: Figure) -> np.ndarray:
    """Distance of each point from the line that runs from head to body."""
    along_x, along_y = figure.body[0] - figure.head[0], figure.body[1] - figure.head[1]
    share = ((across - figure.head[0]) * along_x + (down - figure.head[1]) * along_y) / (along_x**2 + along_y**2)
    share = np.clip(share, 0, 1)
    return np.hypot(across - figure.head[0] - share * along_x, down - figure.head[1] - share * along_y)


def green_of(view: np.ndarray) -> np.ndarray:
    """Where the page carries the green of a pool."""
    lab = cv2.cvtColor(view, cv2.COLOR_BGR2LAB).astype(np.float32)
    bare = lab[..., 0] > np.percentile(lab[..., 0], 60)
    return (lab[..., 1] - np.median(lab[..., 1][bare]) < -5).astype(np.uint8)


def within(loose: np.ndarray, pen: np.ndarray, water: np.ndarray, figure: Figure, origin: tuple[int, int]) -> np.ndarray:
    """The figure drawn inside a loose outline. The bare vellum that can be
    reached from the outline without crossing a pen line or water is not
    hers; the rest is, out to the far side of her lines. A gap in a line
    narrower than twice SEAL does not let the vellum in. Where the outline
    itself cuts across her (at the water she stands in), she ends there."""
    left, top = origin
    count, parts, stats, _ = cv2.connectedComponentsWithStats(pen & loose, connectivity=8)
    strokes = np.isin(parts, 1 + np.flatnonzero(stats[1:, cv2.CC_STAT_AREA] >= SPECK)).astype(np.uint8)
    walls = cv2.dilate(strokes | (water & loose), round_brush(2 * SEAL + 1))
    free = (loose & (1 - walls)).astype(np.uint8)
    count, parts = cv2.connectedComponents(free, connectivity=4)
    # The vellum along the line from her head to her body is her own skin.
    skin = set()
    for share in np.linspace(0, 1, 25):
        x = int(round(figure.head[0] + share * (figure.body[0] - figure.head[0]) - left))
        y = int(round(figure.head[1] + share * (figure.body[1] - figure.head[1]) - top))
        skin.add(int(parts[y, x]))
    edge = loose & (1 - cv2.erode(loose, round_brush(7)))
    reached = set(np.unique(parts[(edge > 0) & (parts > 0)]).tolist()) - skin
    hers = (loose & ~np.isin(parts, sorted(reached))).astype(np.uint8)
    # Back from the widened lines to the far side of the lines themselves.
    inside = cv2.erode(cv2.copyMakeBorder(hers, 20, 20, 20, 20, cv2.BORDER_CONSTANT, value=0), round_brush(2 * (SEAL - 3) + 1))[20:-20, 20:-20]
    return np.where(edge > 0, hers, inside).astype(np.uint8) & loose


def cut_out(view: np.ndarray, origin: tuple[int, int], shot: Shot) -> list[np.ndarray]:
    """One mask for each figure: 1 where the page belongs to her. A figure
    that is cut together with another has an empty mask of her own."""
    left, top = origin
    figures = shot.figures
    if not figures:
        return []
    height, width = view.shape[:2]
    water, pen = read_page(view)
    open_water = cv2.morphologyEx(water, cv2.MORPH_OPEN, round_brush(9))
    walls = cv2.dilate(np.maximum(water, pen), np.ones((3, 3), np.uint8))
    count, cells, stats, centres = cv2.connectedComponentsWithStats((walls == 0).astype(np.uint8), connectivity=4)
    area = stats[:, cv2.CC_STAT_AREA]
    traced = [bool(figure.outline) for figure in figures]

    # The cells along each figure's line from head to body are hers.
    owner = np.full(count, -1)
    for number, figure in enumerate(figures):
        if traced[number]:
            continue
        for share in np.linspace(0, 1, 9):
            x = int(round(figure.head[0] + share * (figure.body[0] - figure.head[0]) - left))
            y = int(round(figure.head[1] + share * (figure.body[1] - figure.head[1]) - top))
            cell = cells[y, x]
            if cell and area[cell] <= BODY_MAX and owner[cell] < 0:
                owner[cell] = number

    # Small cells that touch a figure join her, if she is the nearest.
    distance = np.stack(
        [away_from(centres[:, 0] + left, centres[:, 1] + top, figure) for figure in figures], axis=1
    )
    distance[:, traced] = np.inf
    nearest = distance.argmin(axis=1)
    for _ in range(4):
        grew = False
        for number in range(len(figures)):
            if traced[number]:
                continue
            around = cv2.dilate((owner[cells] == number).astype(np.uint8), round_brush(13))
            for cell in np.unique(cells[(around > 0) & (cells > 0)]):
                if owner[cell] < 0 and area[cell] <= SMALL_MAX and nearest[cell] == number and distance[cell, number] <= REACH:
                    owner[cell] = number
                    grew = True
        if not grew:
            break

    down, across = np.mgrid[0:height, 0:width]
    hatching = cv2.GaussianBlur(pen.astype(np.float32), (0, 0), 4) > 0.2
    masks: list[np.ndarray] = []
    for number, figure in enumerate(figures):
        if traced[number]:
            masks.append(np.zeros((height, width), np.uint8))
            continue
        hers = (owner[cells] == number).astype(np.uint8)
        # Hair and head-dress are drawn with close strokes that leave no cells
        # of their own: take the hatched patches round the head that touch her.
        near_head = np.hypot(across + left - figure.head[0], down + top - figure.head[1]) < HAT
        patches, patch = cv2.connectedComponents((hatching & near_head & (water == 0)).astype(np.uint8))
        touching = np.unique(patch[(cv2.dilate(hers, round_brush(7)) > 0) & (patch > 0)])
        hers |= np.isin(patch, touching).astype(np.uint8)
        hers = cv2.morphologyEx(hers, cv2.MORPH_CLOSE, round_brush(9))
        outlines, _ = cv2.findContours(hers, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        whole = np.zeros_like(hers)
        cv2.drawContours(whole, outlines, -1, 1, -1)
        whole[(open_water > 0) & (hers == 0)] = 0   # water seen through the crook of an arm stays water
        masks.append(cv2.dilate(whole, round_brush(7)))  # out to the far side of her outline

    taken = np.zeros((height, width), np.uint8)
    for mask in masks:
        taken |= mask
    green = cv2.morphologyEx(green_of(view), cv2.MORPH_OPEN, round_brush(9))
    for number, figure in enumerate(figures):
        if not traced[number]:
            continue
        points = np.array([[x - left, y - top] for x, y in figure.outline], np.int32)
        whole = np.zeros((height, width), np.uint8)
        cv2.fillPoly(whole, [points], 1)
        if figure.loose:
            whole = within(whole, pen, open_water, figure, origin)
        whole[(green if figure.painted else open_water) > 0] = 0
        whole[taken > 0] = 0
        whole = cv2.morphologyEx(whole, cv2.MORPH_OPEN, round_brush(5))
        masks[number] = whole
        taken |= whole

    for first, second in shot.together:
        masks[first - 1] |= masks[second - 1]
        masks[second - 1][:] = 0
    for mask in masks:
        for x0, y0, x1, y1 in shot.leave:
            mask[y0 - top : y1 - top, x0 - left : x1 - left] = 0
        # One piece of paper each: stray specks are dropped.
        count, parts, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
        if count > 2:
            mask[parts != 1 + stats[1:, cv2.CC_STAT_AREA].argmax()] = 0
    return masks


STAR_REACH = 545   # the star's points end within this distance of its hub


def star_of(view: np.ndarray, origin: tuple[int, int], hub: Point) -> np.ndarray:
    """The painted star round a hub: its blue rays and the gold between
    them, out to the far side of the line drawn round it."""
    lab = cv2.cvtColor(view, cv2.COLOR_BGR2LAB).astype(np.float32)
    bare = lab[..., 0] > np.percentile(lab[..., 0], 60)
    yellow = lab[..., 2] - np.median(lab[..., 2][bare])
    blue = yellow < -9
    gold = (yellow > 6) & (lab[..., 0] < np.median(lab[..., 0][bare]) - 4)
    paint = cv2.morphologyEx((blue | gold).astype(np.uint8), cv2.MORPH_OPEN, round_brush(7))
    down, across = np.mgrid[0 : view.shape[0], 0 : view.shape[1]]
    away = np.hypot(across + origin[0] - hub[0], down + origin[1] - hub[1])
    paint[away > STAR_REACH + 40] = 0
    count, parts, stats, _ = cv2.connectedComponentsWithStats(paint, connectivity=8)
    farthest = np.zeros(count)
    np.maximum.at(farthest, parts.ravel(), away.ravel())
    rays = [part for part in range(1, count) if farthest[part] < STAR_REACH and stats[part, cv2.CC_STAT_AREA] > 400]
    star = cv2.morphologyEx(np.isin(parts, rays).astype(np.uint8), cv2.MORPH_CLOSE, round_brush(25))
    outlines, _ = cv2.findContours(star, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    whole = np.zeros_like(star)
    cv2.drawContours(whole, [max(outlines, key=cv2.contourArea)], -1, 1, -1)
    return cv2.dilate(whole, round_brush(9))


def without(view: np.ndarray, masks: list[np.ndarray]) -> np.ndarray:
    """The page with the figures lifted off: where they were is filled from
    the water or vellum next to them."""
    gone = np.zeros(view.shape[:2], np.uint8)
    for mask in masks:
        gone |= mask
    gone = cv2.dilate(gone, round_brush(5))
    # The fill is read from water and vellum only, not from pen lines.
    pen = cv2.dilate(read_page(view)[1], np.ones((5, 5), np.uint8))
    kept = ((gone == 0) & (pen == 0)).astype(np.float32)
    colour = view.astype(np.float32)
    total = np.zeros_like(colour)
    seen = np.full(view.shape[:2], 1e-7, np.float32)
    for step, sigma in enumerate((3, 9, 30, 100)):
        share = 0.02**step
        total += share * cv2.GaussianBlur(colour * kept[..., None], (0, 0), sigma)
        seen += share * cv2.GaussianBlur(kept, (0, 0), sigma)
    filled = total / seen[..., None]
    soft = cv2.GaussianBlur(gone.astype(np.float32), (0, 0), 1.0)[..., None]
    return np.clip(colour * (1 - soft) + filled * soft, 0, 255).astype(np.uint8)


def piece(view: np.ndarray, mask: np.ndarray) -> tuple[np.ndarray, Box]:
    """A figure as a picture with a soft edge, and where it sits in the view."""
    rows, columns = np.nonzero(mask)
    pad = 6
    x0, y0 = max(columns.min() - pad, 0), max(rows.min() - pad, 0)
    x1, y1 = min(columns.max() + pad + 1, mask.shape[1]), min(rows.max() + pad + 1, mask.shape[0])
    alpha = cv2.GaussianBlur(mask[y0:y1, x0:x1].astype(np.float32), (0, 0), 1.0)
    cut = np.dstack([view[y0:y1, x0:x1], np.clip(alpha * 255, 0, 255).astype(np.uint8)])
    return cut, (int(x0), int(y0), int(x1), int(y1))


# ---------------------------------------------------------------------------
# The water
# ---------------------------------------------------------------------------


def painted(view: np.ndarray) -> np.ndarray:
    """Where the page carries paint (the green and blue water), from 0 to 1."""
    lab = cv2.cvtColor(view, cv2.COLOR_BGR2LAB).astype(np.float32)
    bare = lab[..., 0] > np.percentile(lab[..., 0], 60)
    chroma = np.hypot(lab[..., 1] - np.median(lab[..., 1][bare]), lab[..., 2] - np.median(lab[..., 2][bare]))
    paint = cv2.morphologyEx((chroma > 14).astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    return cv2.GaussianBlur(paint.astype(np.float32), (0, 0), 3)


def ripple(view: np.ndarray, paint: np.ndarray, random: np.random.Generator) -> np.ndarray:
    """The view with its paint moved by a slow random drift, different in
    every pose. Bare vellum and the writing do not move."""
    height, width = paint.shape
    small = (height // 8 + 1, width // 8 + 1)
    drift = np.zeros((height, width, 2), np.float32)
    for axis in range(2):
        noise = cv2.GaussianBlur(random.standard_normal(small).astype(np.float32), (0, 0), 2.2)
        noise *= RIPPLE / float(noise.std())
        drift[..., axis] = cv2.resize(noise, (width, height), interpolation=cv2.INTER_CUBIC) * paint
    down, across = np.mgrid[0:height, 0:width].astype(np.float32)
    return cv2.remap(view, across - drift[..., 0], down - drift[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


# ---------------------------------------------------------------------------
# Check sheets
# ---------------------------------------------------------------------------


def check_sheets(name: str, shot: Shot, before: np.ndarray, after: np.ndarray, masks: list[np.ndarray], plate: np.ndarray) -> None:
    CHECK.mkdir(parents=True, exist_ok=True)
    left, top = shot.view[0], shot.view[1]

    # Each figure's cut, tinted, with its number.
    marked = after.copy()
    tints = np.random.default_rng(3).integers(0, 255, (len(masks), 3))
    for number, (figure, mask) in enumerate(zip(shot.figures, masks)):
        marked[mask > 0] = (0.55 * marked[mask > 0] + 0.45 * tints[number]).astype(np.uint8)
        outlines, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        cv2.drawContours(marked, outlines, -1, (0, 0, 255), 2)
        where = (int(figure.head[0] - left) - 12, int(figure.head[1] - top) - 50)
        cv2.putText(marked, str(number + 1), where, cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 0, 0), 3)
    cv2.imwrite(str(CHECK / f"{name}_figures.jpg"), marked, [cv2.IMWRITE_JPEG_QUALITY, 88])
    cv2.imwrite(str(CHECK / f"{name}_plate.jpg"), plate, [cv2.IMWRITE_JPEG_QUALITY, 88])

    # The retouch, mark by mark: before above, after below, three times size.
    pairs = []
    for x0, y0, x1, y1 in shot.marks:
        centre_x, centre_y = (x0 + x1) // 2 - left, (y0 + y1) // 2 - top
        window = (slice(max(centre_y - 45, 0), centre_y + 45), slice(max(centre_x - 45, 0), centre_x + 45))
        pair = np.vstack([before[window], after[window]])
        pair = cv2.resize(pair, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
        pairs.append(cv2.copyMakeBorder(pair, 0, 540 - pair.shape[0], 0, 276 - pair.shape[1], cv2.BORDER_CONSTANT, value=(255, 255, 255)))
    if pairs:
        per_row = 7
        while len(pairs) % per_row:
            pairs.append(np.full_like(pairs[0], 255))
        sheet = np.vstack([np.hstack(pairs[start : start + per_row]) for start in range(0, len(pairs), per_row)])
        cv2.imwrite(str(CHECK / f"{name}_retouch.jpg"), sheet, [cv2.IMWRITE_JPEG_QUALITY, 88])


# ---------------------------------------------------------------------------


def build(name: str, shot: Shot, check: bool) -> dict:
    scan = cv2.imread(str(SOURCE / shot.scan))
    if scan is None:
        sys.exit(f"missing {SOURCE / shot.scan}; run scripts/fetch_sources.py first")
    left, top, right, bottom = shot.view
    before = scan[top:bottom, left:right]
    after = paint_out(scan, shot.marks)[top:bottom, left:right]
    masks = cut_out(after, (left, top), shot)
    star = star_of(after, (left, top), shot.star) if shot.star else None
    plate = without(after, masks + ([star] if star is not None else []))

    folder = LAYERS / name
    folder.mkdir(parents=True, exist_ok=True)
    for stale in folder.glob("*"):
        stale.unlink()

    figures = []
    cut_with_another = {second for _, second in shot.together}
    for number, (figure, mask) in enumerate(zip(shot.figures, masks), start=1):
        if number in cut_with_another:
            continue
        if not mask.any():
            sys.exit(f"{name}: nothing was cut for figure {number}")
        cut, (x0, y0, x1, y1) = piece(after, mask)
        file = folder / f"figure_{number:02d}.png"
        cv2.imwrite(str(file), cut)
        figures.append({
            "file": f"layers/baths/{name}/{file.name}",
            "box": [left + x0, top + y0, left + x1, top + y1],
            "pivot": [round(figure.body[0]), round(figure.body[1])],
        })

    turning = []
    if star is not None:
        cut, (x0, y0, x1, y1) = piece(after, star)
        file = folder / "star.png"
        cv2.imwrite(str(file), cut)
        turning.append({
            "file": f"layers/baths/{name}/{file.name}",
            "box": [left + x0, top + y0, left + x1, top + y1],
            "pivot": [round(shot.star[0]), round(shot.star[1])],
        })

    # A page with bathers is written as a run of poses in which its water
    # ripples. The page of the star has no water: it is written once.
    paint = painted(plate)
    random = np.random.default_rng(408)
    water = []
    for index in range(POSES if shot.figures else 1):
        file = folder / f"water_{index:02d}.jpg"
        pose = ripple(plate, paint, random) if shot.figures else plate
        cv2.imwrite(str(file), pose, [cv2.IMWRITE_JPEG_QUALITY, 90])
        water.append(f"layers/baths/{name}/{file.name}")

    if check:
        check_sheets(name, shot, before, after, masks, plate)
    print(f"{name}: {len(figures)} figures, {len(water)} water poses, {right - left}x{bottom - top}")
    return {"box": [left, top, right, bottom], "water": water, "figures": figures, "turning": turning}


def main() -> int:
    arguments = sys.argv[1:]
    check = "--check" in arguments
    names = [argument for argument in arguments if not argument.startswith("--")] or list(SHOTS)
    unknown = [name for name in names if name not in SHOTS]
    if unknown:
        sys.exit(f"unknown shot: {', '.join(unknown)}; the shots are {', '.join(SHOTS)}")
    manifest = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    for name in names:
        manifest[name] = build(name, SHOTS[name], check)
    MANIFEST.write_text(json.dumps({name: manifest[name] for name in SHOTS if name in manifest}, indent=2) + "\n")
    print(f"wrote {MANIFEST}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
