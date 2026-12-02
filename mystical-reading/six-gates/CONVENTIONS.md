# Reading conventions

This folder holds a **predicted reading** of every public page of Beinecke MS 408. It answers one question: if the book were a Hebrew and Aramaic handbook of Kabbalistic teaching, what would each page most likely say? The reading is conjecture from start to finish. Nobody can read the script, the letters of the transliteration are not sounds, and no test in this repository has confirmed Hebrew. Nothing here is a translation.

Every page's reading is built from four things, in this order of weight.

1. **The picture.** What is drawn on the page, seen in the scan.
2. **The layout.** How many paragraphs, labels, rings and spokes of writing the page has, and how long each is. Each one gets its own piece of English, about as long as the original.
3. **Recurring words.** A fixed table of 136 common words, each always given the same motif ([anchors.csv](anchors.csv)).
4. **The assumed book.** The plan below, drawn from Jewish sources of the period.

## The assumed book

A handbook in six gates, written for a small circle. Its doctrine is one sentence from the Midrash: no herb grows below without a star above that strikes it and says "Grow" (Bereshit Rabbah 10:6). Plants, the heavens and the waters of purification are three views of one flow that descends from the upper spring to the bride, who is the Presence.

| Part | Scans | What it is taken to be | How the text behaves |
|---|---|---|---|
| Opening | 3 (f1r) | Blessing, purpose, the chain of teachers, the demand for purity and secrecy. The four short lines set apart name the parts of the book. | Continuous prose |
| Gate of the herbs | 4 to 113, and the later herb leaves | One herb to a page. Its form and the sign in its form, its star or prince, the day and state in which to gather it, what it heals or purifies, a closing blessing. | **Separate entries.** No page continues the last. |
| f57v | 114 | A writing set out four times for the four sides of a house, with four watchers (after *Sefer ha-Razim*). | Rings read round; the single signs are initials of names |
| Wheels of the heavens | 121 to 126 | Months and their princes, the sun's rays and the twelve signs, the four turnings of the year, the star hosts, the moon with the seven stars of Kimah (Job 38:31), the earth in three parts, the wheel of six directions, twenty-two letters and twelve boundaries (*Sefer Yetzirah* 1:13, 2:4, 5:2), the twenty-eight camps of the moon, named with Abraham bar Hiyya's Hebrew list of the lunar stations. | Rings are continuous sayings. **Labels and spokes are separate names or short sayings.** |
| Gate of the months | 127 to 134 | One month to a wheel: Pisces is Adar, Aries Nisan, Taurus Iyar, Gemini Sivan, Cancer Tammuz, Leo Av, Virgo Elul, Libra Tishri, Scorpio Marheshvan, Sagittarius Kislev. The figures are the angels who serve one day each, "as many helpers as days in the month" (*Sefer ha-Razim*). Aries and Taurus are split into the waxing and the waning half. | Rings: the month's charge and blessing. **Each figure's label is one angel's name.** |
| Gate of the waters | 135 to 154 | The descent of the upper waters through channels into pools; the law of the bath (two pools made one by an opening "like the tube of a wineskin", Mishnah Mikvaot 6:7; forty measures); the bride and her maidens immersing, then her adornment and crowning (Zohar III 97b to 98b); souls bathing and being crowned (Zohar II 211b); the companies of righteous women (Zohar III 167b). | **One continuous discourse.** Each page takes up where the last stopped. Labels name pools, channels and maidens. |
| Turnings and palaces | 155 to 158 | Sun, moon and the four turnings of the year with their winds; then the great foldout as the nine palaces joined by channels, with the lower world in a corner. | Prose blocks continuous; labels are names of palaces, gates and channels |
| Gate of the compounds | the vessel-and-root leaves between 159 and 182 | Vessels in a column are named preparations (anointing oil, water of cleansing, incense of eleven spices, Keritot 6a). Roots and leaves in rows are the ingredients. | **Labels are ingredient and vessel names.** Paragraphs say how to compound. |
| Gate of the days | 183 to 205 | Short starred entries, one for a day. Each is a remedy, protection or practice: for whom, what to take or say or write, and the promise. | **Separate entries**, one per star, numbered by the layout |
| Last page | 206 (f116v) | A few lines in another hand and mixed scripts: a later owner's charm. Say so. | Separate lines |

## Recurring words

[anchors.csv](anchors.csv) gives each anchor word a Hebrew or Aramaic word that the transliteration happens to resemble, and one motif. The resemblance is a device for keeping the reading consistent. It is not evidence. The layout files show each line of a page with its anchors replaced by motifs and other words by a dot.

