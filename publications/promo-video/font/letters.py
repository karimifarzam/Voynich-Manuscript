"""The letters of Voynich English, as the paths the pen follows.

Heights are those of the pen's middle: the writing line is 0, the top of a
small letter X, the top of a capital C, the top of a tall loop A and the foot
of a tail D. Each letter is a list of strokes and the left and right edge of
its body, from which it is spaced.
"""
from __future__ import annotations

from pen import Stroke

X, C, A, D = 380, 780, 900, -330

LETTERS: dict[str, dict] = {}


def letter(name: str, strokes: list[Stroke], left: float, right: float,
           before: float = 56, after: float = 56) -> None:
    """Record a letter. `before` and `after` are the room left on either side of its body."""
    LETTERS[name] = {"strokes": strokes, "left": left, "right": right, "before": before, "after": after}


# ---------------------------------------------------------------------------
# Parts the letters share
# ---------------------------------------------------------------------------

STEM = 80      # room before an upright stem
FLICK = 128    # room after a stem that ends in a flick
N = 250        # from one leg of n to the other


def minim(x: float = 0, top: float = X, foot: bool = True, press: float = 1.14) -> Stroke:
    """The short upright stroke of i, n, m, u: begun with a dab, ended with a flick."""
    if foot:
        return Stroke([(x + 4, top, press), (x, top - 150), (x + 1, 80), (x + 34, 6, 0.9), (x + 94, 36, 0.36)])
    return Stroke([(x + 4, top, press), (x, top * 0.5), (x, 0, 0.95)])


def arch(x: float = 0, wide: float = N, top: float = X, foot: bool = True) -> Stroke:
    """The stroke that springs from a stem, goes over and comes down as the next leg."""
    knots = [(x + 2, top - 176, 0.5), (x + 62, top - 46, 0.82), (x + wide * 0.6, top + 4),
             (x + wide - 14, top - 64), (x + wide, top - 196, 1.0, -90)]
    if foot:
        knots += [(x + wide + 1, 80), (x + wide + 34, 6, 0.9), (x + wide + 94, 36, 0.36)]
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

    The pen climbs away from the stem to the right, turns over at the top and
    comes straight down.
    """
    knots = [(x + 22, top - 236, 0.5), (x + 120, top - 152, 0.85), (x + 216, top - 62),
             (x + 180, top - 2), (x + 86, top - 12), (x + 16, top - 86), (x, top - 204, 1.0, -90)]
    if foot:
        knots += [(x + 1, 80), (x + 34, 6, 0.9), (x + 94, 36, 0.36)]
    else:
        knots += [(x, 0, 0.95)]
    return Stroke(knots)


def tail(x: float, top: float = X) -> Stroke:
    """The long tail of the manuscript's 9, thinning as it sweeps away to the left."""
    return Stroke([(x + 4, top, 1.1), (x, 150), (x - 16, -100), (x - 92, -262, 0.72), (x - 214, D - 14, 0.36)])


def dot(x: float, y: float = X + 176) -> Stroke:
    """The mark over i: a dab with the hint of a tail."""
    return Stroke([(x + 4, y + 20, 1.2), (x + 12, y - 8, 1.1), (x - 8, y - 36, 0.55)])


def curl(x: float, y: float, side: int = 1, wide: float = 112, deep: float = 150) -> list[tuple]:
    """Knots of the small loop at the end of a gallows' bar (side 1 on the right, -1 on the left)."""
    return [(x + side * wide * 0.7, y - 6, 0.8), (x + side * wide, y - deep * 0.45, 0.72),
            (x + side * wide * 0.56, y - deep, 0.68), (x + side * wide * 0.04, y - deep * 0.56, 0.62),
            (x + side * wide * 0.4, y - 2, 0.5)]


def rise(x: float, y: float) -> list[tuple]:
    """Knots of the loop a gallows' bar turns up into at its right end, as large as the loop of h."""
    return [(x + 86, y + 22), (x + 198, y + 84), (x + 208, y + 138), (x + 146, y + 172), (x + 62, y + 142),
            (x + 8, y + 70)]


