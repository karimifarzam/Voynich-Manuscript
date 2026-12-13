# Shekhinah promo video

A 33-second animated promo (1920×1080, 30 fps) built from the pages of
Beinecke MS 408: a field of the manuscript's plants, its bathing pools, the
rose of the Rosettes foldout, and a sky of its zodiac figures, ending on the
title "Shekhinah: The Divine Feminine". The pictures are the manuscript's
own, cut into layers and moved like paper cut-outs with
[Remotion](https://www.remotion.dev/).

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

The title needs no scans. `scripts/build_title.py` writes out its letters and
the way the pen goes through each, into `src/title.manifest.json`, which is in
the repository. Run it again only when the font or the words of the title
change. It needs the font's own tools ([font/README.md](font/README.md)) and
`uharfbuzz`.

```bash
python3 scripts/build_title.py
```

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
`out/film/shekhinah-promo-laughter.mp4`, with three short giggles laid
faintly over the bath shots as well. They sit 18 LU under the music;
`--under 14` brings them up and `--under 22` takes them down. Which takes are
used, and where, is listed at the top of `scripts/mix_film.py`.

## What is where

| Path | Holds |
|---|---|
| `storyboard.md` | The shots, their timings and source pages |
| `src/timing.ts` | Frame size, frame rate and scene boundaries |
| `src/Composition.tsx` | The film: the scenes in order, and the dissolve from the rose into the sky |
| `src/Garden.tsx` | The opening page and the field of plants |
| `src/Baths.tsx` | The four bath shots, and the fades between them |
| `src/Sky.tsx` | The rise from the pipes page into the sky, the sky and the title |
| `src/Handwriting.tsx` | The title's lettering, written on the page stroke by stroke |
| `src/Shutter.tsx` | The slight smear a travelling camera leaves on the picture |
| `src/*.manifest.json` | Size and place of each layer, written by the scripts |
| `scripts/fetch_sources.py` | Downloads the full-size scans from Yale into `assets/source/` |
| `scripts/cut_garden.py` | Cuts the garden's plants out of their pages into `public/layers/garden/` |
| `scripts/make_plate.py` | Makes the bare vellum, the opening page and the green wash of the garden's ground into `public/layers/plate/` |
| `scripts/build_baths.py` | Retouches the bath pages, cuts out each bather and the star of the rose, and makes the rippling water of each shot into `public/layers/baths/` |
| `scripts/build_sky.py` | Makes the star chart with the vellum below it, the ink of the pipes page and the round pieces into `public/layers/sky/` |
| `scripts/build_title.py` | Sets the title in the font and writes out each letter's outline and the way the pen went through it |
| `scripts/mix_film.py` | Puts the music, and the laughter if asked, on the rendered picture and writes the film |
| `scripts/bath_look_test.py` | Test frames of the pool with the figures made modest |
| `scripts/sky_look_test.py` | Test frames of the sky in night blue and on bare vellum, and of the title in candidate fonts |
| `scripts/audio-prompts.md` | The prompts used for generated sound, and which takes the film uses |
| `font/` | Voynich English, the font the title is lettered in: its pen paths, the script that builds it and a specimen ([about the font](font/README.md)) |
| `public/fonts/` | The same font as a web font. The film does not load it: it writes the title from the font's outlines and pen paths |

## What is not in the repository

- **Scans** (`assets/source/`). They are large and Yale serves them; the fetch
  script brings them back.
- **Audio** (`assets/audio/`, `public/audio/`). The music is the owner's own
  file, and generated sound effects may not be distributed as separate files.
- **Layers** (`public/layers/`). The scripts rebuild them from the scans.
- **Renders** (`out/`).

## Changes made to the pictures

The bathing figures are adapted: the small ink marks on their chests are
painted out with the tone and grain of the vellum next to them. Three of the
women of f82r, and the one in the basin at the foot of f75r, are drawn far
enough down to have marks at their groins, and those are painted out in the
same way. Nothing is added to the figures. (An earlier test laid leaves over
their hips; the owner chose to go without.)

The second bath shot holds f75r from margin to margin, and so takes in the
corner where the folio number is written, in a later hand. The number is
painted out with the vellum next to it.

The bathers are cut out along their own outlines, each as one flat piece,
and laid back on their pages, where they drift a few pixels and turn by less
than a degree. The place each figure leaves is filled from the water or the
vellum next to it. The pages themselves stay still, except that the painted
water ripples slightly.

The fourth bath shot has no bathers. It is the roundel of the Rosettes
foldout with thirteen blue rays. Its painted star is cut out and laid back as
a paper piece that turns slowly, and the place it leaves is filled from what
lies round it. Nothing else on the sheet moves.

The plants are cut out along their own outlines and the writing round them is
left behind. Where a petal or stem is drawn in pen with little or no paint,
the vellum inside its outline is kept with it. On the plant of f9v, which
opens the film, the palest flower, the stems and the sepals are traced by
hand for this, so that the plant lifts off its page in one piece. Each plant is cut off softly
where it would meet the ground, so its roots stay on the page. The field is
made of twenty-six plants, each standing in it many times over, at different
sizes and sometimes mirrored: about six hundred in all. The plant with the
great round leaf stands in it once. The far plants are paler, toward the
colour of the page, and the ones nearest the camera are soft.

The ground of the field is a wash of green made from the paint of the great
leaf of f2v. A bare stretch of the leaf is thinned with the colour of the
page and re-made as a texture that joins at its edges: it keeps how strong
the paint's ripples are and loses where they fall. Each plant has a soft
shade on that ground at its foot. The bare vellum behind the field is made
from the colour and grain of f9v. On that page, which opens the film, the
place the plant lifts from is filled with bare vellum made the same way.

The sky is the star chart of f68r. Its sun and moon are lifted out and the
places they leave are filled with bare vellum, so that they can be laid back
on as paper pieces beside the face from the star wheel of the same foldout.
The twelve zodiac medallions are cut out as discs and laid in a ring round
them, which turns. Under the title, the stars in the middle of the chart are
faded to bare vellum.

The title is not set as type. It is written on the page in the film's own
font: each letter appears along the way the font's pen went through it, stroke
by stroke, and the end of a stroke has the shape of the nib. Its two lines are
written at the same time. The ink is darker
for a third of a second, while it is wet. When the title is whole, it is the
font's lettering exactly.

The camera reaches the chart by rising from the top of the pipes page
(f78r), and for that the two are put on one sheet. The vellum of the chart's
own sheet runs on below it, and the two small faces, the stars and the labels
drawn there are taken off it. The pen and the paint of the pipes page are
laid on that vellum, without the page's own ground and without its folio
number, which is in a later hand. The two pages are not next to each other
in the manuscript.

Where the camera travels across a page, the picture is smeared a little
along the way it travels, as the open shutter of a film camera would smear
it. For a second and a half the rose and the pipes page are seen one through
the other, while the first dissolves into the second. Each bath shot comes up
through the one before it in the same way, over four fifths of a second.

Nothing is redrawn, and no picture is made by an AI model.

## Credit

Images: Beinecke Rare Book and Manuscript Library, Yale University
(Beinecke MS 408).

Title lettering: Voynich English, a font of English letters drawn for this
film in the manuscript's hand. [How it was drawn](font/README.md).
