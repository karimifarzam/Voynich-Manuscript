"""The pen that draws Voynich English.

A letter is given as the path the middle of the pen follows: a few points it
passes through, stroke by stroke. This module turns those paths into the
outline of the ink.

    hobby()     joins the points of a stroke with smooth curves
    Stroke      one pull of the pen, with how hard it is pressed at each point
    travel()    where the pen's middle goes along each stroke
    ink()       the shape a set of strokes leaves on the page
    rough()     that shape with the uneven edge of ink on skin
    outline()   that shape as closed curves a font can hold
"""
from __future__ import annotations

import cmath
import math
from dataclasses import dataclass, field

import numpy as np
from shapely.geometry import MultiPoint, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

# The nib is a quill cut broad and held at a slant, as the manuscript's was:
# its stems and the flat tops of its c are heavy, and the loops of its tall
# letters and the tails of its 9 are hairlines. These are half the nib's
# width and half its thickness, in font units, and the angle it is held at.
NIB = (47.0, 12.0)
NIB_ANGLE = 40.0
# A quill spreads when it is pulled down the page and closes when it is
# pushed up: this much of the pressure is gained or lost that way.
FLEX = 0.12
# The writing leans forward a little.
SLANT = 4.0
# The pen's middle runs this far above the line the writing stands on.
LIFT = 34.0
# How far the edge of the ink strays on the skin, in font units.
ROUGH = 2.5


# ---------------------------------------------------------------------------
# Curves through points
# ---------------------------------------------------------------------------

def _velocity(theta: float, phi: float) -> float:
    """How far a control point stands from its knot, as a share of the chord (Hobby)."""
    top = 2 + math.sqrt(2) * (math.sin(theta) - math.sin(phi) / 16) * (
        math.sin(phi) - math.sin(theta) / 16
    ) * (math.cos(theta) - math.cos(phi))
    bottom = 3 * (1 + 0.5 * (math.sqrt(5) - 1) * math.cos(theta) + 0.5 * (3 - math.sqrt(5)) * math.cos(phi))
    return top / bottom


def _turn(a: complex, b: complex) -> float:
    return cmath.phase(b / a)


def hobby(knots: list[complex], start: float | None = None, end: float | None = None,
          closed: bool = False) -> list[tuple[complex, complex, complex, complex]]:
    """Cubic curves through the knots, as METAFONT would draw them.

    `start` and `end` fix the direction the pen is travelling in at the first
    and last knot (degrees, 0 to the right, 90 up). A closed path comes back
    to its first knot.
    """
    z = list(knots)
    if closed:
        n = len(z)
        delta = [z[(k + 1) % n] - z[k] for k in range(n)]
        dist = [abs(d) for d in delta]
        psi = [_turn(delta[k - 1], delta[k]) for k in range(n)]
        matrix = np.zeros((n, n))
        right = np.zeros(n)
        for k in range(n):
            before, after = (k - 1) % n, (k + 1) % n
            matrix[k, before] += 1 / dist[before]
            matrix[k, k] += 2 / dist[before] + 2 / dist[k]
            matrix[k, after] += 1 / dist[k]
            right[k] = -2 / dist[before] * psi[k] - 1 / dist[k] * psi[after]
        theta = np.linalg.solve(matrix, right)
        curves = []
        for k in range(n):
            after = (k + 1) % n
            phi = -psi[after] - theta[after]
            a = _velocity(theta[k], phi)
            b = _velocity(phi, theta[k])
            curves.append((z[k], z[k] + cmath.rect(a, theta[k]) * delta[k],
                           z[after] - cmath.rect(b, -phi) * delta[k], z[after]))
        return curves

    n = len(z) - 1
    delta = [z[k + 1] - z[k] for k in range(n)]
    dist = [abs(d) for d in delta]
    if n == 1 and start is None and end is None:
        return [(z[0], z[0] + delta[0] / 3, z[1] - delta[0] / 3, z[1])]
    psi = [0.0] + [_turn(delta[k - 1], delta[k]) for k in range(1, n)] + [0.0]
    matrix = np.zeros((n + 1, n + 1))
    right = np.zeros(n + 1)
    if start is not None:
        matrix[0, 0] = 1
        right[0] = _turn(delta[0], cmath.rect(1, math.radians(start)))
    else:
        matrix[0, 0] = matrix[0, 1] = 1
        right[0] = -psi[1]
    for k in range(1, n):
        matrix[k, k - 1] = 1 / dist[k - 1]
        matrix[k, k] = 2 / dist[k - 1] + 2 / dist[k]
        matrix[k, k + 1] = 1 / dist[k]
        right[k] = -2 / dist[k - 1] * psi[k] - 1 / dist[k] * psi[k + 1]
    if end is not None:
        matrix[n, n] = 1
        right[n] = _turn(delta[n - 1], cmath.rect(1, math.radians(end)))
    else:
        matrix[n, n - 1] = matrix[n, n] = 1
    theta = np.linalg.solve(matrix, right)
    curves = []
    for k in range(n):
        phi = -psi[k + 1] - theta[k + 1]
        a = _velocity(theta[k], phi)
        b = _velocity(phi, theta[k])
        curves.append((z[k], z[k] + cmath.rect(a, theta[k]) * delta[k],
                       z[k + 1] - cmath.rect(b, -phi) * delta[k], z[k + 1]))
    return curves


