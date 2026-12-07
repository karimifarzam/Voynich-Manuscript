#!/usr/bin/env python3
"""Cut the pieces of the sky and the title.

The backdrop is the star chart of f68r on its own vellum. Its sun and its moon
are lifted out of it, to stand beside the face from the middle of the star
wheel, and the places they leave are filled with bare vellum made from the
chart's own colour and grain. The twelve zodiac medallions, the face, the sun
and the moon are cut as round paper pieces.

The camera comes to the chart from below, in one move up from the top of the
pipes page (f78r). For that the chart is written out with the vellum of its
own sheet running on below it, without the faces, the stars and the labels
drawn there, and the pipes page is written out as its ink and paint alone,
which the film lays on that vellum. So the two pages share one ground, and
nothing but the camera moves.

Written to public/layers/sky/ (git-ignored):
    chart.jpg        the star chart, without its sun and moon, and below it
                     the vellum the camera rises across
    chart_bare.jpg   the chart's own stretch of vellum with nothing drawn on
                     it; the film lays it over the middle of the chart to
                     clear room for the title
    pipes.jpg        the ink and paint of the top of f78r, on white, without
                     the page's number
    *.png            the round pieces
and src/sky.manifest.json, which lists them for the film.

Usage:
    python3 scripts/fetch_sources.py --all
    python3 scripts/build_sky.py

All coordinates are pixels in the full-size Yale scans.
Images: Beinecke Rare Book and Manuscript Library, Yale University.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import cv2
import numpy as np

from sky_look_test import ZODIAC, disc, scan

PROJECT = Path(__file__).resolve().parent.parent
OUT = PROJECT / "public" / "layers" / "sky"
MANIFEST = PROJECT / "src" / "sky.manifest.json"

FOLDOUT = "img_1006196.png"
CHART = (660, 388, 4184, 2370)      # the star fields of f68r1 and f68r2, 16:9
PLATE = (2112, 1188)                # a tenth larger than the frame, for the push in
VELLUM_TO = 3450                    # the sheet runs on below the chart as far as this
TALL = 2440                         # rows of the chart with the vellum below it
STAR = 80                           # no star is taller than this, in rows of the plate
PEN = 55                            # pen and paint stand this far from the vellum's tone; a stain does not
GRAIN = (2700, 2900, 3212, 3412)    # a stretch of the foldout with nothing drawn on it
# Round pieces: centre x, centre y, radius.
SUN = (1228, 778, 224)
MOON = (3549, 929, 198)
FACE = (5925, 1808, 192)
BELOW = ((1200, 2636, 240), (3492, 2584, 236))          # two more faces, just under the chart
PIPES = ("f78r_1006214.png", (480, 205, 2380, 1256))    # the page from its top to the rim of the pool
FOLIO = (1815, 205, 2000, 300)                          # the page's number, in a later hand
RANDOM = np.random.default_rng(408)


def tone_of(page: np.ndarray) -> np.ndarray:
    """The colour of the page's vellum at each place, read from the bare
    vellum round it: the page with everything drawn on it smoothed away."""
    height, width = page.shape[:2]
    small = cv2.resize(page, (width // 4, height // 4), interpolation=cv2.INTER_AREA)
    # Bare vellum is close to the usual colour of the page round it; the
    # page's colour changes from one panel of the foldout to the next.
    lab = cv2.cvtColor(small, cv2.COLOR_BGR2LAB).astype(np.float32)
    usual = cv2.cvtColor(cv2.medianBlur(small, 61), cv2.COLOR_BGR2LAB).astype(np.float32)
    chroma = np.hypot(lab[..., 1] - usual[..., 1], lab[..., 2] - usual[..., 2])
    clear = (np.abs(lab[..., 0] - usual[..., 0]) < 7) & (chroma < 4)
    clear = cv2.erode(clear.astype(np.float32), np.ones((3, 3), np.uint8))[..., None]
    total = np.zeros_like(small, np.float32)
    weight = np.full(small.shape[:2] + (1,), 1e-4, np.float32)
    for step, sigma in enumerate((6, 18, 60)):
        share = 0.03**step
        total += share * cv2.GaussianBlur(small.astype(np.float32) * clear, (0, 0), sigma)
        weight += share * cv2.GaussianBlur(clear, (0, 0), sigma)[..., None]
    return cv2.resize(total / weight, (width, height), interpolation=cv2.INTER_CUBIC)


def bare(tone: np.ndarray, grain: np.ndarray) -> np.ndarray:
    """Vellum with nothing drawn on it: the page's tone, with grain."""
    height, width = tone.shape[:2]
    return tone + np.tile(grain, (height // grain.shape[0] + 1, width // grain.shape[1] + 1))[:height, :width, None]


def below(sheet: np.ndarray, tone: np.ndarray, empty: np.ndarray) -> np.ndarray:
    """The sheet below the chart without the stars and the labels drawn on
    it. The sheet's own fold and stains stay. A star that the chart's lower
    edge runs through is kept whole."""
    apart = np.abs(cv2.GaussianBlur(sheet, (0, 0), 1.5) - tone).max(axis=2)
    marked = cv2.dilate((apart > 12).astype(np.uint8), np.ones((5, 5), np.uint8))
    count, parts, stats, _ = cv2.connectedComponentsWithStats(marked, connectivity=8)
    # A mark is a drawing if the pen or the paint is somewhere in it.
    drawn = np.zeros(count, bool)
    drawn[np.unique(parts[apart > PEN])] = True
    drawn[0] = False
    top, foot = stats[:, cv2.CC_STAT_TOP], stats[:, cv2.CC_STAT_TOP] + stats[:, cv2.CC_STAT_HEIGHT]
    drawn &= ~((top <= 2) & (foot <= STAR))
    gone = cv2.dilate(drawn[parts].astype(np.uint8), np.ones((13, 13), np.uint8))
    gone = cv2.GaussianBlur(gone.astype(np.float32), (0, 0), 3)[..., None]
    return sheet * (1 - gone) + empty * gone


def ink_of(page: np.ndarray, fade: int) -> np.ndarray:
    """What is drawn and painted on the page, on white: laid on another
    vellum with a multiply, it reads as drawn there. The top fades in over
    `fade` rows, so that the stretch has no edge; its foot is never seen."""
    ink = np.clip(page.astype(np.float32) / tone_of(page), 0, 1)
    # The page's own grain and stains are left behind; the pen and the paint are kept.
    ink = 1 - np.clip((1 - ink - 0.035) / 0.965, 0, 1)
    shown = np.clip(np.arange(page.shape[0], dtype=np.float32) / fade, 0, 1)
    return 255 * (1 - (1 - ink) * shown[:, None, None])


def grain_of(patch: np.ndarray) -> np.ndarray:
    """The patch's fine texture with where each ripple falls scrambled, which
    gives a tile that repeats with no seam and no pattern."""
    gray = cv2.cvtColor(patch, cv2.COLOR_BGR2GRAY).astype(np.float32)
    gray = np.clip(gray - cv2.GaussianBlur(gray, (0, 0), 8), -18, 18)
    strength = np.abs(np.fft.fft2(gray))
    phase = np.angle(np.fft.fft2(RANDOM.standard_normal(gray.shape)))
    tile = np.real(np.fft.ifft2(strength * np.exp(1j * phase))).astype(np.float32)
    return tile * (gray.std() / tile.std())


def save(name: str, image: np.ndarray) -> str:
    file = OUT / name
    options = [cv2.IMWRITE_JPEG_QUALITY, 92] if file.suffix == ".jpg" else []
    cv2.imwrite(str(file), np.clip(image, 0, 255).astype(np.uint8), options)
    return f"layers/sky/{name}"


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    foldout = scan(FOLDOUT)
    left, top, right, bottom = CHART
    per_pixel = PLATE[0] / (right - left)
    # The chart, and under it the rest of its sheet down to VELLUM_TO.
    rows = PLATE[1] + round((VELLUM_TO - bottom) * PLATE[1] / (bottom - top))
    sheet = np.vstack([
        cv2.resize(foldout[top:bottom, left:right], PLATE, interpolation=cv2.INTER_AREA),
        cv2.resize(foldout[bottom:VELLUM_TO, left:right], (PLATE[0], rows - PLATE[1]), interpolation=cv2.INTER_AREA),
    ]).astype(np.float32)
    x0, y0, x1, y1 = GRAIN
    grain = grain_of(cv2.resize(foldout[y0:y1, x0:x1], None, fx=per_pixel, fy=per_pixel, interpolation=cv2.INTER_AREA))
    tone = tone_of(sheet.astype(np.uint8))
    empty = bare(tone, grain)

    # Lift the chart's own sun and moon out of it, and the two faces under it.
    down, across = np.mgrid[:rows, : PLATE[0]]
    gone = np.zeros((rows, PLATE[0]), np.float32)
    for x, y, radius in (SUN, MOON, *BELOW):
        away = np.hypot(across - (x - left) * per_pixel, down - (y - top) * per_pixel)
        gone = np.maximum(gone, np.clip(((radius + 16) * per_pixel - away) / 6, 0, 1))
    chart = sheet * (1 - gone[..., None]) + empty * gone[..., None]
    # The vellum runs on below the chart: the rest of the sheet without its
    # drawings, and below that the same vellum again, turned over.
    chart[PLATE[1]:] = below(chart[PLATE[1]:], tone[PLATE[1]:], empty[PLATE[1]:])
    chart = cv2.copyMakeBorder(chart, 0, TALL - rows, 0, 0, cv2.BORDER_REFLECT_101)

    name, (left, top, right, bottom) = PIPES
    per_pixel = 1920 / (right - left)
    pipes = scan(name)[top:bottom, left:right]
    pipes = cv2.resize(pipes, (1920, round((bottom - top) * per_pixel)), interpolation=cv2.INTER_AREA)
    pipes = ink_of(pipes, fade=36)
    x0, y0, x1, y1 = (round((at - edge) * per_pixel) for at, edge in zip(FOLIO, (left, top, left, top)))
    pipes[y0:y1, x0:x1] = 255

    manifest = {
        "chart": save("chart.jpg", chart),
        "bare": save("chart_bare.jpg", empty[: PLATE[1]]),
        "pipes": save("pipes.jpg", pipes),
        "zodiac": [
            save(f"{place + 1:02d}_{label.lower().replace(', ', '_')}.png", disc(file, x, y, radius, 400))
            for place, (label, file, x, y, radius) in enumerate(ZODIAC)
        ],
        "face": save("face.png", disc(FOLDOUT, *FACE, 600)),
        "sun": save("sun.png", disc(FOLDOUT, *SUN, 400)),
        "moon": save("moon.png", disc(FOLDOUT, *MOON, 400)),
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"wrote {len(manifest['zodiac']) + 6} pieces to {OUT} and {MANIFEST}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
