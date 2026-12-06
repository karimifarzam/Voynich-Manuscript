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
python3 scripts/cut_garden.py
```

```bash
python3 scripts/make_plate.py
```

The two Python scripts cut the layers the film is made of out of the scans.
Run them in that order, once after fetching and again whenever a cut changes.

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
| `src/Composition.tsx` | The film: the scenes in order |
| `src/Garden.tsx` | The garden scene |
| `src/garden.manifest.json`, `src/plate.manifest.json` | Size and place of each cut layer, written by the scripts |
| `scripts/fetch_sources.py` | Downloads the full-size scans from Yale into `assets/source/` |
| `scripts/cut_garden.py` | Cuts the garden's plants out of their pages into `public/layers/garden/` |
| `scripts/make_plate.py` | Makes the bare vellum and the opening page into `public/layers/plate/` |
| `scripts/bath_look_test.py` | Test frames of the pool with the figures made modest |
| `scripts/sky_look_test.py` | Test frames of the sky in night blue and on bare vellum, and of the title in candidate fonts |
| `scripts/audio-prompts.md` | The prompts used for generated sound |

## What is not in the repository

- **Scans** (`assets/source/`). They are large and Yale serves them; the fetch
  script brings them back.
- **Audio** (`assets/audio/`, `public/audio/`). The music is the owner's own
  file, and generated sound effects may not be distributed as separate files.
- **Layers** (`public/layers/`). The scripts rebuild them from the scans.
- **Renders** (`out/`).

## Changes made to the pictures

The bathing figures are adapted: the small ink marks on their chests are
painted out with the surrounding vellum, and leaves cut from the manuscript's
own plant on f40v are laid over their hips.

The plants are cut out along their own outlines and the writing round them is
left behind. Where a petal or stem is drawn in pen with little or no paint,
the vellum inside its outline is kept with it. On the page that opens the
film, the place the plant lifts from is filled with bare vellum made from the
same page's colour and grain. The backdrop of the garden is made the same way.

Nothing is redrawn, and no picture is made by an AI model.

## Credit

Images: Beinecke Rare Book and Manuscript Library, Yale University
(Beinecke MS 408).
