"""The letters of Voynich English, as the paths the pen follows.

Heights are those of the pen's middle: the writing line is 0, the top of a
small letter X, the top of a capital C, the top of a tall loop A and the foot
of a tail D. Each letter is a list of strokes and the left and right edge of
its body, from which it is spaced.

The hand is a squat, round one, as the manuscript's is. Every letter is set
WIDE times as wide as it is drawn here, and capitals and figures, which are
drawn DRAWN high, are brought down to C when they are recorded.
"""
from __future__ import annotations

from pen import Stroke

X, C, A, D = 380, 700, 790, -300
DRAWN = 780
WIDE = 1.1

LETTERS: dict[str, dict] = {}


def letter(name: str, strokes: list[Stroke], left: float, right: float,
           before: float = 56, after: float = 56, scale: float = 1.0) -> None:
    """Record a letter. `before` and `after` are the room left on either side of its body."""
    across = scale * WIDE
    LETTERS[name] = {"strokes": [stroke.moved(sx=across, sy=scale) for stroke in strokes],
                     "left": left * across, "right": right * across, "before": before, "after": after}


def capital(name: str, strokes: list[Stroke], left: float, right: float,
            before: float = 56, after: float = 56) -> None:
    """Record a capital or a figure, drawn DRAWN high."""
    letter(name, strokes, left, right, before, after, scale=C / DRAWN)


# ---------------------------------------------------------------------------
# Parts the letters share
# ---------------------------------------------------------------------------

STEM = 80      # room before an upright stem
FLICK = 128    # room after a stem that ends in a flick
N = 250        # from one leg of n to the other


def hook(x: float, top: float) -> list[tuple]:
    """Knots of the thin stroke the pen comes in with before a stem: up from the left and over."""
    return [(x - 60, top - 76, 0.42), (x - 24, top - 8, 0.8), (x, top - 64, 1.08, -90)]


def minim(x: float = 0, top: float = X, foot: bool = True, lead: bool = True) -> Stroke:
    """The short upright stroke of i, n, m, u: come into with a hook, ended with a flick."""
    knots = hook(x, top) if lead else [(x + 4, top, 1.12), (x, top - 150)]
    if foot:
        return Stroke(knots + [(x + 1, 80), (x + 34, 6, 0.9), (x + 96, 40, 0.34)])
    return Stroke(knots + [(x, 0, 0.95)])


def arch(x: float = 0, wide: float = N, top: float = X, foot: bool = True) -> Stroke:
    """The stroke that springs from a stem, goes over and comes down as the next leg."""
    knots = [(x + 2, top - 176, 0.5), (x + 62, top - 46, 0.82), (x + wide * 0.6, top + 4),
             (x + wide - 14, top - 64), (x + wide, top - 196, 1.0, -90)]
    if foot:
        knots += [(x + wide + 1, 80), (x + wide + 34, 6, 0.9), (x + wide + 96, 40, 0.34)]
    else:
        knots += [(x + wide, 0, 0.95)]
    return Stroke(knots)


def oval(x: float = 0, wide: float = 324, top: float = X, bottom: float = 0) -> Stroke:
    """The round o, leaning back a little as a pen makes it."""
    middle = (top + bottom) / 2
    return Stroke([(x + wide / 2 + 8, top + 4, 1.04), (x, middle + 4, 1.08), (x + wide / 2 - 8, bottom - 4, 1.0),
                   (x + wide, middle - 4, 1.0)], closed=True)


def cee(x: float = 0, wide: float = 280, top: float = X, lip: bool = True) -> Stroke:
    """The manuscript's commonest shape: a c with a flat top, begun with a dab."""
    knots = [(x + wide - 4, top - 12, 1.16), (x + wide * 0.5, top + 3), (x + wide * 0.13, top - 74),
             (x, top * 0.47, 1.06), (x + wide * 0.17, 54), (x + wide * 0.52, -3)]
    if lip:
        knots += [(x + wide * 0.86, 22, 0.78), (x + wide + 22, 90, 0.36)]
    return Stroke(knots, start=177)


