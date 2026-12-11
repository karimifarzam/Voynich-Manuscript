#!/usr/bin/env python3
"""Build the Voynich English font from the pen paths in letters.py.

    python3 font/build_font.py              # the font, and the specimen sheet
    python3 font/build_font.py --no-sheet   # the font only

Writes font/VoynichEnglish-Regular.otf, the same font as
public/fonts/VoynichEnglish-Regular.woff2 for the web, and font/specimen.jpg.
The film writes its title along the same pen paths: run
scripts/build_title.py after this.

Needs fontTools (with brotli, for the .woff2), shapely, numpy and Pillow:

    pip install "fonttools[woff]" shapely numpy Pillow

Each letter is drawn four times, by a hand that strays a little each time,
and the font takes them in turn along a word (the `calt` feature), so that
two of the same letter near each other are not the same shape. T and h join
into the manuscript's twin-stemmed gallows (`liga`). An h that ends a word
runs on below the line and away under it, and the tongue of an e that ends a
word runs out to the right (`calt`). With the first stylistic set (`ss01`) an n or
m that ends a word throws its foot back over itself, as the manuscript's does.
"""
from __future__ import annotations

import sys
import zlib
from pathlib import Path

from fontTools import agl
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.misc.timeTools import timestampFromString
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.ttLib import TTFont
from shapely import affinity

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pen  # noqa: E402
from letters import LETTERS, X, C  # noqa: E402

FAMILY = "Voynich English"
FILE = "VoynichEnglish-Regular"
VERSION = "2.000"
DATED = "Fri Dec 11 12:00:00 2026"
OTF = HERE / f"{FILE}.otf"
WOFF2 = HERE.parent / "public" / "fonts" / f"{FILE}.woff2"
SHEET = HERE / "specimen.jpg"
HAND = HERE / "manuscript-hand.jpg"   # two lines of f78r, for the specimen

TURNS = 4    # how many times each letter is drawn
ASCENT, DESCENT = 980, -380
ALPHABET = [chr(c) for c in range(ord("a"), ord("z") + 1)] + [chr(c) for c in range(ord("A"), ord("Z") + 1)]


def hand_for(name: str, turn: int) -> pen.Hand:
    """The hand that writes a letter for the nth time. The first is the letter as drawn."""
    seed = zlib.crc32(f"{name}/{turn}".encode())
    if turn == 0:
        return pen.Hand(seed)
    hand = pen.Hand(seed, size=6.0)
    hand.weight = 1 + float(hand.rng.normal(0, 0.04))
    hand.angle = float(hand.rng.normal(0, 3.0))
    hand.lean = float(hand.rng.normal(0, 1.1))
    hand.rise = float(hand.rng.normal(0, 5.0))
    return hand


def glyph(name: str, turn: int = 0):
    """A letter's outline as a charstring, its width and its left edge."""
    entry = LETTERS[name]
    advance = round(entry["before"] + entry["right"] - entry["left"] + entry["after"])
    drawing = T2CharStringPen(advance, None)
    left = 0
    if entry["strokes"]:
        hand = hand_for(name, turn)
        shape = affinity.translate(pen.rough(pen.ink(entry["strokes"], hand), hand),
                                   entry["before"] - entry["left"], 0)
        left = round(shape.bounds[0])
        for contour in pen.outline(shape):
            drawing.moveTo(tuple(contour[0][0]))
            for curve in contour:
                drawing.curveTo(tuple(curve[1]), tuple(curve[2]), tuple(curve[3]))
            drawing.closePath()
    return drawing.getCharString(), advance, left


def features() -> str:
    base = " ".join(ALPHABET)
    turns = [" ".join(f"{letter}.alt{turn}" for letter in ALPHABET) for turn in range(1, TURNS)]
    lines = [
        "languagesystem DFLT dflt;",
        "languagesystem latn dflt;",
        f"@base = [{base}];",
    ]
    lines += [f"@alt{turn} = [{group}];" for turn, group in enumerate(turns, 1)]
    lines += [
        f"@letter = [{base} h.fin e.fin n.fin m.fin T_h];",
        "feature liga {",
        "    sub T h by T_h;",
        "} liga;",
        "feature ss01 {",
        "    ignore sub [n m]' @letter;",
        "    sub n' by n.fin;",
        "    sub m' by m.fin;",
        "} ss01;",
        "feature calt {",
        "    lookup LAST {",
        "        ignore sub [h e]' @letter;",
        "        sub h' by h.fin;",
        "        sub e' by e.fin;",
        "    } LAST;",
        "    lookup TURNS {",
        "        sub @base @base' by @alt1;",
    ]
    lines += [f"        sub @alt{turn} @base' by @alt{turn + 1};" for turn in range(1, TURNS - 1)]
    lines += [
        "    } TURNS;",
        "} calt;",
        "feature kern {",
        # Small letters without a tall stem sit in under the bar of T and F.
        "    pos [T F] [a c e g m n o p q r s u v w x y z] -60;",
        "    pos [V W Y] [a c e g o q] -50;",
        "    pos [T_h h h.fin k l b] [T F] 40;",
        # The tongue of a last e reaches out: a point after it stands off a little.
        "    pos e.fin [period comma colon semicolon exclam question] 30;",
        # A capital that ends in a flick needs more room before another capital,
        # and so does any capital before one whose bar begins with a loop.
        "    pos [A H K M R U X] [E H I J K L M N T U] 36;",
        "    pos [A H K M R U X] [B D F P R] 100;",
        "    pos [B C D E F G I J L N O P Q S T V W Y Z] [B D F P R] 64;",
        "} kern;",
    ]
    return "\n".join(lines) + "\n"


