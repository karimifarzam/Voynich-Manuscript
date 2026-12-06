# Shekhinah promo video

A 30-second animated promo (1920×1080, 30 fps) built from the pages of
Beinecke MS 408: a garden of the manuscript's plants, the bathing pool, and a
sky of its zodiac figures, ending on the title "Shekhinah: The Divine
Feminine". The pictures are the manuscript's own, cut into layers and moved
like paper cut-outs with [Remotion](https://www.remotion.dev/).

The research behind the approach is in
`reports/Voynich animated promo video toolkit.md` at the top of this
repository.

## Working on it

```bash
npm install
python3 scripts/fetch_sources.py --all
```

```bash
npm run dev
```

```bash
npx remotion render Promo out/promo.mp4 --image-format=png --color-space=bt709 --license-key=free-license
```

## What is where

| Path | Holds |
|---|---|
| `storyboard.md` | The twelve shots, their timings and source pages |
| `src/timing.ts` | Frame size, frame rate and scene boundaries |
| `src/Composition.tsx` | The film |
| `scripts/fetch_sources.py` | Downloads the full-size scans from Yale into `assets/source/` |
| `scripts/bath_look_test.py` | Test frames of the pool with the figures made modest |
| `scripts/audio-prompts.md` | The prompts used for generated sound |

## What is not in the repository

- **Scans** (`assets/source/`). They are large and Yale serves them; the fetch
  script brings them back.
- **Audio** (`assets/audio/`, `public/audio/`). The music is the owner's own
  file, and generated sound effects may not be distributed as separate files.
- **Renders** (`out/`).

## Changes made to the pictures

The bathing figures are adapted: the small ink marks on their chests are
painted out with the surrounding vellum, and leaves cut from the manuscript's
own plant on f40v are laid over their hips. Nothing else in the scans is
redrawn.

## Credit

Images: Beinecke Rare Book and Manuscript Library, Yale University
(Beinecke MS 408).