def gallows(x: float = 0, top: float = A, foot: bool = False) -> Stroke:
    """The tall stem of the manuscript's gallows letters, with the loop at its head.

    The pen climbs away from the stem to the right in a hairline, turns over
    at the top and comes straight down, heavy.
    """
    knots = [(x + 24, top - 286, 0.46), (x + 124, top - 190, 0.6), (x + 222, top - 88, 0.72),
             (x + 206, top - 14, 0.82), (x + 116, top + 2, 0.92), (x + 28, top - 72, 1.0),
             (x, top - 196, 1.06, -90)]
    if foot:
        knots += [(x + 1, 80), (x + 34, 6, 0.9), (x + 96, 40, 0.34)]
    else:
        knots += [(x, 0, 0.95)]
    return Stroke(knots)


def tail(x: float, top: float = X) -> Stroke:
    """The long tail of the manuscript's 9: a hairline that sweeps away under the letters before it."""
    return Stroke([(x + 4, top, 1.1), (x, 150), (x - 8, -50), (x - 60, -186, 0.72), (x - 170, -268, 0.5),
                   (x - 310, D - 4, 0.36), (x - 400, D + 22, 0.28)])


def dot(x: float, y: float = X + 176) -> Stroke:
    """The mark over i: a dab with the hint of a tail."""
    return Stroke([(x + 4, y + 20, 1.2), (x + 12, y - 8, 1.1), (x - 8, y - 36, 0.55)])


def curl(x: float, y: float, side: int = 1, wide: float = 112, deep: float = 150) -> list[tuple]:
    """Knots of the small loop at the end of a gallows' bar (side 1 on the right, -1 on the left)."""
    return [(x + side * wide * 0.7, y - 6, 0.8), (x + side * wide, y - deep * 0.45, 0.72),
            (x + side * wide * 0.56, y - deep, 0.68), (x + side * wide * 0.04, y - deep * 0.56, 0.62),
            (x + side * wide * 0.4, y - 2, 0.5)]


def rise(x: float, y: float, high: float = 110) -> list[tuple]:
    """Knots of the loop a gallows' bar turns up into at its right end, as large as the loop of h."""
    return [(x + 90, y + high * 0.13, 0.9), (x + 204, y + high * 0.5, 0.75), (x + 214, y + high * 0.82, 0.72),
            (x + 150, y + high, 0.8), (x + 62, y + high * 0.82, 0.9), (x + 8, y + high * 0.4)]


def stem(x: float = 0, top: float = DRAWN, foot: bool = False) -> Stroke:
    """The upright of a capital."""
    if foot:
        return Stroke([(x + 3, top, 1.08), (x, top * 0.5), (x + 1, 80), (x + 34, 6, 0.9), (x + 94, 36, 0.36)])
    return Stroke([(x + 3, top, 1.08), (x, top * 0.5), (x, 0, 0.95)])


def flag(x: float = 0, top: float = DRAWN, reach: float = 120) -> list[tuple]:
    """Knots of the start of a capital's bar: a small loop hanging to the left of the stem, as a gallows' bar has."""
    return list(reversed(curl(x - reach - 80, top, -1, 92, 128))) + [(x - reach * 0.5, top + 8), (x + 40, top + 2)]


def serif(x: float = 0, top: float = DRAWN, reach: float = 100) -> list[tuple]:
    """Knots of the dab a plain capital's stem begins with."""
    return [(x - reach, top - 74, 1.12), (x - reach * 0.55, top - 6), (x + 3, top, 1.0)]