def stem(x: float = 0, top: float = C, foot: bool = False) -> Stroke:
    """The upright of a capital."""
    if foot:
        return Stroke([(x + 3, top, 1.08), (x, top * 0.5), (x + 1, 80), (x + 34, 6, 0.9), (x + 94, 36, 0.36)])
    return Stroke([(x + 3, top, 1.08), (x, top * 0.5), (x, 0, 0.95)])


def flag(x: float = 0, top: float = C, reach: float = 120) -> list[tuple]:
    """Knots of the dab that overhangs a capital's stem on the left, where its bar begins."""
    return [(x - reach, top - 74, 1.12), (x - reach * 0.55, top - 6), (x + 40, top + 2)]


def bowl(x: float = 0, wide: float = 288, top: float = X) -> Stroke:
    """The bowl of b and p, springing from the stem and closing on it."""
    return Stroke([(x + 2, top - 184, 0.5), (x + 64, top - 44, 0.85), (x + wide * 0.56, top + 4),
                   (x + wide - 34, top - 64), (x + wide, top * 0.49, 1.05), (x + wide - 46, 52),
                   (x + wide * 0.5, -4), (x + 48, 26, 0.85), (x, 84, 0.55)])


def cup(x: float = 0, wide: float = 250, top: float = X) -> Stroke:
    """The first half of u and y: down, round and up into the next stem."""
    return Stroke([(x + 4, top, 1.14), (x, top - 150), (x + 10, 92), (x + wide * 0.28, 8), (x + wide * 0.56, 0),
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
letter("d", [Stroke([(246, 772, 1.16), (156, 808), (74, 742), (112, 604), (254, 424), (322, 232, 1.05), (274, 60),
                     (162, -4), (42, 60), (0, 190, 1.05), (60, 330), (172, X + 4), (268, X - 12, 0.6)])],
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

# At the end of a word h may run on below the line, as the manuscript's last strokes do.
letter("h.fin", [gallows(),
                 Stroke([(2, X - 176, 0.5), (62, X - 46, 0.82), (N * 0.6, X + 4), (N - 14, X - 64),
                         (N, X - 196, 1.0, -90), (N - 6, 40), (N - 50, -120, 0.8), (N - 150, -212, 0.55),
                         (N - 262, -226, 0.36)])], 0, N, before=STEM, after=40)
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

letter("A", [Stroke([(96, C - 52, 1.12), (150, C - 2), (214, C, 0.95), (300, 420), (398, 80), (432, 8, 0.9),
                     (490, 36, 0.36)]),
             Stroke([(210, C - 16, 0.62), (112, 400, 0.7), (0, 0, 1.05)]),
             Stroke([(92, 300, 0.6), (334, 300, 0.62)])], 0, 400, before=66, after=FLICK)
letter("B", [stem(),
             Stroke(flag() + [(206, C - 30), (300, 624), (246, 462), (120, 410), (0, BAR + 2, 0.6)]),
             Stroke([(0, BAR + 2, 0.6), (176, 408), (318, 326), (356, 188), (284, 50), (140, 2), (0, 0, 0.9)])],
       -60, 356, before=66)
letter("C", [cee(0, 430, C)], 0, 430, after=44)
letter("D", [stem(),
             Stroke(flag() + [(252, C - 34), (418, 610), (452, 390), (380, 150), (210, 12), (0, 0, 0.9)])],
       -60, 452, before=66)
# E is the manuscript's c, large, with a tongue.
letter("E", [cee(0, 410, C), Stroke([(24, BAR, 0.7), (190, BAR + 4), (316, BAR + 20, 1.14)])], 0, 410, after=44)
letter("F", [stem(),
             Stroke(flag() + [(140, C - 6)] + rise(130, C - 6) + [(124, C + 2, 0.5)]),
             Stroke([(0, BAR + 4, 0.8), (150, BAR), (270, BAR + 20, 1.14)])], -50, 330, before=66, after=20)
letter("G", [cee(0, 440, C, lip=False),
             Stroke([(229, -3, 1.0), (360, 34), (430, 150), (434, 330, 1.1)]),
             Stroke([(296, 326, 0.8), (488, 332, 1.14)])], 0, 446)
# H is built as the manuscript's twin-stemmed gallows: a plain stem, a bar, and a stem with the loop.
letter("H", [stem(), gallows(340, C + 60, foot=True), Stroke([(0, BAR, 0.8), (340, BAR, 0.8)]),
             Stroke(flag(0, C, 100)[:2] + [(3, C, 1.0)])], -40, 340, before=66, after=FLICK)
letter("I", [stem(), Stroke([(-96, C - 14, 1.1), (0, C), (96, C + 8, 0.8)]),
             Stroke([(-96, -6, 0.8), (0, 0), (96, 12, 1.1)])], -96, 96, before=66, after=66)
letter("J", [Stroke([(3, C, 1.08), (0, 300), (-18, 60), (-90, -80, 0.8), (-200, -110, 0.5)]),
             Stroke([(-150, C - 20, 1.1), (-60, C + 2), (3, C, 0.9)])], -150, 0, before=66, after=STEM)
letter("K", [stem(), Stroke(flag(0, C, 100)[:2] + [(3, C, 1.0)]),
             Stroke([(350, C, 1.16), (200, 560), (8, 392, 0.6)]),
             Stroke([(70, 450, 0.7), (200, 250), (318, 40), (378, 4, 0.85), (436, 40, 0.36)])], -40, 340,
       before=66, after=FLICK)
letter("L", [stem(), Stroke(flag(0, C, 100)[:2] + [(3, C, 1.0)]),
             Stroke([(0, 0, 1.0), (170, -4), (300, 34, 0.4)])], -40, 270, before=66, after=50)
letter("M", [Stroke([(26, C, 1.08), (10, 380), (0, 0, 0.95)]),
             Stroke([(26, C, 1.0), (130, 480), (238, 250, 1.0)]),
             Stroke([(238, 250, 0.66), (350, 500, 0.7), (446, C, 0.8)]),
             Stroke([(448, C, 1.08), (462, 380), (474, 78), (508, 6, 0.9), (568, 36, 0.36)])], 0, 474,
       before=STEM, after=FLICK)
letter("N", [Stroke([(3, C, 1.0), (0, 0, 0.95)]), Stroke(flag(0, C, 100)[:2] + [(3, C, 1.0)]),
             Stroke([(3, C, 1.0), (170, 400), (340, 6, 1.0)]),
             Stroke([(340, 6, 0.8), (340, 400, 0.9), (346, C + 20, 1.12)])], -40, 346, before=66, after=STEM)
letter("O", [oval(0, 470, C)], 0, 470)
letter("P", [stem(),
             Stroke(flag() + [(216, C - 30), (318, 610), (262, 428), (126, 372), (0, 372, 0.6)])],
       -60, 318, before=66, after=40)
letter("Q", [oval(0, 470, C), Stroke([(226, 96, 1.0), (330, -60), (450, -128, 0.7), (560, -110, 0.36)])],
       0, 470)
letter("R", [stem(),
             Stroke(flag() + [(216, C - 30), (318, 620), (262, 448), (126, 396), (0, 394, 0.6)]),
             Stroke([(130, 398, 0.8), (240, 220), (332, 40), (390, 4, 0.85), (448, 40, 0.36)])],
       -60, 350, before=66, after=FLICK)
letter("S", [Stroke([(330, 632, 1.16), (252, 764), (146, 790), (50, 716), (42, 596), (132, 462), (262, 346),
                     (330, 214), (292, 76), (172, -2), (60, 30), (-4, 136, 1.14)])], 0, 330)
# T is the manuscript's single-stemmed gallows: a bar with a small loop hanging at one end and rising at the other.
letter("T", [stem(),
             Stroke(list(reversed(curl(-250, C, -1))) + [(-120, C + 10), (0, C), (110, C - 8)]
                    + rise(110, C - 6) + [(104, C + 2, 0.5)])], -330, 300, before=40, after=20)
letter("U", [big(cup(), 1.5, C / X), stem(380, C, foot=True)], 0, 380, before=STEM, after=FLICK)
letter("V", [Stroke([(0, C, 1.12), (80, 480), (196, 2, 0.95)], start=-70),
             Stroke([(200, 10, 0.7), (310, 320, 0.85), (392, 640), (392, C + 2, 1.14)])], 0, 396, before=60, after=60)
letter("W", [Stroke([(0, C, 1.12), (76, 480), (180, 2, 0.95)], start=-70),
             Stroke([(184, 10, 0.7), (270, 330, 0.8), (340, C - 60, 0.9)]),
             Stroke([(340, C - 40, 1.0), (416, 480), (520, 2, 0.95)], start=-70),
             Stroke([(524, 10, 0.7), (634, 320, 0.85), (716, 640), (716, C + 2, 1.14)])], 0, 720, before=60, after=60)
letter("X", [Stroke([(0, C, 1.12), (180, 400), (354, 30), (412, 2, 0.8), (466, 36, 0.36)]),
             Stroke([(388, C, 1.14), (200, 400, 0.6), (10, 0, 1.12)])], 0, 400, before=50, after=70)
letter("Y", [Stroke([(0, C, 1.12), (80, 560), (196, 380, 0.9)], start=-66),
             Stroke([(396, C, 1.14), (300, 540, 0.8), (200, 380, 0.9), (196, 200), (196, 0, 0.95)])],
       0, 396, before=60, after=60)
letter("Z", [Stroke([(0, C - 10, 1.12), (180, C + 4), (380, C - 4)]),
             Stroke([(380, C - 4, 0.64), (10, 4, 0.64)]),
             Stroke([(10, 4, 1.0), (230, -4), (404, 36, 0.36)])], 0, 384, after=50)

# Joined, T and h make the manuscript's twin-stemmed gallows: the bar of T
# runs on over the stem of h and turns into its loop.
TH = 320
letter("T_h", [stem(),
               Stroke(list(reversed(curl(-250, C, -1))) + [(-120, C + 10), (0, C), (170, C - 10),
                      ] + rise(TH, C) + [(TH, C - 50, 1.0, -90), (TH, 0, 0.95)]),
               arch(TH)], -330, TH + N, before=40, after=FLICK)

# ---------------------------------------------------------------------------
# Figures: 4, 8 and 9 are the manuscript's own q, d and y
# ---------------------------------------------------------------------------

F = 640

letter("zero", [oval(0, 330, F)], 0, 330)
letter("one", [stem(0, F), Stroke([(-120, F - 120, 0.7), (-50, F - 40, 0.9), (3, F, 1.0)])], -80, 0,
       before=70, after=90)
letter("two", [Stroke([(8, F - 130, 1.14), (110, F + 4), (236, F - 80), (214, F - 250), (110, 180), (4, 2, 1.0)]),
               Stroke([(4, 2, 1.0), (170, -2), (292, 34, 0.36)])], 0, 270)
letter("three", [Stroke([(18, F - 80, 1.14), (126, F + 4), (236, F - 90), (200, F - 232), (104, F - 290, 0.7)]),
                 Stroke([(104, F - 290, 0.7), (230, 300), (282, 170), (206, 24), (98, -4), (0, 66, 1.14)])],
       0, 282)
letter("four", [Stroke([(236, F, 1.0), (120, 420, 0.8), (0, 196, 1.0)]),
                Stroke([(0, 196, 1.0), (180, 192), (340, 204, 0.8)]),
                Stroke([(240, F, 1.08), (236, 300), (236, 0, 0.95)])], 0, 300)
letter("five", [Stroke([(56, F, 1.1), (160, F + 2), (270, F + 10, 1.1)]),
                Stroke([(56, F, 1.0), (46, F - 130), (36, F - 262, 0.9)]),
                Stroke([(36, F - 262, 0.8), (160, 398), (270, 300), (284, 170), (210, 30), (100, -4), (0, 62, 1.14)])],
       0, 284)
letter("six", [Stroke([(252, F - 40, 1.14), (160, F + 4), (50, 480), (6, 220), (70, 40), (160, -4), (262, 70),
                       (284, 200), (210, 330), (100, 330), (20, 250, 0.6)])], 0, 284)
letter("seven", [Stroke([(0, F - 6, 1.12), (150, F + 4), (290, F - 2)]),
                 Stroke([(290, F - 2, 0.75), (180, 320, 0.9), (120, 0, 1.0)])], 0, 290)
letter("eight", [Stroke([(150, F + 4), (64, F - 110), (150, F - 262), (268, 180), (150, -4), (26, 176),
                         (150, F - 262), (232, F - 110)], closed=True)], 26, 268)
letter("nine", [oval(0, 250, F, 290),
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