# ---------------------------------------------------------------------------
# Strokes
# ---------------------------------------------------------------------------

@dataclass
class Stroke:
    """One pull of the pen.

    Each knot is (x, y), (x, y, pressure) or (x, y, pressure, direction).
    Pressure 1 is the pen's full width; a tail that is flicked away ends near
    0.4. A knot with a direction (degrees) makes the pen pass through it
    travelling that way. Coordinates are those of the pen's middle, with the
    writing line at 0.
    """
    knots: list[tuple]
    closed: bool = False
    start: float | None = None
    end: float | None = None

    def moved(self, dx: float = 0.0, dy: float = 0.0, sx: float = 1.0, sy: float = 1.0) -> "Stroke":
        knots = [(k[0] * sx + dx, k[1] * sy + dy) + tuple(k[2:]) for k in self.knots]
        return Stroke(knots, self.closed, self.start, self.end)

    def flipped(self, about: float) -> "Stroke":
        """Mirrored left to right about the upright line x = about."""
        def turned(direction):
            return None if direction is None else 180.0 - direction
        knots = []
        for k in self.knots:
            mirrored = (2 * about - k[0], k[1]) + tuple(k[2:3])
            if len(k) > 3:
                mirrored += (turned(k[3]),)
            knots.append(mirrored)
        return Stroke(knots, self.closed, turned(self.start), turned(self.end))

    def curves(self, shake=None) -> tuple[list[tuple[complex, complex, complex, complex]], list[float]]:
        points = [complex(k[0], k[1]) for k in self.knots]
        if shake is not None:
            points = [p + complex(*shake.normal(0, shake.size, 2)) for p in points]
        pressure = [k[2] if len(k) > 2 and k[2] is not None else 1.0 for k in self.knots]
        given = [k[3] if len(k) > 3 else None for k in self.knots]
        if self.closed:
            return hobby(points, closed=True), pressure + pressure[:1]
        given[0] = self.start if self.start is not None else given[0]
        given[-1] = self.end if self.end is not None else given[-1]
        curves = []
        first = 0
        for k in range(1, len(points)):
            if given[k] is not None or k == len(points) - 1:
                curves += hobby(points[first:k + 1], given[first], given[k])
                first = k
        return curves, pressure


@dataclass
class Hand:
    """How one writing of a letter differs from the next: a little."""
    seed: int = 0
    size: float = 0.0          # how far each knot strays, in units
    weight: float = 1.0        # the pen's width
    angle: float = 0.0         # added to the nib's angle
    lean: float = 0.0          # added to the slant
    rise: float = 0.0          # how far above the line this writing sits
    rng: np.random.Generator = field(init=False)

    def __post_init__(self):
        self.rng = np.random.default_rng(self.seed)

    def normal(self, mean, spread, count):
        return self.rng.normal(mean, spread, count)