def bowl(x: float = 0, wide: float = 288, top: float = X) -> Stroke:
    """The bowl of b and p, springing from the stem and closing on it."""
    return Stroke([(x + 2, top - 184, 0.5), (x + 64, top - 44, 0.85), (x + wide * 0.56, top + 4),
                   (x + wide - 34, top - 64), (x + wide, top * 0.49, 1.05), (x + wide - 46, 52),
                   (x + wide * 0.5, -4), (x + 48, 26, 0.85), (x, 84, 0.55)])


def cup(x: float = 0, wide: float = 250, top: float = X, lead: bool = True) -> Stroke:
    """The first half of u and y: down, round and up into the next stem."""
    knots = hook(x, top) if lead else [(x + 4, top, 1.14), (x, top - 150)]
    return Stroke(knots + [(x + 10, 92), (x + wide * 0.28, 8), (x + wide * 0.56, 0),
                           (x + wide * 0.86, 70, 0.8), (x + wide - 2, 180, 0.55)])


def dab(x: float, y: float, press: float = 1.3) -> Stroke:
    """A full stop: the pen set down and lifted."""
    return Stroke([(x - 6, y + 8, press), (x + 8, y - 6, press)])


def comma(x: float, y: float) -> Stroke:
    return Stroke([(x - 2, y + 14, 1.25), (x + 12, y - 12, 1.1), (x - 14, y - 78, 0.4)])


# ---------------------------------------------------------------------------
# Small letters
# ---------------------------------------------------------------------------

AFTER_ROUND = 46

letter("a", [Stroke([(268, X - 84, 0.8), (166, X + 3), (46, X - 62), (0, 186, 1.06), (48, 46), (138, -2),
                     (228, 58, 0.85), (266, 170, 0.6)], start=120),
             minim(270)], 0, 270, after=FLICK)
letter("b", [gallows(), bowl()], 0, 288, before=STEM)
letter("c", [cee()], 0, 280, after=40)
# d is the manuscript's 8, opened at the top so that it reads as a delta.
letter("d", [Stroke([(240, A - 104, 1.12), (150, A - 76, 0.9), (72, A - 128, 0.8), (112, 556), (254, 416),
                     (322, 232, 1.05), (274, 60), (162, -4), (42, 60), (0, 190, 1.05), (60, 330), (172, X + 4),
                     (268, X - 12, 0.6)])],
       0, 322)
EYE = [Stroke([(136, X + 2, 1.0), (228, X - 22), (278, X - 104, 1.0)], start=4)]
# e is the same c without its first dab, closed by an eye and a thin tongue.
EBOWL = [Stroke(cee().knots[1:], start=180)]
letter("e", EBOWL + EYE + [Stroke([(284, X - 108, 0.6), (160, 226, 0.5), (20, 198, 0.46)])], 0, 284, after=44)
letter("f", [gallows(), Stroke([(-104, X - 14, 0.7), (0, X), (150, X - 6, 1.14)])], 0, 110, before=96, after=70)
# g and y carry the tail of the manuscript's 9.
letter("g", [oval(0, 270), tail(274)], 0, 274, after=STEM)
letter("h", [gallows(), arch()], 0, N, before=STEM, after=FLICK)
letter("i", [minim(), dot(0)], 0, 0, before=STEM, after=FLICK)
letter("j", [tail(0), dot(0)], 0, 0, before=STEM, after=STEM)
letter("k", [gallows(),
             Stroke([(236, X - 2, 1.16), (140, 300), (8, 196, 0.6)]),
             Stroke([(58, 238, 0.7), (146, 122), (222, 22), (272, 4, 0.85), (326, 42, 0.36)])], 0, 236,
       before=STEM, after=FLICK)
letter("l", [gallows(foot=True)], 0, 0, before=STEM, after=FLICK)
letter("m", [minim(foot=False), arch(foot=False), arch(N)], 0, 2 * N, before=STEM, after=FLICK)
letter("n", [minim(foot=False), arch()], 0, N, before=STEM, after=FLICK)
letter("o", [oval()], 0, 324)
letter("p", [Stroke([(4, X, 1.14), (0, 200), (0, D + 30, 0.9)]), bowl()], 0, 288, before=STEM)
letter("q", [Stroke([(268, X - 84, 0.8), (166, X + 3), (46, X - 62), (0, 186, 1.06), (48, 46), (138, -2),
                     (228, 58, 0.85), (266, 170, 0.6)], start=120),
             Stroke([(274, X, 1.14), (270, 200), (270, D + 30, 0.9)])], 0, 270, after=STEM)
