#!/usr/bin/env python3
"""Draw words straight from the pen paths, without building the font.

    python3 font/proof.py out.png "Shekhinah" "The Divine Feminine"
    python3 font/proof.py out.png --paths "Sh"      # also show the pen's path

For looking at a letter while it is being drawn. Lines are set at one size.
Along a word the letters are taken in their four writings in turn, as the font
takes them. Joined and last forms are asked for by name: "{T_h}e", "{h.fin}".
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import importlib

import pen
import letters as letters_module
import build_font

PAPER = (233, 220, 190)
INK = (58, 40, 24)
OVER = 3   # drawn this many times too large, then brought down


NAMES = {" ": "space", ".": "period", ",": "comma", ":": "colon", ";": "semicolon", "!": "exclam",
         "?": "question", "-": "hyphen", "\u2013": "endash", "\u2014": "emdash", "'": "quotesingle",
         '"': "quotedbl", "\u2019": "quoteright", "\u2018": "quoteleft", "\u201d": "quotedblright",
         "\u201c": "quotedblleft", "(": "parenleft", ")": "parenright", "/": "slash", "&": "ampersand",
         "0": "zero", "1": "one", "2": "two", "3": "three", "4": "four", "5": "five", "6": "six",
         "7": "seven", "8": "eight", "9": "nine"}


def names(line: str) -> list[str]:
    """The letters of a line; {name} asks for a letter by its name, as in {h.fin}."""
    found, i = [], 0
    while i < len(line):
        if line[i] == "{" and "}" in line[i:]:
            end = line.index("}", i)
            found.append(line[i + 1:end])
            i = end + 1
        else:
            found.append(NAMES.get(line[i], line[i]))
            i += 1
    return found


def draw(lines: list[str], size: float = 0.36, paths: bool = False, varied: bool = True) -> Image.Image:
    importlib.reload(letters_module)
    table = letters_module.LETTERS
    scale = size * OVER
    line_height = int(1500 * scale)
    widest = 0
    placed = []
    for row, line in enumerate(lines):
        x = 420.0
        turn = 0
        for name in names(line):
            if name not in table:
                continue
            entry = table[name]
            origin = x + entry["before"] - entry["left"]
            placed.append((row, origin, entry, name, turn))
            turn = (turn + 1) % 4 if len(name) == 1 and name.isalpha() else 0
            x += entry["before"] + (entry["right"] - entry["left"]) + entry["after"]
        widest = max(widest, x)
    image = Image.new("RGB", (int((widest + 500) * scale), line_height * len(lines) + int(100 * scale)), PAPER)
    brush = ImageDraw.Draw(image)

    def at(px, py, row, origin):
        return ((origin + px) * scale, (row * 1500 + 1100 - py) * scale)

    for row, origin, entry, name, turn in placed:
        if not entry["strokes"]:
            continue
        hand = build_font.hand_for(name, turn if varied else 0)
        shape = pen.rough(pen.ink(entry["strokes"], hand), hand)
        polygons = [shape] if shape.geom_type == "Polygon" else list(shape.geoms)
        for polygon in polygons:
            brush.polygon([at(px, py, row, origin) for px, py in polygon.exterior.coords], fill=INK)
            for hole in polygon.interiors:
                brush.polygon([at(px, py, row, origin) for px, py in hole.coords], fill=PAPER)
        if paths:
            import math
            lean = math.tan(math.radians(pen.SLANT))
            for stroke in entry["strokes"]:
                for knot in stroke.knots:
                    px, py = at(knot[0] + knot[1] * lean, knot[1] + pen.LIFT, row, origin)
                    brush.ellipse([px - 7, py - 7, px + 7, py + 7], fill=(230, 60, 40))
    for row in range(len(lines)):
        for height, colour in ((0, (200, 120, 120)), (letters_module.X + 62, (150, 170, 200))):
            y = (row * 1500 + 1100 - height) * scale
            brush.line([(0, y), (image.width, y)], fill=colour, width=1)
    return image.resize((image.width // OVER, image.height // OVER), Image.LANCZOS)


if __name__ == "__main__":
    args = sys.argv[1:]
    show_paths = "--paths" in args
    args = [a for a in args if a != "--paths"]
    size = 0.36
    if "--size" in args:
        size = float(args[args.index("--size") + 1])
        del args[args.index("--size"):args.index("--size") + 2]
    draw(args[1:], size=size, paths=show_paths).save(args[0])
    print("wrote", args[0])
