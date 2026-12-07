# Audio prompts: laughter auditions for scene 2

Generated on 2026-12-06 with ElevenLabs. The audio files are in
`assets/audio/auditions/`, which is git-ignored. No audio is in the repository.

## Set 1: group laughter with water

- Node type: `sfx`
- Model: `eleven_text_to_sound_v3`
- Duration: 8 seconds
- Prompt influence: 0.3 (the model's default)
- Loop: off
- Takes: 4, saved as `sfx-group-splash-1` to `sfx-group-splash-4`
- Prompt:

  > Three or four young women laughing and giggling together, warm and playful, wordless, gentle splashing of bath water, soft stone room reverb, no speech, no music

## Set 2: close, dry giggle

- Node type: `sfx`
- Model: `eleven_text_to_sound_v3`
- Duration: 5 seconds
- Prompt influence: 0.3 (the model's default)
- Loop: off
- Takes: 4, saved as `sfx-dry-giggle-1` to `sfx-dry-giggle-4`
- Prompt:

  > Two or three women giggling softly, bright and carefree, wordless, close-mic, dry, no speech, no music, no background noise

## Set 3: speech model with performance tags

- Node type: `tts`
- Model: `eleven_v4`
- Voice settings: none set (defaults)
- Duration: not settable for this model; the takes came out between 8.6 and 9.5 seconds
- Voices, both premade: "Jessica - Playful, Bright, Warm" and "Laura - Enthusiast, Quirky Attitude"
- Takes: 2 per voice, saved as `v4-jessica-1`, `v4-jessica-2`, `v4-laura-1`, `v4-laura-2`
- Text, the same for both voices:

  > [happy] [giggles] Oh! [laughs] Ah... [laughs harder] Oh! [giggles softly] Mm... [laughs] Ah! [giggles]

## Audition reel

`laughter-auditions-reel.mp3` holds all twelve takes in the order above. Each
take was brought to about -18 LUFS (gain, then a peak limiter at -1.5 dBFS)
and the takes are separated by 0.8 seconds of silence. Start times are in
`laughter-auditions-reel.txt`. The reel is for choosing only: mix from the
individual files, which are untouched downloads (MP3, 44.1 kHz, 128 kbps;
sound effects in stereo, speech in mono).

## Used in the film

The version of the film with laughter uses four pieces of these takes, laid
over the bath shots (0:06.8 to 0:19.1) by `scripts/mix_film.py`. The last
piece dies away over the first moments of the rise to the sky:

| Take | From | Length | At, in the film |
|---|---|---|---|
| `sfx-group-splash-1` | 0.2 s | 2.6 s | 0:08.7 |
| `sfx-dry-giggle-3` | 0.1 s | 1.5 s | 0:12.6 |
| `sfx-group-splash-2` | 0.7 s | 2.8 s | 0:15.2 |
| `sfx-dry-giggle-1` | 0.4 s | 1.2 s | 0:18.4 |

Each piece fades in over a quarter of a second and out over 0.6 seconds, is
brought to 12 LU under the music, and rings on for a second and a half in a
room made from decaying noise, 7 LU under the piece itself. The pieces were
chosen from the takes' loudness over time (where the laughing is, and how
long each burst lasts), not by ear.

## Notes

- The sound-effects prompting guidance asks for one clear sound per
  generation. Set 1 combines laughter and water on purpose; set 2 is the
  single-sound version, which can be layered with a separate water effect.
- Generated sound effects may be used only combined with other material, not
  distributed as separate audio files, which is one reason the files stay out
  of the repository.