def _nib(angle: float) -> np.ndarray:
    turn = np.linspace(0, 2 * math.pi, 22, endpoint=False)
    shape = np.stack([NIB[0] * np.cos(turn), NIB[1] * np.sin(turn)], axis=1)
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    return shape @ np.array([[c, s], [-s, c]])


def _along(curves, pressure, step: float = 5.0):
    """Points along a stroke with the pressure at each."""
    points, press = [], []
    for k, (p0, p1, p2, p3) in enumerate(curves):
        length = abs(p1 - p0) + abs(p2 - p1) + abs(p3 - p2)
        count = max(4, int(math.ceil(length / step)))
        for i in range(count + (1 if k == len(curves) - 1 else 0)):
            t = i / count
            s = 1 - t
            points.append(s ** 3 * p0 + 3 * s * s * t * p1 + 3 * s * t * t * p2 + t ** 3 * p3)
            ease = t * t * (3 - 2 * t)
            press.append(pressure[k] + (pressure[k + 1] - pressure[k]) * ease)
    return np.array([(p.real, p.imag) for p in points]), np.array(press)


def travel(strokes: list[Stroke], hand: Hand | None = None):
    """Where the pen goes: for each stroke in turn, the points its middle passes
    through, a few units apart, and how hard it is pressed at each.

    ink() sweeps the nib along these. The film's title is written along them
    too (scripts/build_title.py), so that the ink appears where the pen is.
    """
    hand = hand or Hand()
    lean = math.tan(math.radians(SLANT + hand.lean))
    for stroke in strokes:
        curves, pressure = stroke.curves(hand if hand.size else None)
        points, press = _along(curves, pressure)
        points = points + np.stack([points[:, 1] * lean, np.full(len(points), LIFT + hand.rise)], axis=1)
        steps = np.diff(points, axis=0)
        lengths = np.hypot(*steps.T)
        run = np.concatenate([[0], np.cumsum(lengths)])
        # Heavier coming down, lighter going up.
        climb = steps[:, 1] / np.where(lengths > 0, lengths, 1)
        climb = np.concatenate([climb[:1], (climb[:-1] + climb[1:]) / 2, climb[-1:]])
        climb = np.convolve(np.pad(climb, 4, mode="edge"), np.ones(9) / 9, mode="valid")
        # The line is never quite even: the width wanders along it.
        a, b = hand.rng.uniform(0, 2 * math.pi, 2)
        press = press * hand.weight * (1 - FLEX * climb) * (
            1 + 0.045 * np.sin(run / 31 + a) + 0.025 * np.sin(run / 12 + b))
        yield points, press


def ink(strokes: list[Stroke], hand: Hand | None = None):
    """The shape the strokes leave on the page (a shapely geometry)."""
    hand = hand or Hand()
    nib = _nib(NIB_ANGLE + hand.angle)
    pieces = []
    for points, press in travel(strokes, hand):
        dabs = [points[i] + press[i] * nib for i in range(len(points))]
        for i in range(len(points) - 1):
            pieces.append(MultiPoint(np.concatenate([dabs[i], dabs[i + 1]])).convex_hull)
    return unary_union(pieces)


