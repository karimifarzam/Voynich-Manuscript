#!/usr/bin/env python3
"""Write out the film's title as the pen wrote it.

The title is lettered in Voynich English (font/). The film does not set it
as type: it writes it on the page, stroke by stroke. For that it needs two
things for every letter of the title: the letter's outline, as the font holds
it, and the way the pen went through it (font/letters.py and font/pen.py,
which the font itself is built from).

This script sets the two lines with the font as a browser would: T and h
joined, the last h and the last e of a word in their own forms, and each
letter in its four writings in turn. It then writes out, for each letter in
its place, the outline and the pen's way through it.

    python3 scripts/build_title.py

Writes src/title.manifest.json. Lengths in it are in the font's units, a
thousand to the height of the type, with y upward from the line the letters
stand on. Needs fontTools, uharfbuzz, shapely and numpy:

    pip install "fonttools[woff]" uharfbuzz shapely numpy
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

PROJECT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT / "font"))
import build_font  # noqa: E402
import pen  # noqa: E402
from letters import LETTERS  # noqa: E402

MANIFEST = PROJECT / "src" / "title.manifest.json"

LINES = ["Shekhinah", "The Divine Feminine"]


def number(value: float) -> str:
    return f"{value:.1f}".rstrip("0").rstrip(".")


def written(name: str) -> tuple[str, int]:
    """The letter a glyph of the font is, and which of its four writings."""
    letter, _, turn = name.partition(".alt")
    return letter, int(turn or 0)


def line(text: str, shaper: hb.Font, outlines) -> dict:
    buffer = hb.Buffer()
    buffer.add_str(text)
    buffer.guess_segment_properties()
    hb.shape(shaper, buffer, {"kern": True, "liga": True, "calt": True})
    glyphs, x = [], 0
    for info, place in zip(buffer.glyph_infos, buffer.glyph_positions):
        name = shaper.glyph_to_string(info.codepoint)
        letter, turn = written(name)
        entry = LETTERS[letter]
        if entry["strokes"]:
            drawing = SVGPathPen(outlines, ntos=number)
            outlines[name].draw(drawing)
            # The pen's way, by the hand that wrote this glyph of the font
            # (build_font.glyph).
            hand = build_font.hand_for(letter, turn)
            shift = entry["before"] - entry["left"]
            strokes = []
            for points, press in pen.travel(entry["strokes"], hand):
                flat = []
                for (px, py), pressed in zip(points, press):
                    flat += [round(px + shift, 1), round(py, 1), round(float(pressed), 3)]
                strokes.append(flat)
            glyphs.append({
                "name": name,
                "x": x + place.x_offset,
                "y": place.y_offset,
                "outline": drawing.getCommands(),
                "nibAngle": round(pen.NIB_ANGLE + hand.angle, 2),
                "strokes": strokes,
            })
        x += place.x_advance
    return {"text": text, "advance": x, "glyphs": glyphs}


def build() -> None:
    shaper = hb.Font(hb.Face(hb.Blob.from_file_path(str(build_font.OTF))))
    outlines = TTFont(str(build_font.OTF)).getGlyphSet()
    title = {
        "font": f"{build_font.FAMILY} {build_font.VERSION}",
        "unitsPerEm": 1000,
        # Half the nib's width and half its thickness.
        "nib": list(pen.NIB),
        "lines": [line(text, shaper, outlines) for text in LINES],
    }
    MANIFEST.write_text(json.dumps(title, separators=(",", ":")) + "\n")
    for row in title["lines"]:
        strokes = sum(len(glyph["strokes"]) for glyph in row["glyphs"])
        print(f'{row["text"]}: {" ".join(glyph["name"] for glyph in row["glyphs"])} '
              f'({strokes} strokes, {row["advance"]} units wide)')
    print(f"wrote {MANIFEST.relative_to(PROJECT)} ({MANIFEST.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    build()
