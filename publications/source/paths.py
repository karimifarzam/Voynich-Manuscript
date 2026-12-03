"""Shared paths for the original report typesetting sources."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / 'publications/source' / 'art'
BUILD = ROOT / 'build' / 'reports'
SCAN = ROOT / 'inputs/facsimile' / 'Voynich_Manuscript.pdf'
FONT_DIR = Path(os.environ.get('VOYNICH_FONT_DIR', '/usr/share/fonts/truetype/dejavu'))
BUILD.mkdir(parents=True, exist_ok=True)
