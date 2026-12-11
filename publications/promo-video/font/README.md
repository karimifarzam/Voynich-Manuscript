# Voynich English

A font of English letters drawn in the hand of the Voynich manuscript
(Beinecke MS 408), made for the title of the promo film. It is meant to be
read at once as English and to look as if the manuscript's scribe had written
it.

![The title, two lines of the manuscript, the alphabet and a few lines of text](specimen.jpg)

## What it takes from the manuscript

The letters were drawn after close-ups of the writing on folios 1r, 78r and
103r of Yale's scans. The font copies no letter of the manuscript outright,
except the three that are already figures. It borrows the pen, the
proportions and the habits of the hand:

| In the font | From the manuscript |
|---|---|
| The line itself: a quill cut broad and held at a slant, so stems and flat tops are heavy while loops, joins and tails are hairlines; heavier coming down than going up; its edge a little uneven | The scribe's pen throughout |
| Squat, round small letters, with tall letters about twice their height | The manuscript's proportions |
| The loop at the head of **h**, **k**, **l**, **b** and **f** | The loop at the head of the tall "gallows" letters |
| **T** and **F**: a bar with a small loop hanging from its left end and a large one rising from its right. **B**, **D**, **P** and **R** begin with the same hanging loop | The single-stemmed gallows with a bar, as at the start of a paragraph on f103r |
| **Th** joined into one shape, and **H**: two stems, a bar, and the loop on the second stem | The twin-stemmed gallows |
| **d** | The manuscript's 8, left open at the top so that it reads as a d |
| **g**, **y**, **j** and the **h** that ends a word: a hairline tail that sweeps away to the left under the letters before it | The tail of the manuscript's 9 |
| **c**, **e**, **t**, **C** and **E**: a c with a flat top | The manuscript's commonest letter |
| **a** and **o** | Written as the scribe writes them |
| The figures **4**, **8** and **9** | The manuscript's own letters of those shapes |
| The mark over **i** and **j**, and the small loop **S** begins with | The small plume the scribe sets over a letter |
| An **n** or **m** at the end of a word throwing its foot up and back over itself (optional) | The last stroke of words such as the one transcribed "daiin" |

Where the manuscript's habit would have cost legibility, legibility won. The
small n and m keep their arches, though the manuscript's short strokes join
at the foot. The other capitals are plain Roman shapes written with the same
pen.

The first drawing of the font had a blunt pen, an even line and taller,
narrower letters. It was redrawn as above on 11 December 2026.

## Files

| File | What it is |
|---|---|
| `VoynichEnglish-Regular.otf` | The font |
| `../public/fonts/VoynichEnglish-Regular.woff2` | The same font, as a web font |
| `specimen.jpg` | The sheet above |
| `letters.py` | Every letter as the path the middle of the pen follows, stroke by stroke |
| `pen.py` | The pen: it joins the points of a stroke with smooth curves, sweeps the nib along them, roughens the edge and returns the outline of the ink. The nib's width, thickness and angle are set at its top. `travel()` gives the way the pen goes |
| `build_font.py` | Builds the font and the specimen from the two files above |
| `proof.py` | Draws words straight from the pen paths, for looking at a letter while changing it |
| `manuscript-hand.jpg` | Two lines of f78r, shown on the specimen |

## Changing a letter

```bash
pip install "fonttools[woff]" shapely numpy Pillow
```

```bash
python3 font/proof.py out/proof.png --paths "Shekhinah" "The Divine Feminine"
```

```bash
python3 font/build_font.py
```

Run these from `publications/promo-video/`. A letter in `letters.py` is a
list of strokes. A stroke is a list of points with, where wanted, how hard
the pen is pressed there. The first command draws the words given to it with
the points marked. The second rebuilds the font, the film's copy and the
specimen. The name of the font is set at the top of `build_font.py`.

Two numbers at the top of `letters.py` set the proportions. Every letter is
set `WIDE` times as wide as it is drawn, and capitals and figures are drawn
780 high and brought down to `C`. The marked points in a proof are where the
pen goes after both.

## In the film

The film does not set its title as type. It writes it by hand, along the same
pen paths the font is built from. `../scripts/build_title.py` sets the two
lines with the font and writes out, for each letter, its outline and the way
the pen went through it. `../src/Handwriting.tsx` lays the ink down along
that way. After rebuilding the font, run it again:

```bash
python3 scripts/build_title.py
```

It needs `uharfbuzz` as well as the tools above.

## What the font does on its own

- **Four writings of each letter.** Every letter of the alphabet is drawn
  four times by a hand that strays a little, and the font takes them in turn
  along a word, so two of the same letter near each other differ slightly.
- **Th.** T followed by h becomes the joined shape.
- **Last h.** An h that ends a word runs on below the line and away under
  the word.
- **Last e.** The tongue of an e that ends a word runs out to the right.
- **Thrown endings.** Off unless asked for: with the first stylistic set
  (`font-feature-settings: "ss01"`) an n or m that ends a word throws its
  foot back over itself.

The first four can be turned off with `font-variant-ligatures: none`.

## What it has

The capital and small letters A to Z, the figures, and the common points:
full stop, comma, colon, semicolon, question and exclamation marks, quotation
marks, brackets, hyphen and dashes, slash and an ampersand. It has no
accented letters.

## Credit

The font was drawn for this repository. No separate licence has been set for
it. The lines of writing on the specimen are from Beinecke MS 408, f78r:
Beinecke Rare Book and Manuscript Library, Yale University.