def _ragged(coords, rng, amount: float) -> np.ndarray:
    """A closed run of points with its edge made a little uneven."""
    points = np.asarray(coords[:-1], dtype=float)
    step = np.hypot(*(np.roll(points, -1, axis=0) - points).T)
    total = step.sum()
    if total < 60:
        return points
    # Even steps along the edge, so that the unevenness does not follow the corners of the drawing.
    run = np.concatenate([[0], np.cumsum(step)])
    closed = np.concatenate([points, points[:1]])
    at = np.linspace(0, total, max(12, int(total / 6)), endpoint=False)
    even = np.stack([np.interp(at, run, closed[:, 0]), np.interp(at, run, closed[:, 1])], axis=1)
    along = np.roll(even, -1, axis=0) - np.roll(even, 1, axis=0)
    size = np.hypot(*along.T)
    out = np.stack([along[:, 1], -along[:, 0]], axis=1) / np.where(size > 0, size, 1)[:, None]
    stray = np.zeros(len(at))
    for length, share in ((150.0, 0.5), (58.0, 0.34), (26.0, 0.16)):
        waves = max(1, round(total / length))
        stray += share * np.sin(2 * math.pi * waves * at / total + rng.uniform(0, 2 * math.pi))
    return even + out * (amount * stray)[:, None]


def rough(shape, hand: Hand | None = None, amount: float = ROUGH):
    """The ink with the uneven edge a quill leaves on skin."""
    rng = (hand or Hand()).rng
    polygons = [shape] if isinstance(shape, Polygon) else list(getattr(shape, "geoms", []))
    worn = []
    for polygon in polygons:
        if polygon.is_empty:
            continue
        shell = _ragged(list(polygon.exterior.coords), rng, amount)
        holes = [_ragged(list(hole.coords), rng, amount) for hole in polygon.interiors]
        worn.append(Polygon(shell, holes).buffer(0))
    return unary_union(worn)


# ---------------------------------------------------------------------------
# Outlines
# ---------------------------------------------------------------------------

def _bezier(points, u, t1, t2):
    """The cubic that best follows the points, leaving along t1 and arriving against t2."""
    first, last = points[0], points[-1]
    b0, b1 = (1 - u) ** 3, 3 * u * (1 - u) ** 2
    b2, b3 = 3 * u * u * (1 - u), u ** 3
    a1 = b1[:, None] * t1
    a2 = b2[:, None] * t2
    c00, c01, c11 = (a1 * a1).sum(), (a1 * a2).sum(), (a2 * a2).sum()
    rest = points - (b0 + b1)[:, None] * first - (b2 + b3)[:, None] * last
    x0, x1 = (a1 * rest).sum(), (a2 * rest).sum()
    det = c00 * c11 - c01 * c01
    chord = np.hypot(*(last - first))
    if abs(det) > 1e-9:
        alpha1 = (x0 * c11 - x1 * c01) / det
        alpha2 = (c00 * x1 - c01 * x0) / det
    else:
        alpha1 = alpha2 = 0.0
    if alpha1 < chord * 1e-3 or alpha2 < chord * 1e-3 or alpha1 > chord * 3 or alpha2 > chord * 3:
        alpha1 = alpha2 = chord / 3
    return np.array([first, first + alpha1 * t1, last + alpha2 * t2, last])


def _at(bezier, u):
    s = 1 - u
    return (s ** 3)[:, None] * bezier[0] + (3 * s * s * u)[:, None] * bezier[1] + (
        3 * s * u * u)[:, None] * bezier[2] + (u ** 3)[:, None] * bezier[3]


def _nearer(bezier, points, u):
    """One step of Newton's method bringing each parameter nearer its point."""
    d1 = 3 * (bezier[1:] - bezier[:-1])
    d2 = 2 * (d1[1:] - d1[:-1])
    s = 1 - u
    here = _at(bezier, u) - points
    slope = (s * s)[:, None] * d1[0] + (2 * s * u)[:, None] * d1[1] + (u * u)[:, None] * d1[2]
    bend = s[:, None] * d2[0] + u[:, None] * d2[1]
    top = (here * slope).sum(axis=1)
    bottom = (slope * slope).sum(axis=1) + (here * bend).sum(axis=1)
    return np.clip(np.where(np.abs(bottom) > 1e-12, u - top / np.where(bottom == 0, 1, bottom), u), 0, 1)


