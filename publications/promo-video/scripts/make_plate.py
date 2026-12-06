#!/usr/bin/env python3
"""Make the plates the cut-outs stand on.

vellum.jpg is a bare page. It takes its colour and slow staining from a real
page (f9v), read only where the page is bare, and its fine grain from a bare
patch of the same page, re-made as a seamless texture. Nothing drawn or
written survives on it.

page_f9v.jpg is the view that opens the film: a stretch of f9v with its
writing left as it is and the plant taken out, so the plant's cut-out can lift
off it. The gap is filled with the same tone and grain.

Usage:
    python3 scripts/fetch_sources.py f9v
    python3 scripts/cut_garden.py f9v        # the plant's outline is read from its layer
    python3 scripts/make_plate.py

Writes both plates to public/layers/plate/ (git-ignored), 2304x1296: a fifth
larger than the frame, so the camera can push in without showing an edge.
Writes src/plate.manifest.json, which tells the film where each plate sits on
the scan.
Images: Beinecke Rare Book and Manuscript Library, Yale University.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import cv2
import numpy as np

PROJECT = Path(__file__).resolve().parent.parent
SCAN = PROJECT / "assets" / "source" / "f9v_1006093.png"
PLANT = PROJECT / "public" / "layers" / "garden" / "f9v.png"
GARDEN = PROJECT / "src" / "garden.manifest.json"
OUT = PROJECT / "public" / "layers" / "plate"
MANIFEST = PROJECT / "src" / "plate.manifest.json"
SIZE = (2304, 1296)
PAGE = (330, 1100, 2630, 2394)     # a 16:9 stretch of the page: left, top, right, bottom
OPENING = (320, 420, 2720, 1770)   # the 16:9 stretch the film opens on
GRAIN = (360, 2700, 1060, 3400)    # a patch with nothing drawn on it
RANDOM = np.random.default_rng(408)


def tone_of(page: np.ndarray, reach: tuple[float, ...]) -> np.ndarray:
    """The page's colour with everything drawn on it averaged away.

    Only bare vellum is averaged, so paint and ink leave no ghost. Short
    reaches follow local staining; longer ones fill in under large shapes.
    """
    small = cv2.resize(page, (576, 324), interpolation=cv2.INTER_AREA)
    lab = cv2.cvtColor(small, cv2.COLOR_BGR2LAB).astype(np.float32)
    light = lab[..., 0]
    bare = light > np.percentile(light, 55)
    chroma = np.hypot(lab[..., 1] - np.median(lab[..., 1][bare]), lab[..., 2] - np.median(lab[..., 2][bare]))
    bare = (bare & (chroma < 6)).astype(np.float32)
    bare = cv2.erode(bare, np.ones((5, 5), np.uint8))[..., None]
    overall = np.median(small[bare[..., 0] > 0], axis=0).astype(np.float32)
    total = 0.001 * overall * np.ones_like(small, np.float32)
    weight = np.full(small.shape[:2] + (1,), 0.001, np.float32)
    for step, sigma in enumerate(reach):
        share = 0.05**step
        total += share * cv2.GaussianBlur(small.astype(np.float32) * bare, (0, 0), sigma)
        weight += share * cv2.GaussianBlur(bare, (0, 0), sigma)[..., None]
    return cv2.resize(total / weight, SIZE, interpolation=cv2.INTER_CUBIC)


def grain_of(scan: np.ndarray) -> np.ndarray:
    """The bare patch's texture with where each ripple falls scrambled, which
    gives a tile that repeats with no seam and no pattern."""
    left, top, right, bottom = GRAIN
    patch = cv2.cvtColor(scan[top:bottom, left:right], cv2.COLOR_BGR2GRAY).astype(np.float32)
    patch = np.clip(patch - cv2.GaussianBlur(patch, (0, 0), 8), -18, 18)[:512, :512]
    strength = np.abs(np.fft.fft2(patch))
    phase = np.angle(np.fft.fft2(RANDOM.standard_normal(patch.shape)))
    tile = np.real(np.fft.ifft2(strength * np.exp(1j * phase))).astype(np.float32)
    tile *= patch.std() / tile.std()
    return np.tile(tile, (SIZE[1] // 512 + 1, SIZE[0] // 512 + 1))[: SIZE[1], : SIZE[0], None]


def stretch(scan: np.ndarray, box: tuple[int, int, int, int]) -> np.ndarray:
    left, top, right, bottom = box
    return cv2.resize(scan[top:bottom, left:right], SIZE, interpolation=cv2.INTER_AREA)


def main() -> int:
    scan = cv2.imread(str(SCAN))
    if scan is None:
        sys.exit(f"missing {SCAN}; run scripts/fetch_sources.py first")
    plant = cv2.imread(str(PLANT), cv2.IMREAD_UNCHANGED)
    if plant is None or not GARDEN.exists():
        sys.exit(f"missing {PLANT}; run scripts/cut_garden.py f9v first")
    OUT.mkdir(parents=True, exist_ok=True)
    grain = grain_of(scan)

    bare = tone_of(stretch(scan, PAGE), (60,)) + grain
    cv2.imwrite(str(OUT / "vellum.jpg"), np.clip(bare, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])

    # The opening page: where the plant is, show bare vellum instead.
    page = stretch(scan, OPENING).astype(np.float32)
    x0, y0, x1, y1 = json.loads(GARDEN.read_text())["f9v"]["box"]
    outline = np.zeros(scan.shape[:2], np.uint8)
    outline[y0:y1, x0:x1] = cv2.resize(plant[..., 3], (x1 - x0, y1 - y0), interpolation=cv2.INTER_LINEAR)
    gone = cv2.dilate((stretch(outline, OPENING) > 40).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17)))
    gone = cv2.GaussianBlur(gone.astype(np.float32), (0, 0), 2.5)[..., None]
    fill = tone_of(np.where(gone > 0.02, 0, page).astype(np.uint8), (5, 16, 60)) + grain
    opening = page * (1 - gone) + fill * gone
    cv2.imwrite(str(OUT / "page_f9v.jpg"), np.clip(opening, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])

    MANIFEST.write_text(
        json.dumps(
            {
                "vellum": {"file": "layers/plate/vellum.jpg", "box": list(PAGE)},
                "page_f9v": {"file": "layers/plate/page_f9v.jpg", "box": list(OPENING)},
            },
            indent=2,
        )
        + "\n"
    )
    print(f"wrote {OUT / 'vellum.jpg'}, {OUT / 'page_f9v.jpg'} and {MANIFEST}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
