#!/usr/bin/env python3
"""Build the five bath shots as short runs of poses.

Each shot is one stretch of a bath page. Two things are done to it:

1. The small ink marks on the chests are painted out with the surrounding
   vellum. Nothing is added.
2. The stretch is bent a little, pose by pose, so that the figures move: a
   bather bobs or tilts her head, a wave runs down a line of them, the
   painted water shimmers. Every pose is the page itself, gently pushed. No
   figure is cut out and nothing is redrawn.

A shot is two seconds long and holds each pose for three frames, so it has
twenty poses.

Usage:
    python3 scripts/fetch_sources.py f78r f75r f81r f75v f84r
    python3 scripts/build_baths.py              # all five shots
    python3 scripts/build_baths.py chain row    # only these
    python3 scripts/build_baths.py --check      # also write check sheets to out/baths/

Writes the poses to public/layers/baths/<shot>/ (git-ignored) and
src/baths.manifest.json, which tells the film which stretch of the scan each
shot covers. All coordinates are pixels in the full-size Yale scans.
Images: Beinecke Rare Book and Manuscript Library, Yale University.
"""
from __future__ import annotations

import json
import math
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

import cv2
import numpy as np

PROJECT = Path(__file__).resolve().parent.parent
SOURCE = PROJECT / "assets" / "source"
LAYERS = PROJECT / "public" / "layers" / "baths"
MANIFEST = PROJECT / "src" / "baths.manifest.json"
CHECK = PROJECT / "out" / "baths"
POSES = 20
STEP = 4  # the bend is worked out on every fourth pixel; it is smooth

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


@dataclass(frozen=True)
class Figure:
    head: Point
    body: Point

    @property
    def neck(self) -> Point:
        return (self.head[0] + 0.3 * (self.body[0] - self.head[0]), self.head[1] + 0.3 * (self.body[1] - self.head[1]))

    @property
    def middle(self) -> Point:
        return ((self.head[0] + self.body[0]) / 2, (self.head[1] + self.body[1]) / 2)


@dataclass(frozen=True)
class Push:
    """One soft push on the page. Everything near `at` is moved by `move` and
    turned by `turn` degrees about `pivot`; the push fades out over `reach`."""

    at: Point
    reach: Point
    move: Point = (0.0, 0.0)
    turn: float = 0.0
    pivot: Point | None = None


Moves = Callable[[float, list[Figure]], list[Push]]


@dataclass(frozen=True)
class Shot:
    scan: str
    view: Box                # the stretch of the page the poses cover
    marks: list[Box]         # chest marks to paint out
    figures: list[Figure]
    moves: Moves
    shimmer: float = 1.6     # how far the painted water wanders, in pixels


# ---------------------------------------------------------------------------
# What each shot does. `time` runs from 0 to 1 over the shot.
# ---------------------------------------------------------------------------

HEAD = (40.0, 40.0)
BODY = (72.0, 92.0)
WHOLE = (78.0, 135.0)


def wave(turns: float) -> float:
    return math.sin(2 * math.pi * turns)


def bob(figure: Figure, down: float) -> list[Push]:
    return [Push(figure.body, BODY, (0.0, down)), Push(figure.head, HEAD, (0.0, down))]


def tilt(figure: Figure, degrees: float, down: float = 0.0) -> Push:
    return Push(figure.head, HEAD, (0.0, down), degrees, figure.neck)


def pool(time: float, figures: list[Figure]) -> list[Push]:
    """Seven bathers bob in the water and tilt their heads."""
    pushes = []
    for index, figure in enumerate(figures):
        down = 5.5 * wave(1.5 * time + 0.37 * index)
        pushes += [Push(figure.body, BODY, (0.0, down)), tilt(figure, 6.5 * wave(time + 0.61 * index), down)]
    return pushes


def slide(time: float, figures: list[Figure]) -> list[Push]:
    """The five in the chute slip down it, the lowest first; the one at its
    foot plunges into the pool."""
    chute, diver, others = figures[:5], figures[5], figures[6:]
    pushes = []
    for index, figure in enumerate(chute):
        start = 0.04 + (len(chute) - 1 - index) * 0.12
        along = min(max((time - start) / 0.34, 0.0), 1.0)
        slip = 48 * (along * along * (3 - 2 * along) - 0.5)
        wobble = 6 * wave(2.0 * (time - start)) * math.sin(math.pi * along)
        pushes += [Push(figure.middle, WHOLE, (0.0, slip)), tilt(figure, wobble, slip)]
    plunge = 54 * (time * time - 0.3)
    pushes.append(Push(diver.middle, (110.0, 110.0), (0.55 * plunge, 0.83 * plunge), 5 * time))
    for index, figure in enumerate(others):
        down = 4 * wave(1.5 * time + 0.4 * index)
        pushes += [Push(figure.body, BODY, (0.0, down)), tilt(figure, 6 * wave(1.5 * time + 0.3 + 0.4 * index), down)]
    return pushes