def _fit(points, t1, t2, error):
    """Cubic curves following a run of points to within `error` (Schneider)."""
    if len(points) == 2:
        third = np.hypot(*(points[1] - points[0])) / 3
        return [np.array([points[0], points[0] + third * t1, points[1] + third * t2, points[1]])]
    run = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(points, axis=0).T))])
    u = run / run[-1]
    worst = None
    for attempt in range(5):
        bezier = _bezier(points, u, t1, t2)
        gap = ((_at(bezier, u) - points) ** 2).sum(axis=1)
        worst = int(gap[1:-1].argmax()) + 1
        if gap[worst] < error * error:
            return [bezier]
        if gap[worst] > 16 * error * error:
            break
        u = _nearer(bezier, points, u)
    worst = min(max(worst, 1), len(points) - 2)
    middle = points[worst - 1] - points[worst + 1]
    size = np.hypot(*middle)
    middle = middle / size if size > 1e-9 else -t1
    return _fit(points[:worst + 1], t1, middle, error) + _fit(points[worst:], -middle, t2, error)


def _unit(v):
    size = np.hypot(*v)
    return v / size if size > 1e-9 else np.array([1.0, 0.0])


def _ring(coords, error: float, reach: float = 7.0):
    """A closed run of points as cubic curves, broken where it has a corner."""
    points = np.asarray(coords[:-1], dtype=float)
    keep = np.ones(len(points), bool)
    keep[1:] = np.hypot(*np.diff(points, axis=0).T) > 0.05
    points = points[keep]
    count = len(points)
    step = np.hypot(*(np.roll(points, -1, axis=0) - points).T)
    run = np.concatenate([[0], np.cumsum(step)])
    total = run[-1]

    def where(s):
        s = np.mod(s, total)
        i = np.clip(np.searchsorted(run, s, side="right") - 1, 0, count - 1)
        share = (s - run[i]) / np.where(step[i] > 0, step[i], 1)
        return points[i] + share[:, None] * (points[(i + 1) % count] - points[i])

    back = points - where(run[:-1] - reach)
    ahead = where(run[:-1] + reach) - points
    bend = np.degrees(np.abs(np.arctan2(back[:, 0] * ahead[:, 1] - back[:, 1] * ahead[:, 0],
                                        (back * ahead).sum(axis=1))))
    corners = []
    for i in np.argsort(-bend):
        if bend[i] < 42:
            break
        if all(min(abs(run[i] - run[j]), total - abs(run[i] - run[j])) > reach * 1.5 for j in corners):
            corners.append(int(i))
    breaks = set(corners)
    # A round shape is also broken where it is widest and tallest.
    for i in (points[:, 0].argmin(), points[:, 0].argmax(), points[:, 1].argmin(), points[:, 1].argmax()):
        if all(min(abs(run[i] - run[j]), total - abs(run[i] - run[j])) > reach * 3 for j in breaks):
            breaks.add(int(i))
    breaks = sorted(breaks)
    corner = set(corners)

    def leaving(i):
        if i in corner:
            return _unit(where(np.array([run[i] + reach * 0.6]))[0] - points[i])
        return _unit(where(np.array([run[i] + reach * 0.6]))[0] - where(np.array([run[i] - reach * 0.6]))[0])

    def arriving(i):
        if i in corner:
            return _unit(where(np.array([run[i] - reach * 0.6]))[0] - points[i])
        return -leaving(i)

    curves = []
    for a, b in zip(breaks, breaks[1:] + [breaks[0] + count]):
        index = np.arange(a, b + 1) % count
        curves += _fit(points[index], leaving(a), arriving(b % count), error)
    return curves


def outline(shape, error: float = 1.1) -> list[list[np.ndarray]]:
    """The ink as closed contours of cubic curves: outsides anticlockwise, holes clockwise."""
    contours = []
    polygons = [shape] if isinstance(shape, Polygon) else list(getattr(shape, "geoms", []))
    for polygon in polygons:
        if polygon.is_empty or polygon.area < 30:
            continue
        polygon = orient(polygon.simplify(0.25), 1.0)
        for ring in [polygon.exterior] + [hole for hole in polygon.interiors if Polygon(hole).area > 30]:
            contours.append(_ring(list(ring.coords), error))
    return contours
