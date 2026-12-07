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

```bash
python3 scripts/build_baths.py
```

```bash
python3 scripts/build_sky.py
```

The four Python scripts make the layers the film is built from out of the
scans. Run them in that order, once after fetching and again whenever a cut
changes. `build_baths.py --check` also writes sheets to `out/baths/` that show
which piece each figure is cut as, the page with the figures taken away, and
each retouch before and after.

```bash
npm run dev
```

To make the film, render the picture, then put the sound on it. The sound is
not in the repository: put the music at
`assets/audio/music/gentle-wind-chimes.mp3` first and, for the version with
laughter, the laughter takes in `assets/audio/auditions/`.

```bash
npx remotion render Promo out/film/picture.mp4 --image-format=png --color-space=bt709 --license-key=free-license
```

```bash
python3 scripts/mix_film.py
```

```bash
python3 scripts/mix_film.py --laughter
```

The film is made in two versions. The first command writes
`out/film/shekhinah-promo.mp4`, with music only. The second writes
`out/film/shekhinah-promo-laughter.mp4`, with four short bursts of laughter
laid quietly over the bath shots as well. They sit 12 LU under the music;
`--under 9` brings them up and `--under 15` takes them down. Which takes are
used, and where, is listed at the top of `scripts/mix_film.py`.

## What is where

| Path | Holds |
|---|---|
| `storyboard.md` | The shots, their timings and source pages |
| `src/timing.ts` | Frame size, frame rate and scene boundaries |
| `src/Composition.tsx` | The film: the scenes in order |
| `src/Garden.tsx` | The garden scene |
| `src/Baths.tsx` | The five bath shots |
| `src/Sky.tsx` | The rise from the pipes page into the sky, the sky and the title |
| `src/Shutter.tsx` | The slight smear a travelling camera leaves on the picture |
| `src/*.manifest.json` | Size and place of each layer, written by the scripts |
| `scripts/fetch_sources.py` | Downloads the full-size scans from Yale into `assets/source/` |
| `scripts/cut_garden.py` | Cuts the garden's plants out of their pages into `public/layers/garden/` |
| `scripts/make_plate.py` | Makes the bare vellum and the opening page into `public/layers/plate/` |
| `scripts/build_baths.py` | Retouches the bath pages, cuts out each bather and animal and makes the rippling water of each shot into `public/layers/baths/` |
| `scripts/build_sky.py` | Makes the star chart with the vellum below it, the ink of the pipes page and the round pieces into `public/layers/sky/` |
| `scripts/mix_film.py` | Puts the music, and the laughter if asked, on the rendered picture and writes the film |
| `scripts/bath_look_test.py` | Test frames of the pool with the figures made modest |
| `scripts/sky_look_test.py` | Test frames of the sky in night blue and on bare vellum, and of the title in candidate fonts |
| `scripts/audio-prompts.md` | The prompts used for generated sound, and which takes the film uses |

## What is not in the repository

- **Scans** (`assets/source/`). They are large and Yale serves them; the fetch
  script brings them back.
- **Audio** (`assets/audio/`, `public/audio/`). The music is the owner's own
  file, and generated sound effects may not be distributed as separate files.
- **Layers** (`public/layers/`). The scripts rebuild them from the scans.
- **Renders** (`out/`).

## Changes made to the pictures

The bathing figures are adapted: the small ink marks on their chests are
painted out with the tone and grain of the vellum next to them. Nothing is
added to them. (An earlier test laid leaves over their hips; the owner chose
to go without.)

The bathers are cut out along their own outlines, each as one flat piece,
and laid back on their pages, where they drift a few pixels and turn by less
than a degree. Two who overlap in the arcade are cut as one piece. The fish
and the four animals of f79v are cut the same way, along outlines traced
from the page. The place each figure leaves is filled from the water or the
vellum next to it. The pages themselves stay still, except that the painted
water ripples slightly.

The plants are cut out along their own outlines and the writing round them is
left behind. Where a petal or stem is drawn in pen with little or no paint,
the vellum inside its outline is kept with it. On the page that opens the
film, the place the plant lifts from is filled with bare vellum made from the
same page's colour and grain. The backdrop of the garden is made the same way.

The sky is the star chart of f68r. Its sun and moon are lifted out and the
places they leave are filled with bare vellum, so that they can be laid back
on as paper pieces beside the face from the star wheel of the same foldout.
The twelve zodiac medallions are cut out as discs. Under the title, the stars
in the middle of the chart are faded to bare vellum.

The camera reaches the chart by rising from the top of the pipes page
(f78r), and for that the two are put on one sheet. The vellum of the chart's
own sheet runs on below it, and the two small faces, the stars and the labels
drawn there are taken off it. The pen and the paint of the pipes page are
laid on that vellum, without the page's own ground and without its folio
number, which is in a later hand. The two pages are not next to each other
in the manuscript.

Where the camera travels across a page, the picture is smeared a little
along the way it travels, as the open shutter of a film camera would smear
it.

Nothing is redrawn, and no picture is made by an AI model.

## Credit

Images: Beinecke Rare Book and Manuscript Library, Yale University
(Beinecke MS 408).

Title lettering: IM Fell English, by Igino Marini, under the SIL Open Font
License.
