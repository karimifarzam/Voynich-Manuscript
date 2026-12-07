#!/usr/bin/env python3
"""Build the five bath shots: the figures as cut-outs, and the water they sit in.

Each shot is one stretch of a bath page. Three things are done to it:

1. The small ink marks on the chests are painted out with the surrounding
   vellum. Nothing is added.
2. Each figure is cut out along its own outline, so that the film can let it
   drift a little, like a paper figure laid on the page. The place it leaves
   is filled from the water or the vellum next to it.
3. The page without the figures is written out as a short run of poses in
   which the painted water ripples slightly. Nothing else on the page moves.

A bather's outline is found from the page itself: the pen lines and the paint
divide the vellum into closed cells, and the cells along the line from her
head to her body, with the small cells that touch them (arms, hair), are her.
Where the pen is too faint to close the outline, it is traced by hand, and so
are the animals of the fourth shot.

Usage:
    python3 scripts/fetch_sources.py f78r f75r f79v f75v f84r
    python3 scripts/build_baths.py              # all five shots
    python3 scripts/build_baths.py animals row  # only these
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


# The pool at the foot of f79v. A woman stands in the mouth of a great fish;
# four beasts are in the water and beside it. All five outlines are traced.
NYMPH_IN_THE_FISH: tuple[Point, ...] = (
    # her hair and head
    (908, 2888), (918, 2876), (934, 2870), (952, 2871), (968, 2877), (981, 2893), (990, 2912), (993, 2932),
    (991, 2952), (984, 2968), (982, 2986), (994, 2999), (1003, 3024), (1010, 3042),
    # down her far arm to the hand, and up its inner side
    (1006, 3060), (1003, 3084), (1003, 3104), (1002, 3128), (998, 3142), (984, 3146), (966, 3146), (950, 3143),
    (943, 3130), (945, 3114), (958, 3108), (966, 3104), (971, 3084), (974, 3060), (971, 3038), (962, 3029),
    (953, 3024), (944, 3027),
    # down her side into the fish's mouth
    (942, 3048), (938, 3072), (938, 3100), (934, 3122), (930, 3137), (930, 3150), (929, 3166), (925, 3178),
    # along the fish's back to its tail
    (920, 3191), (909, 3208), (914, 3222), (919, 3240), (911, 3254), (909, 3268), (919, 3273), (932, 3280),
    (942, 3284), (965, 3282), (988, 3278), (1010, 3261), (1034, 3245), (1055, 3237), (1070, 3239), (1110, 3241),
    (1134, 3245), (1180, 3249), (1205, 3245), (1219, 3234), (1231, 3222), (1246, 3203), (1262, 3184),
    # round the tail fin
    (1280, 3167), (1300, 3156), (1318, 3151), (1334, 3150), (1346, 3158), (1357, 3181), (1367, 3204), (1371, 3226),
    (1366, 3236), (1380, 3250), (1378, 3262), (1368, 3272), (1344, 3280), (1318, 3284), (1280, 3281), (1257, 3284),
    (1227, 3288), (1205, 3293), (1199, 3300), (1199, 3320), (1196, 3330),
    # back along the belly to the head
    (1174, 3338), (1142, 3341), (1112, 3340), (1092, 3344), (1058, 3349), (1034, 3351), (1008, 3357), (982, 3364),
    (957, 3364), (918, 3360), (878, 3356), (875, 3318), (872, 3296), (846, 3298), (831, 3295), (820, 3292),
    (808, 3272), (804, 3245), (794, 3244), (782, 3240), (776, 3230), (777, 3218), (787, 3214), (782, 3190),
    (784, 3155), (797, 3116), (804, 3097), (812, 3093),
    # up her near side, and out along the arm that reaches for the pipe
    (826, 3090), (831, 3081), (836, 3071), (848, 3052), (851, 3038), (856, 3020), (862, 3008), (872, 2996),
    (877, 2990), (863, 2979), (845, 2969), (822, 2966), (812, 2968), (812, 2940), (822, 2937), (842, 2942),
    (859, 2950), (880, 2962), (885, 2958), (887, 2940), (889, 2915), (899, 2900),
)
FOUR_FOOTED: tuple[Point, ...] = (
    (1198, 3378), (1212, 3384), (1210, 3400), (1200, 3425), (1182, 3448), (1176, 3470), (1186, 3490), (1202, 3500),
    (1204, 3514), (1192, 3528), (1178, 3524), (1166, 3500), (1152, 3486), (1146, 3500), (1148, 3530), (1142, 3550),
    (1118, 3552), (1112, 3536), (1122, 3520), (1118, 3496), (1100, 3492), (1060, 3486), (1034, 3482), (1034, 3500),
    (1024, 3516), (1030, 3526), (1046, 3530), (1046, 3546), (1026, 3552), (1006, 3546), (1004, 3560), (988, 3562),
    (980, 3550), (984, 3530), (988, 3506), (978, 3490), (966, 3486), (964, 3520), (958, 3536), (948, 3552),
    (958, 3566), (944, 3572), (930, 3560), (922, 3556), (906, 3558), (896, 3548), (902, 3528), (916, 3516),
    (932, 3506), (938, 3484), (946, 3466), (968, 3456), (990, 3452), (1010, 3440), (1040, 3431), (1080, 3428),
    (1120, 3432), (1140, 3424), (1156, 3400), (1180, 3388),
)
# The pink beast is left bare in the green of the pool: its outline only has
# to keep clear of everything else, and the water inside it is left out.
PINK_BEAST: tuple[Point, ...] = (
    (2208, 3108), (2262, 3092), (2300, 3078), (2328, 3066), (2362, 3066), (2400, 3084), (2424, 3110), (2430, 3160),
    (2426, 3190), (2416, 3230), (2392, 3244), (2340, 3244), (2310, 3220), (2270, 3212), (2240, 3200), (2214, 3200),
    (2206, 3160),
)
WHITE_BEAST: tuple[Point, ...] = (
    (1975, 3387), (1989, 3394), (1993, 3418), (1998, 3421), (2005, 3419), (2010, 3411), (2017, 3407), (2016, 3399),
    (2013, 3396), (2016, 3391), (2014, 3382), (2024, 3377), (2026, 3372), (2048, 3376), (2061, 3374), (2072, 3377),
    (2089, 3387), (2096, 3385), (2097, 3397), (2102, 3400), (2111, 3394), (2126, 3402), (2127, 3407), (2134, 3411),
    (2140, 3408), (2149, 3408), (2154, 3405), (2154, 3397), (2148, 3387), (2148, 3378), (2155, 3369), (2157, 3359),
    (2165, 3355), (2164, 3350), (2171, 3346), (2179, 3353), (2190, 3348), (2192, 3342), (2210, 3327), (2213, 3311),
    (2208, 3308), (2202, 3311), (2196, 3308), (2191, 3309), (2179, 3302), (2173, 3308), (2163, 3311), (2159, 3319),
    (2156, 3318), (2135, 3332), (2123, 3331), (2118, 3328), (2099, 3332), (2084, 3325), (2079, 3325), (2076, 3320),
    (2068, 3315), (2033, 3306), (2017, 3309), (2004, 3305), (1985, 3307), (1975, 3302), (1965, 3308), (1967, 3314),
    (1981, 3320), (1976, 3324), (1976, 3328), (1985, 3334), (1975, 3357), (1990, 3362), (1990, 3367), (1981, 3374),
    (1975, 3383),
)
LONG_NECKED: tuple[Point, ...] = (
    # head, neck and back
    (2338, 3260), (2360, 3267), (2382, 3272), (2395, 3281), (2402, 3293), (2407, 3308), (2406, 3318), (2411, 3325),
    (2418, 3335), (2428, 3342), (2441, 3349), (2454, 3354), (2470, 3357), (2487, 3354), (2502, 3356), (2517, 3364),
    (2529, 3376), (2538, 3388), (2544, 3401), (2546, 3413), (2544, 3425), (2540, 3436), (2538, 3446),
    # the tail
    (2546, 3452), (2554, 3447), (2558, 3438), (2560, 3427), (2568, 3417), (2582, 3409), (2599, 3400), (2609, 3395),
    (2613, 3388), (2615, 3368), (2622, 3366), (2631, 3378), (2632, 3397), (2627, 3410), (2617, 3420), (2606, 3423),
    (2591, 3424), (2579, 3430), (2573, 3437), (2571, 3448), (2565, 3460), (2552, 3470), (2537, 3474), (2522, 3470),
    (2513, 3468),
    # hind leg, and the two forelegs
    (2504, 3477), (2492, 3484), (2481, 3491), (2474, 3497), (2470, 3505), (2468, 3518), (2452, 3521), (2436, 3520),
    (2424, 3516), (2420, 3502), (2426, 3496), (2436, 3495), (2450, 3488), (2460, 3482), (2469, 3475), (2473, 3466),
    (2471, 3459), (2454, 3463), (2440, 3468), (2434, 3475), (2424, 3472), (2412, 3468), (2402, 3462), (2399, 3450),
    (2405, 3440), (2424, 3440), (2440, 3432), (2424, 3428), (2398, 3421), (2382, 3412), (2376, 3406), (2370, 3404),
    (2354, 3411), (2343, 3418), (2340, 3430), (2322, 3434), (2306, 3432), (2300, 3422), (2302, 3414), (2317, 3404),
    (2318, 3397), (2336, 3389), (2322, 3384), (2298, 3384), (2293, 3378), (2294, 3360),
    # up the snout
    (2298, 3350), (2299, 3338), (2302, 3322), (2308, 3300), (2316, 3280), (2326, 3266),
)


@dataclass(frozen=True)
class Figure:
    head: Point
    body: Point
    # Traced by hand where the pen is too faint to close the outline. It only
    # has to be right where the figure meets bare vellum: water is left out.
    outline: tuple[Point, ...] = ()
    # An animal that carries paint of its own (the blue on the fish and the
    # white beast, the green on the long-necked one) is cut exactly as traced:
    # its paint is not water.
    painted: bool = False


@dataclass(frozen=True)
class Shot:
    scan: str
    view: Box                # the stretch of the page the shot covers
    marks: list[Box]         # chest marks to paint out
    figures: list[Figure]
    leave: tuple[Box, ...] = ()                  # stretches of the page that belong to no figure
    together: tuple[tuple[int, int], ...] = ()   # (a, b): figure b is cut as part of figure a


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
    "animals": Shot(
        scan="f79v_1006217.png",
        view=(660, 2640, 2680, 3590),
        marks=[(880, 3004, 910, 3056)],
        figures=[
            Figure((935, 2925), (980, 3200), NYMPH_IN_THE_FISH, painted=True),
            Figure((1195, 3395), (1060, 3470), FOUR_FOOTED),
            Figure((2235, 3150), (2330, 3140), PINK_BEAST),
            Figure((2195, 3325), (2080, 3350), WHITE_BEAST, painted=True),
            Figure((2340, 3300), (2460, 3400), LONG_NECKED, painted=True),
        ],
    ),
    "row": Shot(
        scan="f75v_1006209.png",
        view=(330, 1030, 2340, 2020),
        marks=[
            (522, 1668, 552, 1718),
            (569, 1675, 578, 1684),
            (743, 1670, 766, 1712),
            (787, 1660, 802, 1692),
            (944, 1674, 968, 1717),
            (985, 1691, 995, 1701),
            (1122, 1720, 1151, 1753),
            (1170, 1719, 1178, 1727),
            (1306, 1729, 1327, 1761),
            (1457, 1748, 1479, 1779),
            (1580, 1767, 1605, 1803),
            (1760, 1787, 1783, 1812),
            (1737, 1793, 1746, 1802),
            (1930, 1804, 1958, 1850),
            (1911, 1830, 1921, 1840),
            (2113, 1842, 2136, 1864),
            (2096, 1839, 2106, 1850),
        ],
        figures=upright(
            [(545, 1560), (765, 1570), (945, 1585), (1145, 1610), (1335, 1650),
             (1470, 1665), (1600, 1695), (1765, 1705), (1910, 1725), (2120, 1750)],
            drop=150.0,
        ),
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


def cut_out(view: np.ndarray, origin: tuple[int, int], shot: Shot) -> list[np.ndarray]:
    """One mask for each figure: 1 where the page belongs to her. A figure
    that is cut together with another has an empty mask of her own."""
    left, top = origin
    figures = shot.figures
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
    for number, figure in enumerate(figures):
        if not traced[number]:
            continue
        points = np.array([[x - left, y - top] for x, y in figure.outline], np.int32)
        whole = np.zeros((height, width), np.uint8)
        cv2.fillPoly(whole, [points], 1)
        if not figure.painted:
            whole[open_water > 0] = 0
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
    plate = without(after, masks)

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

    paint = painted(plate)
    random = np.random.default_rng(408)
    water = []
    for index in range(POSES):
        file = folder / f"water_{index:02d}.jpg"
        cv2.imwrite(str(file), ripple(plate, paint, random), [cv2.IMWRITE_JPEG_QUALITY, 90])
        water.append(f"layers/baths/{name}/{file.name}")

    if check:
        check_sheets(name, shot, before, after, masks, plate)
    print(f"{name}: {len(figures)} figures, {POSES} water poses, {right - left}x{bottom - top}")
    return {"box": [left, top, right, bottom], "water": water, "figures": figures}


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
