#!/usr/bin/env python3
"""Cut the pieces of the sky and the title.

The backdrop is the star chart of f68r on its own vellum. Its sun and its moon
are lifted out of it, to stand beside the face from the middle of the star
wheel, and the places they leave are filled with bare vellum made from the
chart's own colour and grain. The twelve zodiac medallions, the face, the sun
and the moon are cut as round paper pieces.

Written to public/layers/sky/ (git-ignored):
    chart.jpg        the star chart, without its sun and moon
    chart_bare.jpg   the same stretch of vellum with nothing drawn on it; the
                     film lays it over the middle of the chart to clear room
                     for the title
    pipes.jpg        the pipes of f78r, which the camera rises along on the
                     way to the sky (chest marks painted out, as in the baths)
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

from build_baths import POOL_MARKS, paint_out
from sky_look_test import ZODIAC, disc, scan

PROJECT = Path(__file__).resolve().parent.parent
OUT = PROJECT / "public" / "layers" / "sky"
MANIFEST = PROJECT / "src" / "sky.manifest.json"

FOLDOUT = "img_1006196.png"
CHART = (660, 388, 4184, 2370)      # the star fields of f68r1 and f68r2, 16:9
PLATE = (2112, 1188)                # a tenth larger than the frame, for the push in
GRAIN = (2700, 2900, 3212, 3412)    # a stretch of the foldout with nothing drawn on it
# Round pieces: centre x, centre y, radius.
SUN = (1228, 778, 224)
MOON = (3549, 929, 198)
FACE = (5925, 1808, 192)
PIPES = ("f78r_1006214.png", (480, 205, 2380, 1780))
RANDOM = np.random.default_rng(408)


def bare(page: np.ndarray, grain: np.ndarray) -> np.ndarray:
    """The page with everything drawn on it taken away: its own tone and grain."""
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
    tone = cv2.resize(total / weight, (width, height), interpolation=cv2.INTER_CUBIC)
    return tone + np.tile(grain, (height // grain.shape[0] + 1, width // grain.shape[1] + 1))[:height, :width, None]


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
    page = cv2.resize(foldout[top:bottom, left:right], PLATE, interpolation=cv2.INTER_AREA).astype(np.float32)
    x0, y0, x1, y1 = GRAIN
    grain = grain_of(cv2.resize(foldout[y0:y1, x0:x1], None, fx=per_pixel, fy=per_pixel, interpolation=cv2.INTER_AREA))
    empty = bare(page.astype(np.uint8), grain)

    # Lift the chart's own sun and moon out of it.
    down, across = np.mgrid[: PLATE[1], : PLATE[0]]
    gone = np.zeros(PLATE[::-1], np.float32)
    for x, y, radius in (SUN, MOON):
        away = np.hypot(across - (x - left) * per_pixel, down - (y - top) * per_pixel)
        gone = np.maximum(gone, np.clip(((radius + 16) * per_pixel - away) / 6, 0, 1))
    chart = page * (1 - gone[..., None]) + empty * gone[..., None]

    name, (left, top, right, bottom) = PIPES
    pipes = paint_out(scan(name), POOL_MARKS)[top:bottom, left:right]
    pipes = cv2.resize(pipes, (1920, round(1920 * (bottom - top) / (right - left))), interpolation=cv2.INTER_AREA)

    manifest = {
        "chart": save("chart.jpg", chart),
        "bare": save("chart_bare.jpg", empty),
        "pipes": {"file": save("pipes.jpg", pipes), "box": [left, top, right, bottom]},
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