letter("r", [minim(foot=False),
             Stroke([(2, X - 176, 0.5), (58, X - 50, 0.85), (136, X + 4), (212, X - 34, 1.2)])], 0, 200,
       before=STEM, after=36)
letter("s", [Stroke([(236, 292, 1.16), (182, 368), (106, X + 4), (36, 340), (32, 268), (98, 206), (184, 152),
                     (232, 86), (200, 20), (114, -4), (38, 16), (-2, 80, 1.14)])], 0, 236)
letter("t", [Stroke([(4, X + 150, 1.1), (0, 300), (6, 84), (52, 6, 0.95), (128, 0, 0.8), (200, 44, 0.36)]),
             Stroke([(-100, X - 14, 0.7), (0, X), (170, X - 6, 1.14)])], 0, 150, before=92, after=66)
letter("u", [cup(), minim(254)], 0, 254, before=STEM, after=FLICK)
letter("v", [Stroke([(0, X, 1.14), (48, 236), (120, 2, 0.95)], start=-66),
             Stroke([(124, 8, 0.7), (198, 160, 0.85), (248, 300), (246, X + 2, 1.14)])], 0, 250, before=50, after=50)
letter("w", [Stroke([(0, X, 1.14), (48, 236), (120, 2, 0.95)], start=-66),
             Stroke([(124, 8, 0.7), (196, 190, 0.8), (240, X - 10, 0.9)]),
             Stroke([(240, X, 1.0), (288, 236), (360, 2, 0.95)], start=-66),
             Stroke([(364, 8, 0.7), (438, 160, 0.85), (488, 300), (486, X + 2, 1.14)])], 0, 490, before=50, after=50)
letter("x", [Stroke([(0, X, 1.14), (120, 200), (236, 20), (286, 2, 0.8), (334, 36, 0.36)]),
             Stroke([(262, X, 1.14), (140, 200, 0.6), (10, 0, 1.12)])], 0, 270, before=50, after=70)
letter("y", [cup(), tail(254)], 0, 254, before=STEM, after=STEM)
letter("z", [Stroke([(0, X - 8, 1.12), (120, X + 2), (244, X - 4)]),
             Stroke([(244, X - 4, 0.62), (8, 4, 0.62)]),
             Stroke([(8, 4, 1.0), (160, -2), (268, 34, 0.36)])], 0, 250, after=50)

# At the end of a word h runs on below the line and away under the word, as the manuscript's last strokes do.
letter("h.fin", [gallows(),
                 Stroke([(2, X - 176, 0.5), (62, X - 46, 0.82), (N * 0.6, X + 4), (N - 14, X - 64),
                         (N, X - 196, 1.0, -90), (N - 2, 40), (N - 30, -92, 0.85), (N - 122, -200, 0.66),
                         (N - 290, -266, 0.5), (N - 470, -272, 0.4), (N - 620, -232, 0.3),
                         (N - 690, -184, 0.24)])],
       0, N, before=STEM, after=40)
# At the end of a word the tongue of e runs out to the right and lifts.
letter("e.fin", EBOWL + EYE + [Stroke([(22, 198, 0.46), (160, 226, 0.5), (284, X - 108, 0.56), (372, X - 74, 0.5),
                                       (440, X - 10, 0.32)])], 0, 284, after=110)