def chain(time: float, figures: list[Figure]) -> list[Push]:
    """A wave runs down the line of joined hands and back."""
    first, last = figures[0].head[0] - 160, figures[-1].head[0] + 160
    crest = first + (last - first) * (0.5 - 0.5 * math.cos(2 * math.pi * time))
    heading = 1.0 if time < 0.5 else -1.0
    pushes = []
    for figure in figures:
        lift = math.exp(-0.5 * ((figure.middle[0] - crest) / 185) ** 2)
        pushes += [Push(figure.middle, WHOLE, (0.0, -17 * lift)), tilt(figure, 7 * lift * heading, -17 * lift)]
    return pushes


def row(time: float, figures: list[Figure]) -> list[Push]:
    """Ten heads duck and come up in turn, left to right."""
    pushes = []
    for index, figure in enumerate(figures):
        along = (time - 0.03 - 0.078 * index) / 0.24
        if 0 <= along <= 1:
            depth = math.sin(math.pi * along) ** 1.2
        elif 1 < along < 1.5:
            depth = -0.16 * math.sin(2 * math.pi * (along - 1))
        else:
            depth = 0.0
        pushes += [Push(figure.body, BODY, (0.0, 9 * depth)), Push(figure.head, (46.0, 46.0), (0.0, 36 * depth))]
    return pushes


# Raised hands on f84r: hand, and the elbow it swings from.
ARCADE_HANDS = [((392, 580), (374, 622)), ((1240, 566), (1238, 650))]


def arcade(time: float, figures: list[Figure]) -> list[Push]:
    """Everyone splashes at once."""
    pushes = []
    for index, figure in enumerate(figures):
        late = 0.05 * ((index * 7) % 4)
        down = 8.5 * wave(2.5 * time + late)
        pushes += [Push(figure.body, BODY, (0.0, down)), tilt(figure, 7 * wave(2.5 * time + late + 0.3), 0.7 * down)]
    for index, (hand, elbow) in enumerate(ARCADE_HANDS):
        pushes.append(Push(hand, (34.0, 40.0), (0.0, 0.0), 15 * wave(4 * time + 0.3 * index), elbow))
    return pushes


def upright(heads: list[Point], drop: float = 135.0) -> list[Figure]:
    return [Figure(head, (head[0] + 8, head[1] + drop)) for head in heads]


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
        moves=pool,
    ),
    "slide": Shot(
        scan="f75r_1006208.png",
        view=(430, 140, 2130, 2030),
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
            Figure((1765, 1255), (1775, 1350)),   # seated on the rim
            Figure((1665, 1860), (1670, 1960)),   # in the basin below
        ],
        moves=slide,
        shimmer=2.0,
    ),
    "chain": Shot(
        scan="f81r_1006220.png",
        view=(380, 130, 2060, 910),
        marks=[
            (595, 461, 623, 503),
            (780, 446, 797, 471),
            (806, 446, 826, 474),
            (1247, 425, 1273, 458),
            (1237, 444, 1245, 452),
            (1447, 452, 1468, 487),
            (1425, 465, 1437, 479),
            (1654, 458, 1679, 501),
            (1631, 472, 1643, 485),
            (1861, 480, 1884, 518),
        ],
        figures=[
            Figure((579, 382), (642, 532)),
            Figure((779, 373), (817, 540)),
            Figure((988, 369), (1075, 565)),
            Figure((1225, 373), (1271, 532)),
            Figure((1417, 369), (1463, 540)),
            Figure((1621, 382), (1679, 557)),
            Figure((1825, 398), (1892, 565)),
        ],
        moves=chain,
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
        moves=row,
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
        ),
        moves=arcade,
        shimmer=2.6,
    ),
}


# ---------------------------------------------------------------------------
# Bending the page
# ---------------------------------------------------------------------------


def shift(pushes: list[Push], across: np.ndarray, down: np.ndarray) -> np.ndarray:
    """How far the pushes carry each point of the page, in pixels."""
    total = np.zeros(across.shape + (2,), np.float32)
    weights = np.zeros(across.shape, np.float32)
    for push in pushes:
        weight = np.exp(-0.5 * (((across - push.at[0]) / push.reach[0]) ** 2 + ((down - push.at[1]) / push.reach[1]) ** 2))
        pivot = push.pivot or push.at
        from_x, from_y = across - pivot[0], down - pivot[1]
        cos, sin = math.cos(math.radians(push.turn)), math.sin(math.radians(push.turn))
        total[..., 0] += weight * (cos * from_x - sin * from_y - from_x + push.move[0])
        total[..., 1] += weight * (sin * from_x + cos * from_y - from_y + push.move[1])
        weights += weight
    # Where pushes overlap they are averaged, not added up.
    return total / np.maximum(weights, 1.0)[..., None]


