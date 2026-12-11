#!/usr/bin/env python3
"""Put the sound on the film and write the file for X.

The picture is the silent render of the film. The music is the owner's own
track: its first thirty-three seconds, faded out under the title. With
--laughter, a few short giggles from the laughter takes are laid over the
bath shots as well: faint, some way off in a ringing room, with gaps between
them. The mix
is brought to about -14 LUFS with one gain for the whole film, and a limiter
catches the few peaks that would go over.

Usage:
    npx remotion render Promo out/film/picture.mp4 --image-format=png --color-space=bt709
    python3 scripts/mix_film.py              # music only
    python3 scripts/mix_film.py --laughter   # music and laughter
    python3 scripts/mix_film.py --laughter --under 14  # the laughter louder

Writes out/film/shekhinah-promo.mp4, or shekhinah-promo-laughter.mp4: the
picture as rendered (H.264), with AAC stereo sound at 48 kHz. Neither the
sound nor the film goes into the repository.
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
TAKES = PROJECT / "assets" / "audio" / "auditions"
FILM = PROJECT / "out" / "film" / "shekhinah-promo.mp4"
FILM_WITH_LAUGHTER = PROJECT / "out" / "film" / "shekhinah-promo-laughter.mp4"

LENGTH = 33.0           # seconds
# The track itself falls quiet after 0:30 and swells again from 0:32. The fade
# starts in that quiet and drops faster than a straight one: the film ends on
# the track's own dying note, and the swell never comes up.
MUSIC_FADES_FROM = 30.8
MUSIC_FADE = "qua"      # ffmpeg's name for the curve: the square of what is left
LOUDNESS = -14.0        # LUFS, for the whole mix
CEILING = -2.0          # dBFS; the limiter holds peaks under this
STEREO = "aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo"

# The laughter. The three bath shots with bathers in them run from 0:09.2 to
# 0:17.9, and each has one giggle. The rose, which follows them, has no
# bathers in it and no laughter. Each piece: the take, where the piece starts
# in the take, how long it is and where it falls in the film, all in seconds,
# and how far to one side it sits, from -1 (left) to 1 (right). The takes are
# described in scripts/audio-prompts.md.
LAUGHTER = [
    ("sfx-dry-giggle-3.mp3", 0.1, 1.5, 9.9, -0.3),
    ("sfx-dry-giggle-1.mp3", 1.9, 1.5, 13.2, 0.35),
    ("sfx-dry-giggle-2.mp3", 1.6, 1.1, 15.5, -0.2),
]
UNDER = 18.0            # how far under the music each piece sits, in LU
ROOM = 1.5              # seconds the room rings on after a laugh
ROOM_UNDER = 4.0        # how far under the laughter itself the ringing sits, in LU
THIN = 250              # Hz; the laughter keeps nothing below this
DULL = 6000             # Hz; nor above this: it is some way off


def ffmpeg(*arguments: str) -> str:
    """Run ffmpeg and give back what it reports."""
    done = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-y", *arguments], capture_output=True, text=True)
    if done.returncode:
        sys.exit(done.stderr)
    return done.stderr


def measure(inputs: list[str], sound: str) -> tuple[float, float]:
    """Loudness in LUFS and highest true peak in dBFS of what a filter chain puts out."""
    report = ffmpeg(*inputs, "-filter_complex", f"{sound},ebur128=peak=true:framelog=verbose[out]",
                    "-map", "[out]", "-f", "null", "-")
    summary = report[report.rindex("Summary:"):]
    loudness = re.search(r"I:\s+(-?[\d.]+) LUFS", summary)
    peak = re.search(r"Peak:\s+(-?[\d.]+) dBFS", summary)
    return float(loudness.group(1)), float(peak.group(1))


def laughter(inputs: list[str], first: int, level: float) -> str:
    """The filter chain for the laughter, with every piece at `level` LUFS.
    The takes are inputs `first`, `first + 1` and so on."""
    pieces = []
    for number, (_, start, length, at, side) in enumerate(LAUGHTER):
        left, right = min(1.0, 1.0 - side), min(1.0, 1.0 + side)
        piece = (f"[{first + number}:a]atrim={start}:{start + length},asetpts=PTS-STARTPTS,{STEREO},"
                 f"pan=stereo|c0={left:.2f}*c0|c1={right:.2f}*c1,"
                 f"afade=t=in:d=0.25,afade=t=out:st={length - 0.6:.2f}:d=0.6")
        lift = level - measure(inputs, piece)[0]
        pieces.append(f"{piece},volume={lift:.2f}dB,adelay={round(at * 1000)}:all=1[laugh{number}]")
    names = "".join(f"[laugh{number}]" for number in range(len(LAUGHTER)))
    near = ";".join(pieces) + f";{names}amix=inputs={len(LAUGHTER)}:normalize=0,apad=whole_dur={LENGTH}"

    # The room: each laugh rings on in a burst of noise that dies away, a
    # different one for each ear.
    decay = 6.9 / ROOM
    ears = ";".join(
        f"anoisesrc=d={ROOM}:c=white:r=48000:a=0.1:n=128:seed={408 + ear},volume='exp(-{decay:.2f}*t)':eval=frame[ear{ear}]"
        for ear in range(2)
    )
    room = f"{ears};[ear0][ear1]join=inputs=2:channel_layout=stereo,highpass=f=350,lowpass=f=5500[room]"
    far = f"{near}[near];{room};[near][room]afir=gtype=none"
    turned_down = measure(inputs, near)[0] - ROOM_UNDER - measure(inputs, far)[0]
    return (f"{near},asplit[near][send];{room};[send][room]afir=gtype=none,"
            f"volume={turned_down:.2f}dB[far];[near][far]amix=inputs=2:normalize=0,"
            f"highpass=f={THIN},lowpass=f={DULL}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--laughter", action="store_true", help="lay the laughter over the bath shots as well")
    parser.add_argument("--under", type=float, default=UNDER, metavar="LU",
                        help=f"how far under the music the laughter sits (default {UNDER:g})")
    asked = parser.parse_args()
    takes = [TAKES / take for take, *_ in LAUGHTER] if asked.laughter else []
    for file in (PICTURE, MUSIC, *takes):
        if not file.is_file():
            sys.exit(f"missing: {file}")

    inputs = ["-i", str(PICTURE), "-i", str(MUSIC)]
    for take in takes:
        inputs += ["-i", str(take)]
    fade = LENGTH - MUSIC_FADES_FROM
    music = (f"[1:a]atrim=0:{LENGTH},asetpts=PTS-STARTPTS,{STEREO},"
             f"afade=t=out:st={MUSIC_FADES_FROM}:d={fade}:curve={MUSIC_FADE}")
    sound = music
    if asked.laughter:
        bed = laughter(inputs, 2, measure(inputs, music)[0] - asked.under)
        sound = f"{music}[music];{bed}[laughter];[music][laughter]amix=inputs=2:duration=first:normalize=0"

    film = FILM_WITH_LAUGHTER if asked.laughter else FILM
    gain = LOUDNESS - measure(inputs, sound)[0]
    limit = 10 ** (CEILING / 20)
    ffmpeg(*inputs, "-filter_complex",
           f"{sound},volume={gain:.2f}dB,alimiter=limit={limit:.3f}:level=false:attack=5:release=50[sound]",
           "-map", "0:v", "-map", "[sound]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
           "-t", str(LENGTH), "-movflags", "+faststart", str(film))

    loudness, peak = measure(["-i", str(film)], "[0:a]anull")
    megabytes = film.stat().st_size / 1e6
    print(f"wrote {film} ({megabytes:.1f} MB): {loudness:.1f} LUFS, true peak {peak:.1f} dBFS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
