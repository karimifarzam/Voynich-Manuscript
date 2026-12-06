#!/usr/bin/env python3
"""Put the sound on the film and write the file for X.

The picture is the silent render of the film. The music is the owner's own
track: its first thirty seconds, faded out under the title. A laughter take,
if one is given, is laid quietly over the bath shots. The mix is brought to
about -14 LUFS with one gain for the whole film, and a limiter catches the
few peaks that would go over.

Usage:
    npx remotion render Promo out/film/picture.mp4 --image-format=png --color-space=bt709
    python3 scripts/mix_film.py
    python3 scripts/mix_film.py --laughter assets/audio/auditions/<take>.mp3

Writes out/film/shekhinah-promo.mp4: the picture as rendered (H.264), with
AAC stereo sound at 48 kHz. Neither the sound nor the film goes into the
repository.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
PICTURE = PROJECT / "out" / "film" / "picture.mp4"
MUSIC = PROJECT / "assets" / "audio" / "music" / "gentle-wind-chimes.mp3"
FILM = PROJECT / "out" / "film" / "shekhinah-promo.mp4"

LENGTH = 30.0           # seconds
MUSIC_FADES_FROM = 27.5
LOUDNESS = -14.0        # LUFS, for the whole mix
CEILING = -2.0          # dBFS; the limiter holds peaks under this
BATHS_START = 10.0      # the bath shots run from 0:10 to 0:20
STEREO = "aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo"


def ffmpeg(*arguments: str) -> str:
    """Run ffmpeg and give back what it reports."""
    done = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-y", *arguments], capture_output=True, text=True)
    if done.returncode:
        sys.exit(done.stderr)
    return done.stderr


def seconds(file: Path) -> float:
    asked = ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(file)]
    return float(subprocess.run(asked, capture_output=True, text=True, check=True).stdout)


def measure(inputs: list[str], sound: str) -> tuple[float, float]:
    """Loudness in LUFS and highest true peak in dBFS of what a filter chain puts out."""
    report = ffmpeg(*inputs, "-filter_complex", f"{sound},ebur128=peak=true:framelog=verbose[out]",
                    "-map", "[out]", "-f", "null", "-")
    summary = report[report.rindex("Summary:"):]
    loudness = re.search(r"I:\s+(-?[\d.]+) LUFS", summary)
    peak = re.search(r"Peak:\s+(-?[\d.]+) dBFS", summary)
    return float(loudness.group(1)), float(peak.group(1))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--laughter", type=Path, help="a laughter take to lay over the bath shots")
    parser.add_argument("--laughter-at", type=float, default=BATHS_START + 0.3, help="where it starts, in seconds")
    parser.add_argument("--laughter-under", type=float, default=7.0, help="how far under the music it sits, in LU")
    asked = parser.parse_args()
    for file in (PICTURE, MUSIC, asked.laughter):
        if file and not file.is_file():
            sys.exit(f"missing: {file}")

    inputs = ["-i", str(PICTURE), "-i", str(MUSIC)]
    fade = LENGTH - MUSIC_FADES_FROM
    music = f"[1:a]atrim=0:{LENGTH},asetpts=PTS-STARTPTS,{STEREO},afade=t=out:st={MUSIC_FADES_FROM}:d={fade}"
    sound = music
    if asked.laughter:
        inputs += ["-i", str(asked.laughter)]
        ends = seconds(asked.laughter)
        laughter = f"[2:a]{STEREO},afade=t=in:d=0.3,afade=t=out:st={ends - 1.0:.2f}:d=1.0"
        lift = measure(inputs, music)[0] - asked.laughter_under - measure(inputs, laughter)[0]
        delay = round(asked.laughter_at * 1000)
        sound = (f"{music}[music];{laughter},volume={lift:.2f}dB,adelay={delay}:all=1[laughter];"
                 "[music][laughter]amix=inputs=2:duration=first:normalize=0")

    gain = LOUDNESS - measure(inputs, sound)[0]
    limit = 10 ** (CEILING / 20)
    ffmpeg(*inputs, "-filter_complex",
           f"{sound},volume={gain:.2f}dB,alimiter=limit={limit:.3f}:level=false:attack=5:release=50[sound]",
           "-map", "0:v", "-map", "[sound]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
           "-t", str(LENGTH), "-movflags", "+faststart", str(FILM))

    loudness, peak = measure(["-i", str(FILM)], "[0:a]anull")
    megabytes = FILM.stat().st_size / 1e6
    print(f"wrote {FILM} ({megabytes:.1f} MB): {loudness:.1f} LUFS, true peak {peak:.1f} dBFS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