# The last n or m of a word may throw its foot up and back over itself, as in the manuscript's "daiin".
def thrown(x: float) -> Stroke:
    return Stroke([(x + 2, X - 176, 0.5), (x + 62, X - 46, 0.82), (x + N * 0.6, X + 4), (x + N - 14, X - 64),
                   (x + N, X - 196, 1.0, -90), (x + N + 2, 74), (x + N + 46, 6, 0.9), (x + N + 124, 34, 0.68),
                   (x + N + 178, 160, 0.55), (x + N + 168, 340, 0.5), (x + N + 84, 486, 0.46),
                   (x + N - 50, 560, 0.42), (x + N - 200, 574, 0.36)])


letter("n.fin", [minim(foot=False), thrown(0)], 0, N, before=STEM, after=160)
letter("m.fin", [minim(foot=False), arch(foot=False), thrown(N)], 0, 2 * N, before=STEM, after=160)

# ---------------------------------------------------------------------------
# Capitals
# ---------------------------------------------------------------------------


def big(stroke: Stroke, scale_x: float, scale_y: float, dx: float = 0) -> Stroke:
    return stroke.moved(dx, 0, scale_x, scale_y)


BAR = 400     # where the middle bar of a capital lies

capital("A", [Stroke([(96, DRAWN - 52, 1.12), (150, DRAWN - 2), (214, DRAWN, 0.95), (300, 420), (398, 80), (432, 8, 0.9),
                     (490, 36, 0.36)]),
             Stroke([(210, DRAWN - 16, 0.62), (112, 400, 0.7), (0, 0, 1.05)]),
             Stroke([(92, 300, 0.6), (334, 300, 0.62)])], 0, 400, before=66, after=FLICK)
capital("B", [stem(),
             Stroke(flag() + [(206, DRAWN - 30), (300, 624), (246, 462), (120, 410), (0, BAR + 2, 0.6)]),
             Stroke([(0, BAR + 2, 0.6), (176, 408), (318, 326), (356, 188), (284, 50), (140, 2), (0, 0, 0.9)])],
       -170, 356, before=66)
capital("C", [cee(0, 430, DRAWN)], 0, 430, after=44)
capital("D", [stem(),
               Stroke(flag() + [(252, DRAWN - 34), (418, 610), (452, 390), (380, 150), (210, 12), (0, 0, 0.9),
                                (-96, 22, 0.6), (-170, 84, 0.36)])],
        -170, 452, before=66)
# E is the manuscript's c, large, with a tongue.
capital("E", [cee(0, 410, DRAWN), Stroke([(24, BAR, 0.7), (190, BAR + 4), (316, BAR + 20, 1.14)])], 0, 410, after=44)
capital("F", [stem(),
              Stroke(flag(0, DRAWN, 60) + [(140, DRAWN - 6)] + rise(130, DRAWN - 6) + [(124, DRAWN + 2, 0.5)]),
              Stroke([(0, BAR + 4, 0.8), (150, BAR), (270, BAR + 20, 1.14)])], -150, 330, before=66, after=20)
capital("G", [cee(0, 440, DRAWN, lip=False),
             Stroke([(229, -3, 1.0), (360, 34), (430, 150), (434, 330, 1.1)]),
             Stroke([(296, 326, 0.8), (488, 332, 1.14)])], 0, 446)
# H is built as the manuscript's twin-stemmed gallows: a plain stem, a bar, and a stem with the loop.
capital("H", [stem(), gallows(340, DRAWN + 60, foot=True), Stroke([(0, BAR, 0.8), (340, BAR, 0.8)]),
             Stroke(serif())], -40, 340, before=66, after=FLICK)
capital("I", [stem(), Stroke([(-96, DRAWN - 14, 1.1), (0, DRAWN), (96, DRAWN + 8, 0.8)]),
             Stroke([(-96, -6, 0.8), (0, 0), (96, 12, 1.1)])], -96, 96, before=66, after=66)
capital("J", [Stroke([(3, DRAWN, 1.08), (0, 300), (-18, 60), (-90, -80, 0.8), (-200, -110, 0.5)]),
             Stroke([(-150, DRAWN - 20, 1.1), (-60, DRAWN + 2), (3, DRAWN, 0.9)])], -150, 0, before=66, after=STEM)
