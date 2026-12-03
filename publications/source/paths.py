"""Shared paths for the original report typesetting sources."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / 'publication' / 'art'
BUILD = ROOT / 'build' / 'reports'
SCAN = ROOT / 'facsimile' / 'Voynich_Manuscript.pdf'
FONT_DIR = Path(os.environ.get('VOYNICH_FONT_DIR', '/usr/share/fonts/truetype/dejavu'))
BUILD.mkdir(parents=True, exist_ok=True)
