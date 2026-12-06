#!/usr/bin/env python3
"""Test frames of the sky, to choose between a night-blue and a bare-vellum sky.

The backdrop is the star chart on f68r. The twelve zodiac medallions are cut
out as paper discs and set in a ring round the face at the centre of the star
wheel, with the sun and the moon from the same foldout.

In the night-blue version the vellum is tinted deep blue and the chart's ink
and yellow paint are shown in gold. In the bare-vellum version the chart is
left as it is.

Usage:
    python3 scripts/fetch_sources.py --all
    python3 scripts/sky_look_test.py
    python3 scripts/sky_look_test.py --fonts DIR   # also letter the title in each font in DIR

Writes sky_night.jpg, sky_vellum.jpg and sky_compare.jpg to out/look/, and
with --fonts a sheet of the title in each font, title_compare.jpg.
All coordinates are pixels in the full-size Yale scans.
Images: Beinecke Rare Book and Manuscript Library, Yale University.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

PROJECT = Path(__file__).resolve().parent.parent
SOURCE = PROJECT / "assets" / "source"
OUT = PROJECT / "out" / "look"
FRAME = (1920, 1080)

CHART = ("img_1006196.png", (257, 388, 4539, 2797))  # the star fields of f68r1 and f68r2, 16:9

# Each disc: scan, centre x, centre y, radius.
ZODIAC = [  # in the manuscript's own order, which starts with the fish
    ("Pisces", "img_1006200.png", 1978, 1832, 352),
    ("Aries, dark", "img_1006201.png", 1663, 1670, 357),
    ("Aries, pale", "img_1006202.png", 1280, 1841, 363),
    ("Taurus, pale", "img_1006203.png", 1254, 1475, 241),
    ("Taurus, red", "img_1006203.png", 3179, 1431, 241),
    ("Gemini", "img_1006203.png", 5192, 1431, 241),
    ("Cancer", "img_1006203.png", 7029, 1475, 241),
    ("Leo", "img_1006204.png", 2322, 1870, 290),
    ("Virgo", "img_1006204.png", 4614, 1750, 290),
    ("Libra", "img_1006205.png", 1650, 1817, 318),
    ("Scorpio", "img_1006206.png", 1271, 1792, 336),
    ("Sagittarius", "img_1006207.png", 1652, 1774, 332),
]
FACE = ("img_1006196.png", 5909, 1827, 194)
SUN = ("img_1006196.png", 1227, 742, 194)
MOON = ("img_1006196.png", 3568, 913, 183)

NIGHT = np.array([84, 48, 30], np.float32)   # deep blue, as blue, green, red
GOLD = np.array([118, 201, 236], np.float32)  # gold, as blue, green, red
SHADOW = (20, 48, 70)

_scans: dict[str, np.ndarray] = {}


def scan(name: str) -> np.ndarray:
    if name not in _scans:
        image = cv2.imread(str(SOURCE / name))
        if image is None:
            sys.exit(f"missing {SOURCE / name}; run scripts/fetch_sources.py --all first")
        _scans[name] = image
    return _scans[name]


def disc(name: str, x: int, y: int, radius: int, across: int) -> np.ndarray:
    """A round piece of a page, `across` pixels wide, with a soft edge."""
    patch = scan(name)[y - radius : y + radius, x - radius : x + radius]
    patch = cv2.resize(patch, (across, across), interpolation=cv2.INTER_AREA)
    yy, xx = np.mgrid[:across, :across]
    edge = across / 2 - np.hypot(xx - across / 2 + 0.5, yy - across / 2 + 0.5)
    alpha = np.clip(edge / 1.5, 0, 1)
    # A darker rim, as a cut edge of vellum has.
    rim = 1 - 0.22 * np.clip(1 - edge / 5, 0, 1)
    return np.dstack([patch.astype(np.float32) * rim[..., None], alpha * 255])


def blend(frame: np.ndarray, colour: np.ndarray, alpha: np.ndarray, left: int, top: int) -> None:
    """Mix a colour or a picture into the frame through alpha, clipped to the frame."""
    x0, y0 = max(left, 0), max(top, 0)
    x1, y1 = min(left + alpha.shape[1], frame.shape[1]), min(top + alpha.shape[0], frame.shape[0])
    if x0 >= x1 or y0 >= y1:
        return
    part = (slice(y0 - top, y1 - top), slice(x0 - left, x1 - left))
    cover = alpha[part][..., None]
    colour = colour[part] if colour.ndim == 3 else colour
    frame[y0:y1, x0:x1] = frame[y0:y1, x0:x1] * (1 - cover) + colour * cover


def lay(frame: np.ndarray, piece: np.ndarray, x: float, y: float) -> None:
    """Lay a piece on the frame, centred on x, y, with a soft shadow under it."""
    across = piece.shape[0]
    left, top = int(round(x - across / 2)), int(round(y - across / 2))
    alpha = piece[..., 3] / 255
    pad = 40
    shade = np.zeros((across + 2 * pad, across + 2 * pad), np.float32)
    shade[pad + 9 : pad + 9 + across, pad + 7 : pad + 7 + across] = alpha
    shade = cv2.GaussianBlur(shade, (0, 0), 9) * 0.6
    blend(frame, np.array(SHADOW, np.float32) * 0.35, shade, left - pad, top - pad)
    blend(frame, piece[..., :3], alpha, left, top)


def chart() -> np.ndarray:
    name, (left, top, right, bottom) = CHART
    return cv2.resize(scan(name)[top:bottom, left:right], FRAME, interpolation=cv2.INTER_AREA)


def night(page: np.ndarray) -> np.ndarray:
    """The chart with its vellum tinted deep blue and its drawing in gold."""
    gray = cv2.cvtColor(page, cv2.COLOR_BGR2GRAY).astype(np.float32)
    ground = cv2.medianBlur(page, 31).astype(np.float32)
    ink = np.clip((cv2.cvtColor(ground.astype(np.uint8), cv2.COLOR_BGR2GRAY) - gray - 7) / 26, 0, 1)
    lab = cv2.cvtColor(page, cv2.COLOR_BGR2LAB).astype(np.float32)
    ground_lab = cv2.cvtColor(ground.astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32)
    paint = np.clip((np.hypot(lab[..., 1] - ground_lab[..., 1], lab[..., 2] - ground_lab[..., 2]) - 5) / 9, 0, 1)
    drawn = np.maximum(ink, 0.8 * paint)
    # Keep the vellum's grain and staining as a faint texture in the blue.
    texture = cv2.cvtColor(ground.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
    texture = 0.55 + 0.45 * texture / texture.mean() + (gray - cv2.GaussianBlur(gray, (0, 0), 3)) * (1 - drawn) / 90
    sky = NIGHT * np.clip(texture, 0.3, 1.4)[..., None]
    glow = cv2.GaussianBlur(drawn, (0, 0), 6)[..., None]
    sky = sky + GOLD * 0.16 * glow
    return sky * (1 - drawn[..., None]) + GOLD * drawn[..., None]


def vignette(frame: np.ndarray, strength: float) -> np.ndarray:
    yy, xx = np.mgrid[: FRAME[1], : FRAME[0]]
    away = np.hypot((xx - FRAME[0] / 2) / (FRAME[0] / 2), (yy - FRAME[1] / 2) / (FRAME[1] / 2))
    return frame * (1 - strength * np.clip((away - 0.75) / 0.65, 0, 1) ** 1.5)[..., None]


def ring(frame: np.ndarray, turn: float = 0.0) -> None:
    for place, (_, name, x, y, radius) in enumerate(ZODIAC):
        angle = math.radians(-90 + 30 * place + turn)
        lay(frame, disc(name, x, y, radius, 196), FRAME[0] / 2 + 735 * math.cos(angle), FRAME[1] / 2 + 418 * math.sin(angle))


def cleared(backdrop: np.ndarray) -> np.ndarray:
    """The backdrop with its stars and writing faded out of the middle, where the title goes."""
    yy, xx = np.mgrid[: FRAME[1], : FRAME[0]]
    away = np.hypot((xx - FRAME[0] / 2) / 560, (yy - FRAME[1] / 2) / 250)
    middle = np.clip((1.15 - away) / 0.45, 0, 1)[..., None] * 0.9
    return backdrop * (1 - middle) + cv2.GaussianBlur(cv2.medianBlur(backdrop.astype(np.uint8), 31), (0, 0), 25) * middle


def sky(backdrop: np.ndarray, centre: bool = True) -> np.ndarray:
    frame = backdrop.copy() if centre else cleared(backdrop)
    ring(frame)
    if centre:
        lay(frame, disc(*FACE, 300), FRAME[0] / 2, FRAME[1] / 2)
        lay(frame, disc(*SUN, 190), FRAME[0] / 2 - 380, FRAME[1] / 2)
        lay(frame, disc(*MOON, 190), FRAME[0] / 2 + 380, FRAME[1] / 2)
    return frame


def caption(frame: np.ndarray, text: str) -> np.ndarray:
    out = np.clip(frame, 0, 255).astype(np.uint8)
    cv2.rectangle(out, (0, FRAME[1] - 64), (FRAME[0], FRAME[1]), (24, 20, 16), cv2.FILLED)
    cv2.putText(out, text, (28, FRAME[1] - 22), cv2.FONT_HERSHEY_DUPLEX, 1.1, (235, 235, 235), 2, cv2.LINE_AA)
    return out


def lettered(frame: np.ndarray, font_file: Path, colour: tuple[int, int, int], shade: tuple[int, int, int]) -> np.ndarray:
    """The title in one font, centred, on a frame whose centre has been left clear."""
    image = Image.fromarray(cv2.cvtColor(np.clip(frame, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB))
    italic = font_file.with_name(font_file.stem + "-italic" + font_file.suffix)
    big = ImageFont.truetype(str(font_file), 150)
    small = ImageFont.truetype(str(italic if italic.exists() else font_file), 62)
    layer = Image.new("RGBA", image.size, (0, 0, 0, 0))
    under = Image.new("RGBA", image.size, (0, 0, 0, 0))
    for text, font, y in (("Shekhinah", big, 478), ("The Divine Feminine", small, 622)):
        ImageDraw.Draw(under).text((FRAME[0] / 2 + 3, y + 4), text, font=font, fill=shade + (170,), anchor="mm")
        ImageDraw.Draw(layer).text((FRAME[0] / 2, y), text, font=font, fill=colour + (255,), anchor="mm")
    image = Image.alpha_composite(image.convert("RGBA"), under.filter(ImageFilter.GaussianBlur(5)))
    image = Image.alpha_composite(image, layer)
    return cv2.cvtColor(np.array(image.convert("RGB")), cv2.COLOR_RGB2BGR).astype(np.float32)


def main(args: list[str]) -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    page = chart()
    backdrops = {
        "night": vignette(night(page), 0.55),
        "vellum": vignette(page.astype(np.float32), 0.3),
    }
    frames = {name: sky(backdrop) for name, backdrop in backdrops.items()}
    for name, frame in frames.items():
        cv2.imwrite(str(OUT / f"sky_{name}.jpg"), np.clip(frame, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])
    pair = np.vstack([
        caption(frames["night"], "1  Night blue: vellum tinted blue, the chart's ink and paint in gold"),
        caption(frames["vellum"], "2  Bare vellum: the chart as it is on the page"),
    ])
    cv2.imwrite(str(OUT / "sky_compare.jpg"), pair, [cv2.IMWRITE_JPEG_QUALITY, 90])
    print(f"wrote sky_night.jpg, sky_vellum.jpg and sky_compare.jpg to {OUT}")

    if "--fonts" in args:
        folder = Path(args[args.index("--fonts") + 1])
        fonts = sorted(path for path in folder.iterdir() if path.suffix in (".ttf", ".otf", ".woff") and "-italic" not in path.stem)
        clear = {name: sky(backdrop, centre=False) for name, backdrop in backdrops.items()}
        inks = {"night": ((246, 226, 170), (8, 12, 28)), "vellum": ((58, 40, 24), (250, 240, 215))}
        rows = []
        for letter, font in zip("ABCDEFGH", fonts):
            tiles = []
            for name in ("night", "vellum"):
                colour, shade = inks[name]
                tile = caption(lettered(clear[name], font, colour, shade), f"{letter}  {font.stem.lstrip('0123456789 ')}")
                tiles.append(cv2.resize(tile, (FRAME[0] // 2, FRAME[1] // 2), interpolation=cv2.INTER_AREA))
            rows.append(np.hstack(tiles))
        cv2.imwrite(str(OUT / "title_compare.jpg"), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 90])
        print(f"wrote title_compare.jpg to {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