def painted(view: np.ndarray) -> np.ndarray:
    """Where the page carries paint (the green and blue water), from 0 to 1."""
    lab = cv2.cvtColor(view, cv2.COLOR_BGR2LAB).astype(np.float32)
    bare = lab[..., 0] > np.percentile(lab[..., 0], 60)
    chroma = np.hypot(lab[..., 1] - np.median(lab[..., 1][bare]), lab[..., 2] - np.median(lab[..., 2][bare]))
    paint = cv2.morphologyEx((chroma > 14).astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    return cv2.GaussianBlur(paint.astype(np.float32), (0, 0), 3)


def bend(view: np.ndarray, origin: tuple[int, int], pushes: list[Push], water: np.ndarray) -> np.ndarray:
    """The view with the pushes applied, and the paint moved by `water`."""
    height, width = view.shape[:2]
    rows, columns = height // STEP + 1, width // STEP + 1
    down, across = np.mgrid[0:rows, 0:columns].astype(np.float32) * STEP
    across += origin[0]
    down += origin[1]
    # Each pixel of the pose is fetched from where the page was before the
    # push. One correction step makes the larger pushes land where they should.
    moved = shift(pushes, across, down)
    moved = shift(pushes, across - moved[..., 0], down - moved[..., 1])
    moved = cv2.resize(moved, (columns * STEP, rows * STEP), interpolation=cv2.INTER_CUBIC)[:height, :width]
    moved = moved + water
    pick_down, pick_across = np.mgrid[0:height, 0:width].astype(np.float32)
    return cv2.remap(
        view, pick_across - moved[..., 0], pick_down - moved[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT
    )


def shimmer(paint: np.ndarray, strength: float, random: np.random.Generator) -> np.ndarray:
    """A slow random drift, different in every pose, felt only by the paint."""
    height, width = paint.shape
    small = (width // 8 + 1, height // 8 + 1)
    drift = np.zeros((height, width, 2), np.float32)
    for axis in range(2):
        noise = cv2.GaussianBlur(random.standard_normal(small[::-1]).astype(np.float32), (0, 0), 2.2)
        noise *= strength / float(noise.std())
        drift[..., axis] = cv2.resize(noise, (width, height), interpolation=cv2.INTER_CUBIC)
    return drift * paint[..., None]


# ---------------------------------------------------------------------------
# Check sheets
# ---------------------------------------------------------------------------


def check_sheets(name: str, shot: Shot, before: np.ndarray, after: np.ndarray, poses: list[np.ndarray]) -> None:
    CHECK.mkdir(parents=True, exist_ok=True)
    left, top = shot.view[0], shot.view[1]

    marked = after.copy()
    for index, figure in enumerate(shot.figures):
        head = (int(figure.head[0] - left), int(figure.head[1] - top))
        body = (int(figure.body[0] - left), int(figure.body[1] - top))
        cv2.circle(marked, head, 40, (0, 0, 255), 2)
        cv2.line(marked, head, body, (255, 0, 0), 2)
        cv2.drawMarker(marked, body, (255, 0, 0), cv2.MARKER_CROSS, 30, 2)
        cv2.putText(marked, str(index + 1), (head[0] - 12, head[1] - 48), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 255), 2)
    cv2.imwrite(str(CHECK / f"{name}_figures.jpg"), marked, [cv2.IMWRITE_JPEG_QUALITY, 88])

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

    strip = [cv2.resize(poses[index], None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA) for index in (0, 5, 10, 15)]
    cv2.imwrite(str(CHECK / f"{name}_poses.jpg"), np.vstack([np.hstack(strip[:2]), np.hstack(strip[2:])]), [cv2.IMWRITE_JPEG_QUALITY, 85])


# ---------------------------------------------------------------------------


def build(name: str, shot: Shot, check: bool) -> dict:
    scan = cv2.imread(str(SOURCE / shot.scan))
    if scan is None:
        sys.exit(f"missing {SOURCE / shot.scan}; run scripts/fetch_sources.py first")
    left, top, right, bottom = shot.view
    before = scan[top:bottom, left:right]
    after = paint_out(scan, shot.marks)[top:bottom, left:right]
    paint = painted(after)
    random = np.random.default_rng(408)

    folder = LAYERS / name
    folder.mkdir(parents=True, exist_ok=True)
    files, poses = [], []
    for index in range(POSES):
        pushes = shot.moves(index / POSES, shot.figures)
        pose = bend(after, (left, top), pushes, shimmer(paint, shot.shimmer, random))
        file = folder / f"{index:02d}.jpg"
        cv2.imwrite(str(file), pose, [cv2.IMWRITE_JPEG_QUALITY, 90])
        files.append(f"layers/baths/{name}/{file.name}")
        poses.append(pose)
    if check:
        check_sheets(name, shot, before, after, poses)
    print(f"{name}: {POSES} poses, {right - left}x{bottom - top}")
    return {"files": files, "box": [left, top, right, bottom]}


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