capital("K", [stem(), Stroke(serif()),
             Stroke([(350, DRAWN, 1.16), (200, 560), (8, 392, 0.6)]),
             Stroke([(70, 450, 0.7), (200, 250), (318, 40), (378, 4, 0.85), (436, 40, 0.36)])], -40, 340,
       before=66, after=FLICK)
capital("L", [stem(), Stroke(serif()),
             Stroke([(0, 0, 1.0), (170, -4), (300, 34, 0.4)])], -40, 270, before=66, after=50)
capital("M", [Stroke([(26, DRAWN, 1.08), (10, 380), (0, 0, 0.95)]),
             Stroke([(26, DRAWN, 1.0), (130, 480), (238, 250, 1.0)]),
             Stroke([(238, 250, 0.66), (350, 500, 0.7), (446, DRAWN, 0.8)]),
             Stroke([(448, DRAWN, 1.08), (462, 380), (474, 78), (508, 6, 0.9), (568, 36, 0.36)])], 0, 474,
       before=STEM, after=FLICK)
capital("N", [Stroke([(3, DRAWN, 1.0), (0, 0, 0.95)]), Stroke(serif()),
             Stroke([(3, DRAWN, 1.0), (170, 400), (340, 6, 1.0)]),
             Stroke([(340, 6, 0.8), (340, 400, 0.9), (346, DRAWN + 20, 1.12)])], -40, 346, before=66, after=STEM)
capital("O", [oval(0, 470, DRAWN)], 0, 470)
capital("P", [stem(),
             Stroke(flag() + [(216, DRAWN - 30), (318, 610), (262, 428), (126, 372), (0, 372, 0.6)])],
       -170, 318, before=66, after=40)
capital("Q", [oval(0, 470, DRAWN), Stroke([(226, 96, 1.0), (330, -60), (450, -128, 0.7), (560, -110, 0.36)])],
       0, 470)
capital("R", [stem(),
             Stroke(flag() + [(216, DRAWN - 30), (318, 620), (262, 448), (126, 396), (0, 394, 0.6)]),
             Stroke([(130, 398, 0.8), (240, 220), (332, 40), (390, 4, 0.85), (448, 40, 0.36)])],
       -170, 350, before=66, after=FLICK)
# S comes in with a small loop, as the scribe's plume does, and ends in a curl.
capital("S", [Stroke([(262, 588, 0.42), (316, 566, 0.5), (352, 616, 0.62), (322, 724, 0.9), (214, 790), (96, 742),
                      (48, 626), (122, 484), (262, 358), (344, 222), (306, 82), (182, -2), (62, 30), (-6, 138, 1.08),
                      (34, 232, 0.7), (104, 214, 0.5), (96, 158, 0.4)])], 0, 344)
# T is the manuscript's single-stemmed gallows: a bar with a small loop hanging at one end and rising at the other.
capital("T", [stem(),
              Stroke(list(reversed(curl(-250, DRAWN, -1))) + [(-120, DRAWN + 10), (0, DRAWN), (110, DRAWN - 8)]
                     + rise(110, DRAWN - 6) + [(104, DRAWN + 2, 0.5)])], -330, 300, before=40, after=20)
capital("U", [big(cup(lead=False), 1.5, DRAWN / X), stem(380, DRAWN, foot=True)], 0, 380, before=STEM, after=FLICK)
capital("V", [Stroke([(0, DRAWN, 1.12), (80, 480), (196, 2, 0.95)], start=-70),
             Stroke([(200, 10, 0.7), (310, 320, 0.85), (392, 640), (392, DRAWN + 2, 1.14)])], 0, 396, before=60, after=60)