def build() -> None:
    order = [".notdef", "space"]
    order += [name for name in LETTERS if name != "space"]
    order += [f"{letter}.alt{turn}" for turn in range(1, TURNS) for letter in ALPHABET]
    charstrings, metrics = {}, {}
    box = T2CharStringPen(500, None)
    for points in ([(60, 0), (440, 0), (440, 700), (60, 700)], [(110, 50), (110, 650), (390, 650), (390, 50)]):
        box.moveTo(points[0])
        for point in points[1:]:
            box.lineTo(point)
        box.closePath()
    charstrings[".notdef"], metrics[".notdef"] = box.getCharString(), (500, 60)
    for name in order[1:]:
        letter, _, turn = name.partition(".alt")
        charstrings[name], advance, left = glyph(letter, int(turn or 0))
        metrics[name] = (advance, left)
    cmap = {}
    for name in LETTERS:
        if len(name) == 1:
            cmap[ord(name)] = name
        elif name in agl.AGL2UV:
            cmap[agl.AGL2UV[name]] = name
    cmap[0x00A0] = "space"
    cmap[0x2010] = "hyphen"

    font = FontBuilder(1000, isTTF=False)
    font.setupGlyphOrder(order)
    font.setupCharacterMap(cmap)
    font.setupCFF(FILE, {"FullName": f"{FAMILY} Regular", "FamilyName": FAMILY, "Weight": "Regular"}, charstrings, {})
    font.setupHorizontalMetrics(metrics)
    font.setupHorizontalHeader(ascent=ASCENT, descent=DESCENT, lineGap=0)
    font.setupNameTable({
        "familyName": FAMILY,
        "styleName": "Regular",
        "uniqueFontIdentifier": f"{FILE}-{VERSION}",
        "fullName": f"{FAMILY} Regular",
        "psName": FILE,
        "version": f"Version {VERSION}",
        "description": "English letters drawn in the hand of the Voynich manuscript (Beinecke MS 408), "
                       "for the title of the film Shekhinah: The Divine Feminine.",
    })
    font.setupOS2(sTypoAscender=ASCENT, sTypoDescender=DESCENT, sTypoLineGap=0, usWinAscent=ASCENT,
                  usWinDescent=-DESCENT, sxHeight=X + 67, sCapHeight=C + 67, fsType=0, achVendID="VOYN")
    font.setupPost(underlinePosition=-120, underlineThickness=60)
    addOpenTypeFeaturesFromString(font.font, features())
    # The same letters give the same file: the font is dated by its version, not by the clock.
    font.font["head"].created = font.font["head"].modified = timestampFromString(DATED)
    font.font.recalcTimestamp = False
    font.save(str(OTF))
    web = TTFont(str(OTF), recalcTimestamp=False)
    web.flavor = "woff2"
    WOFF2.parent.mkdir(parents=True, exist_ok=True)
    web.save(str(WOFF2))
    print(f"wrote {OTF.name} ({OTF.stat().st_size // 1024} KB, {len(order)} glyphs) and {WOFF2.relative_to(HERE.parent)}"
          f" ({WOFF2.stat().st_size // 1024} KB)")


def sheet() -> None:
    """A specimen: the title, the manuscript's own writing, the alphabet and a few lines of text."""
    from PIL import Image, ImageDraw, ImageFont

    paper, ink, quiet = (232, 219, 190), (58, 40, 24), (128, 104, 78)
    wide, margin = 2400, 130
    plain, joined = ["-liga", "-calt"], ["liga", "calt"]
    hand = Image.open(HAND).convert("RGB")
    hand = hand.resize((wide - 2 * margin, round(hand.height * (wide - 2 * margin) / hand.width)), Image.LANCZOS)
    rows = [
        ("text", 250, "Shekhinah", joined, ink),
        ("text", 112, "The Divine Feminine", joined, ink),
        ("rule",),
        ("text", 50, "The hand it is drawn from: Beinecke MS 408, folio 78r", joined, quiet),
        ("hand",),
        ("rule",),
        ("text", 96, "ABCDEFGHIJKLM", plain, ink),
        ("text", 96, "NOPQRSTUVWXYZ", plain, ink),
        ("text", 96, "abcdefghijklm nopqrstuvwxyz", plain, ink),
        ("text", 96, "0123456789  . , : ; ! ? ( ) & \u2018 \u2019 \u201c \u201d \u2013", plain, ink),
        ("rule",),
        ("text", 78, "The garden, the baths and the sky of an unread book:", joined, ink),
        ("text", 78, "women bathing in green pools, a rose, and twelve signs turning.", joined, ink),
        ("text", 78, "Thirteen women; then a fourth moon, with the endings thrown.", joined + ["ss01"], ink),
    ]

    def tall(row) -> int:
        return {"rule": 70, "hand": hand.height + 50}.get(row[0]) or int(row[1] * 1.5)

    image = Image.new("RGB", (wide, 2 * margin + sum(tall(row) for row in rows)), paper)
    brush = ImageDraw.Draw(image)
    y = margin
    for row in rows:
        if row[0] == "rule":
            brush.line([(margin, y + 30), (wide - margin, y + 30)], fill=quiet, width=2)
        elif row[0] == "hand":
            image.paste(hand, (margin, y + 10))
        else:
            _, size, text, switches, colour = row
            face = ImageFont.truetype(str(OTF), size, layout_engine=ImageFont.Layout.RAQM)
            brush.text((margin, y + int(size * 1.02)), text, font=face, fill=colour, anchor="ls", features=switches)
        y += tall(row)
    image.save(SHEET, quality=92)
    print(f"wrote {SHEET.name}")


if __name__ == "__main__":
    build()
    if "--no-sheet" not in sys.argv:
        sheet()