- Work a unit's motifs into its English, in their order, wherever they read naturally. Aim for at least a third of them. Favour the first words of a unit, the ends of lines and repeated words. Never write a list of motifs.
- A word written three times running is the threefold "Holy, holy, holy" (Isaiah 6:3) or another threefold formula. A word written twice is a doubled formula such as "peace, peace".
- `qo-` before a word is "and". `l-` is "to" or "for". `d-` is "of". `ol-` is "upon".
- A word at the head of a herb page that occurs nowhere else on the page is the herb's name. The name is unknown, so call the herb by what is drawn: "the herb with the scaled root".

**Labels** are single names. Build each from its own spelling where the spelling allows, so that different labels get different names and the same label always gets the same name.

| In the label | Read as | | In the label | Read as |
|---|---|---|---|---|
| `ot-` at the start | sign of | | `-al`, `-ol`, `-eol` at the end | of God (the ending *-el*) |
| `ok-`, `o-` at the start | the | | `-ar`, `-or` | light |
| `tal`, `tol` | dew | | `-am` | whole; the waters |
| `tar` | pure | | `-y` | my |
| `kal` | bride | | `-dy`, `-edy` | of the Almighty; that suffices |
| `kar` | root; cold | | `-aiin`, `-ain` | spring; a plural |
| `kol` | voice; all | | `-ody` | glory |
| `ked`, `keed` | holy | | `ched` | grace |
| `key`, `keey`, `chey` | living | | `shed` | the Almighty |
| `ted`, `teed` | constant | | `cheo`, `chol` | strength; healing of the sick |

So `otaldy` is "Sign of the Dew of the Almighty" and `okaly` is "Bride of my God". An angel may also be given a Hebrew-style name with its meaning: "Tal'el, Dew of God". Where a label's spelling gives nothing, name the thing from its place in the picture. Plant parts and vessels get the names of ingredients and preparations.

## Voice

Write as a careful modern translator of a medieval Hebrew and Aramaic book would: plain, concrete, short sentences, instructions in the present tense. No "thee" or "thou".

- Fixed terms: the Holy One, blessed be He; the Name (never spell it out); the Almighty; the Presence; the Mother; the bride; the upper ones; the watchers; the princes; lovingkindness; Fear (the side of Judgment); the Glory; wisdom; the Will; the spring; the dew; the deep; selah.
- Blood appears only as the body's own: a woman's flow, childbirth, bloodletting, a wound to be staunched. It is never an ingredient and never part of a rite.
- Harmful spirits appear only as things to be kept away.
- No Christian formulas. Speak of the unclothed figures plainly and without comment.
- Do not explain the method inside the reading, and do not hedge inside it. The frame around the page says it is conjecture.

## Length

- A paragraph or a ring: 1.2 to 1.8 English words for each word of the original.
- A spoke: about the same, never fewer than three words.
- A label or a line set apart: a name or phrase of one to nine words.

## Writing a page

For each scan there is an image, `work/img/scan-NNN.jpg`, and a layout, `work/layout/scan-NNN.json`. The layout lists the panels on the scan and their units in order. Each unit has an `id`, a `kind`, its number of `lines` and `words`, the transliteration (`eva`, lines divided by ` / `) and the same lines as `motifs`.

Look at the image first and decide what is drawn. Then write `pages/scan-NNN.json`:

```json
{
  "scan": 4,
  "shows": "What is drawn, from the image. Up to 45 words.",
  "gist": "What the page is taken to say, in one sentence of up to 30 words.",
  "why": "What in the picture or layout shaped the reading. Up to 35 words.",
  "units": {
    "f1v.P1": "English for the first unit.",
    "f1v.P2": "English for the second unit."
  }
}
```

Every unit id in the layout must appear once under `units`, with plain text and no markup. Use straight quotes inside JSON strings only when escaped.

### Example: scan 4, f1v

The scan shows a single plant with alternating green and tan leaves on thorned, forking branches, one pale flower with a dark cap, and a broad root covered in scales. Two paragraphs are split by the stem.

`f1v.P1` (31 words; motifs: `. | . | upon | he | not | . | heat | . | the Mother / . | heat | light | . | . | . | . | month / . | . | . | a gift | . | let there be | . | the poor one who draws water / the door | . | the fold | blood | . | .`)

> The herb with the scaled root and leaves of two colours. It stands upon dry ground and does not wither in heat, for its heat is from the Mother. Gather it by the light of the new month. It is a gift: let it be for her who draws the water, at the door of the fold, when her blood flows.

`f1v.P2` (61 words)

> Take a handful where it dwells beside the fold, while it is living. For the sick who cannot rise, a handful; and for the bride, that she may live and it be well with her. Thus: lay it upon the lintel against the host that waits at the door, and let it stay until the door is opened. For the sick say the praise of the month over it, and again for the sick; this is its rule. In the month of the Bull all sickness stands at the door. Where it dwells take a handful of the white flower, for a secret dwells in it. She who draws water keeps it one month. This is the working.