capital("W", [Stroke([(0, DRAWN, 1.12), (76, 480), (180, 2, 0.95)], start=-70),
             Stroke([(184, 10, 0.7), (270, 330, 0.8), (340, DRAWN - 60, 0.9)]),
             Stroke([(340, DRAWN - 40, 1.0), (416, 480), (520, 2, 0.95)], start=-70),
             Stroke([(524, 10, 0.7), (634, 320, 0.85), (716, 640), (716, DRAWN + 2, 1.14)])], 0, 720, before=60, after=60)
capital("X", [Stroke([(0, DRAWN, 1.12), (180, 400), (354, 30), (412, 2, 0.8), (466, 36, 0.36)]),
             Stroke([(388, DRAWN, 1.14), (200, 400, 0.6), (10, 0, 1.12)])], 0, 400, before=50, after=70)
capital("Y", [Stroke([(0, DRAWN, 1.12), (80, 560), (196, 380, 0.9)], start=-66),
             Stroke([(396, DRAWN, 1.14), (300, 540, 0.8), (200, 380, 0.9), (196, 200), (196, 0, 0.95)])],
       0, 396, before=60, after=60)
capital("Z", [Stroke([(0, DRAWN - 10, 1.12), (180, DRAWN + 4), (380, DRAWN - 4)]),
             Stroke([(380, DRAWN - 4, 0.64), (10, 4, 0.64)]),
             Stroke([(10, 4, 1.0), (230, -4), (404, 36, 0.36)])], 0, 384, after=50)

# Joined, T and h make the manuscript's twin-stemmed gallows: the bar of T
# runs on over the stem of h and turns into its loop.
TH = 320
letter("T_h", [stem(0, C),
               Stroke(list(reversed(curl(-240, C, -1, 104, 138))) + [(-116, C + 8), (0, C), (170, C - 8),
                      ] + rise(TH, C, A - C + 6) + [(TH, C - 60, 1.04, -90), (TH, 0, 0.95)]),
               arch(TH)], -310, TH + N, before=40, after=FLICK)

# ---------------------------------------------------------------------------
# Figures: 4, 8 and 9 are the manuscript's own q, d and y
# ---------------------------------------------------------------------------

F = 640

capital("zero", [oval(0, 330, F)], 0, 330)
capital("one", [stem(0, F), Stroke([(-120, F - 120, 0.7), (-50, F - 40, 0.9), (3, F, 1.0)])], -80, 0,
       before=70, after=90)
capital("two", [Stroke([(8, F - 130, 1.14), (110, F + 4), (236, F - 80), (214, F - 250), (110, 180), (4, 2, 1.0)]),
               Stroke([(4, 2, 1.0), (170, -2), (292, 34, 0.36)])], 0, 270)
capital("three", [Stroke([(18, F - 80, 1.14), (126, F + 4), (236, F - 90), (200, F - 232), (104, F - 290, 0.7)]),
                 Stroke([(104, F - 290, 0.7), (230, 300), (282, 170), (206, 24), (98, -4), (0, 66, 1.14)])],
       0, 282)
capital("four", [Stroke([(236, F, 1.0), (120, 420, 0.8), (0, 196, 1.0)]),
                Stroke([(0, 196, 1.0), (180, 192), (340, 204, 0.8)]),
                Stroke([(240, F, 1.08), (236, 300), (236, 0, 0.95)])], 0, 300)
capital("five", [Stroke([(56, F, 1.1), (160, F + 2), (270, F + 10, 1.1)]),
                Stroke([(56, F, 1.0), (46, F - 130), (36, F - 262, 0.9)]),
                Stroke([(36, F - 262, 0.8), (160, 398), (270, 300), (284, 170), (210, 30), (100, -4), (0, 62, 1.14)])],
       0, 284)
capital("six", [Stroke([(252, F - 40, 1.14), (160, F + 4), (50, 480), (6, 220), (70, 40), (160, -4), (262, 70),
                       (284, 200), (210, 330), (100, 330), (20, 250, 0.6)])], 0, 284)
capital("seven", [Stroke([(0, F - 6, 1.12), (150, F + 4), (290, F - 2)]),
                 Stroke([(290, F - 2, 0.75), (180, 320, 0.9), (120, 0, 1.0)])], 0, 290)
capital("eight", [Stroke([(150, F + 4), (64, F - 110), (150, F - 262), (268, 180), (150, -4), (26, 176),
                         (150, F - 262), (232, F - 110)], closed=True)], 26, 268)
capital("nine", [oval(0, 250, F, 290),
                Stroke([(254, F - 60, 1.1), (252, 330), (222, 130), (130, 8), (16, 20, 0.45)])], 0, 254)

# ---------------------------------------------------------------------------
# Points
# ---------------------------------------------------------------------------

letter("space", [], 0, 200, before=0, after=0)
letter("period", [dab(0, 6)], 0, 0, before=70, after=70)
letter("comma", [comma(0, 6)], 0, 0, before=70, after=70)
letter("colon", [dab(0, 6), dab(8, 300)], 0, 8, before=80, after=80)
letter("semicolon", [comma(0, 6), dab(8, 300)], 0, 8, before=80, after=80)
letter("exclam", [Stroke([(8, C, 1.2), (2, 500), (0, 200, 0.6)]), dab(0, 6)], 0, 8, before=80, after=80)
letter("question", [Stroke([(0, C - 150, 1.14), (90, C + 2), (220, C - 110), (190, 470), (100, 330), (92, 200, 0.6)]),
                    dab(92, 6)], 0, 220)
letter("hyphen", [Stroke([(0, 210, 1.05), (90, 216), (180, 206, 0.9)])], 0, 180)
letter("endash", [Stroke([(0, 210, 1.05), (160, 218), (320, 204, 0.9)])], 0, 320)
letter("emdash", [Stroke([(0, 210, 1.05), (280, 218), (560, 204, 0.9)])], 0, 560)
letter("quotesingle", [Stroke([(4, C + 40, 1.2), (0, C - 100, 0.6)])], 0, 4, before=60, after=60)
letter("quotedbl", [Stroke([(4, C + 40, 1.2), (0, C - 100, 0.6)]), Stroke([(134, C + 40, 1.2), (130, C - 100, 0.6)])],
       0, 134, before=60, after=60)
letter("quoteright", [comma(0, C)], 0, 0, before=60, after=60)
letter("quoteleft", [Stroke([(0, C - 70, 1.25), (-14, C - 44, 1.1), (12, C + 22, 0.4)])], 0, 0, before=60, after=60)
letter("quotedblright", [comma(0, C), comma(130, C)], 0, 130, before=60, after=60)
letter("quotedblleft", [Stroke([(0, C - 70, 1.25), (-14, C - 44, 1.1), (12, C + 22, 0.4)]),
                        Stroke([(130, C - 70, 1.25), (116, C - 44, 1.1), (142, C + 22, 0.4)])], 0, 130,
       before=60, after=60)
letter("parenleft", [Stroke([(110, C + 100, 0.6), (20, C - 150), (0, 340, 1.05), (30, 60), (120, -150, 0.6)])],
       0, 120)
letter("parenright", [Stroke([(10, C + 100, 0.6), (100, C - 150), (120, 340, 1.05), (90, 60), (0, -150, 0.6)])],
       0, 120)
letter("slash", [Stroke([(280, C + 80, 0.9), (0, -120, 0.9)])], 0, 280)
# The manuscript has no ampersand; this one is the scribes' "et" drawn in its hand: a c and a crossed stem.
letter("ampersand", [cee(0, 300, 520),
                     Stroke([(40, 264, 0.6), (200, 268), (330, 262), (470, 276, 1.1)]),
                     Stroke([(350, 560, 1.1), (346, 200), (352, 80), (390, 6, 0.9), (450, 36, 0.36)])],
       0, 380, after=FLICK)
