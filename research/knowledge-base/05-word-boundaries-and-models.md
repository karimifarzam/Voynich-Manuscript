# 05 — Word boundaries, layout and models of how the text was produced

Compiled 2026-12-01. Every URL was retrieved through Exa in this session. Quotes are copied from the retrieved text and kept short. Grades: [peer-reviewed], [proceedings], [preprint], [specialist blog], [institutional], [news]. Several 2026 items are unreviewed preprints written with AI assistance; they are graded [preprint] whatever their length. Numbers marked **this repository** come from [boundaries](../../text-analysis/boundaries/README.md).

## 1. The link between neighbouring words

- Currier noticed in 1976 that the end of one word affects the start of the next. Reddy and Knight tested it in 2011. [peer-reviewed] https://aclanthology.org/W11-1511.pdf
- Smith and Ponzi (2019) tabulated every pair of last and first glyph. `y` before `q` occurs at 177% of the chance rate; `y` before `a` at 112 against 780 expected. [peer-reviewed] https://agnosticvoynich.wordpress.com/wp-content/uploads/2019/06/glyph-combinations-across-word-breaks-in-the-voynich-manuscript-preprint.pdf — "The actual occurrence of the combination y.q is 177% of its expected occurrence."
- Their deviation index is 20.0% for the whole manuscript against 14.5% for Dante, 10.7% for Shakespeare and 8.1% for a Latin herbal; Currier B (23.0%) exceeds Currier A (15.6%). Same source — "Entire Voynich ms 31,767 285 20.0"
- They preferred a phonological explanation, comparing Italian elision and Welsh mutation. Same source — "The authors admit a preference for this last hypothesis."
- They also raised a graphic explanation and left it open. Same source — "Certain combinations could have been visually appealing to the author or easier to write"
- Rozanova and Temerev (August 2026) put the shuffle-corrected information at 0.197 bits, 5.7% of the entropy of the next first glyph, above every prose control (0.018 to 0.120 bits). [preprint] https://arxiv.org/abs/2608.17096 — "the glyphs at token edges share 0.2 bits of mutual information, more than in any prose control"
- Nearly half of it is one pair. Same source — "Nearly half of it is a single pair, y followed by q"
- The whole preceding word adds nothing beyond its last glyph. Same source — "knowing the whole preceding token predicts the next first glyph no better than its last glyph does"
- Schwartz (October 2026) measured a held-out gain of 0.122 bits for Scribe 1 and 0.215 for Scribe 2. Some recipe collections and a botanical catalogue show as much or more. [preprint, flagged by its author as preliminary] https://bootloops.ai/voynich.pdf — "Some vernacular recipe collections and the botanical catalog show as much coupling or more (up to 0.31)."
- **This repository:** 0.168 bits at clear spaces in the Zandbergen–Landini edition and 0.182 in Takahashi's, with a page-level shuffle.

## 2. Spaces are of more than one kind

- The Zandbergen–Landini file marks doubtful spaces with a comma. Rozanova and Temerev found that these behave half like the inside of a word. [preprint] https://arxiv.org/abs/2608.17096 — "the separators transcribers marked uncertain behave like word-internal junctures, are physically narrower on the page"
- They used word rectangles from voynichese.com: mean normalised gap 0.1285 at certain separators and 0.0043 at uncertain ones. Same source — "The mean normalised box gap is 0.1285 at certain separators and 0.0043 at uncertain separators"
- The two glyphs flanking a position predict whether a space stands there (held-out AUC 0.980). Same source — "The raw flanking pair alone also predicts space presence out of quire: held-out AUC is 0.980"
- Caniatti and Claude (October 2026) describe the text as a chain of glyphs with weak spaces: re-cutting it yields attested words half the time, against 6.5% in languages. [preprint] https://voynichizer.com/research/Caniatti_Claude_2026_Voynich_writing_system_v1.pdf — "half of the wrongly cut pieces are nevertheless words that exist in the Voynich (50%), against 6.5% in languages"
- The rectangle data are Apache-licensed. [specialist blog] https://github.com/voynichese/voynichese/blob/wiki/DataSets.md — "available for download as a collection of XML files, under the Apache License 2.0"
- **This repository:** Word rectangles give mean gaps of 0.3 pixels at doubtful spaces, 6.0 at clear spaces and 63 at drawings. For Takahashi the overall association decreases from 0.45 excess bits at a box gap of zero to −0.005 at 15–18 pixels. In that wider bin, the specific difference in `q` rates after `y` versus other endings remains 4.4 percentage points (95% page-bootstrap interval 0.6–8.8). [Gap results](../../text-analysis/boundaries/junction-by-distance.csv)

## 3. Line breaks and drawings

- Stolfi observed long ago that `m` is common at line ends and before intruding figures. [specialist blog] https://ic.unicamp.br/~stolfi/EXPORT/papers/by-tag/papers/voynich/techreps/02-words/words-report.pdf — "the letter m is inordinately common at the end of lines, and before interruptions in the text due to intruding figures"
- He also judged that glyph statistics at line breaks and drawing gaps resemble those at ordinary spaces. [specialist blog] https://www.ic.unicamp.br/~stolfi/EXPORT/projects/voynich/pendrive/stolfi-2012-05-11/more/stats/techrep/stat-report.pdf — "The same observation applies to gaps in the text due to intruding illustrations."
- Marco Ponzi compared "image-breaks" with line breaks and labels in a 2019 forum thread. [specialist blog, lead only] https://www.voynich.ninja/thread-2945-page-3.html — "Like line-breaks, label statistics turn out to be somehow comparable with image-breaks."
- Steckley and Steckley (2024) restricted themselves to Scribe 1's herbal pages (7,660 tokens) and found shorter words before drawings and at line ends. [preprint] https://arxiv.org/html/2404.13069v1 — "Tokens immediately preceding the intrusion of a drawing on an otherwise continuous line of script, and tokens at the ends of lines, tend to be shorter"
- Rozanova and Temerev scored continuation line breaks just below independence on their internality index. [preprint] https://arxiv.org/abs/2608.17096 — "The line break falls just below the independent-pair anchor."
- Caniatti and Claude report that the link is zero across a line break and falls from 0.167 to 0.026 at a drawing. [preprint] https://voynichizer.com/research/Caniatti_Claude_2026_Voynich_writing_system_v1.pdf — "Where a line is interrupted by a plant, the link between the words on the two sides drops from 0.167 to 0.026."
- They predicted and found that labels lack `qo`. Same source — "qo- before the gallows is almost absent (0–5% against 30–68% in lines)"
- They could not rule out a transcription artefact for the drawing effect. Same source — "without the images we cannot separate what the scribe did from what the transcribers read (for example the q dropping after a drawing)"
- Their code and data are not public. Same source — "The repository is currently private"
- They report that successive lines avoid the same opening (observed over expected 0.51) and that words are copied from the line immediately above. Same source — "Ratio of observed to expected identical starts: Voynich 0.51; languages median 0.95"
- **This repository:** The overall word-edge association is small at line breaks and drawings. At drawings, the two editions give −0.000 and 0.019 excess bits. The raw associations at drawing and line breaks were below all 400 within-page shifts. Other results include an identical-start ratio of 0.53, and `q` on 1 of 168 zodiac labels and 0 of 70 fragment labels among eligible openings.

## 4. Models of how the text was produced

- Timm and Schinner (2020) proposed that the scribe copied earlier words with small changes. Timm's 2026 paper argues the text drifts continuously instead of obeying a static system. [peer-reviewed] https://doi.org/10.1080/01611194.2026.2693462 — "The text exhibits continuous development throughout the manuscript"
- Greshko's Naibbe cipher (Cryptologia, online November 2025) turns Latin or Italian into Voynich-like words by hand, one or two letters per word. He does not claim it is the method used. [news] https://www.theartnewspaper.com/2026/01/07/can-a-new-cipher-help-to-explain-the-mysterious-voynich-manuscript — "The cipher works by randomly breaking a text into chunks that are one or two letters long."
- Kinnison (Cryptologia, September 2026) found that a verbose substitution of Latin reproduces the low conditional entropy. [peer-reviewed] https://doi.org/10.1080/01611194.2026.2697318 — "this cipher reproduces the Voynich statistical profile with high fidelity"
- Rozanova and Temerev ran Naibbe and a self-citation generator through one battery. Both match the low entropy and weak word order. Neither produces the edge link (0.006 to 0.009 bits) or the many once-only words (41% and 59–60% against 70%). [preprint] https://arxiv.org/abs/2608.17096 — "neither reproduces the edge-glyph coupling or the open, hapax-rich vocabulary"
- Schwartz's reuse-and-copy model reproduces most summary statistics of the two main scribes and also misses the edge link. [preprint] https://bootloops.ai/voynich.pdf — "No keyless generator yet proposed produces the edge coupling."
- Zhang and Sheng (October 2026) found the copying process predicts held-out statistics better than any one-key cipher, while two-key ciphers and word-class encodings do as well. [preprint] https://arxiv.org/abs/2610.34499v2 — "The copying process of Timm and Schinner predicts these statistics better than any cipher with one key"
- The same paper reports that recurring word pairs within a line are half as strong as in the weakest of 28 natural-language texts. Same source — "the manuscript shows this at half the strength of the weakest"
- Caniatti and Claude compared 79 medieval scribes transcribed with original lines. None shows the junction rules, the left-margin avoidance or the in-line drift at the manuscript's strength. [preprint] https://voynichizer.com/research/Caniatti_Claude_2026_Voynich_writing_system_v1.pdf — "Five properties out of seven have no counterpart in 79 scribes of three centuries and four traditions"
- They add that a message could still hide in the free choices between variants. Same source — "statistical properties alone cannot prove that the text has no meaning"
- Parisel (April 2026) recovered Currier's two languages from character-pair ratios without labels (adjusted Rand index 0.383) and predicted held-out pages at 89.2%. [preprint] https://arxiv.org/abs/2604.25979v2 — "predicts the A/B identity of held-out folios at 89.2% accuracy"
- Amador García (September 2026) studied word-final alternations with the rest of the word held fixed, a design close to this repository's matched `q` test. Seen as a search extract only. [preprint] https://doi.org/10.5281/zenodo.22982994

## 5. Scheduled and not yet available

- The University of Malta conference of 9 December 2026 lists talks by Bowern, Zattera, Zandbergen and Greshko on word structure and collation, and one by Stafford titled "Method to the Madness: Hidden Vertical Patterns in the Voynich Manuscript". A programme records titles only. [institutional] https://www.um.edu.mt/events/voynich2026/programme/ — "Conference starts at 1300 CET December 9"

## 6. What any account now has to reproduce

1. Rigid word structure and low conditional entropy.
2. Weak dependence between whole neighbouring words.
3. A strong link between the last glyph of a word and the first glyph of the next at close word-box gaps.
4. Much smaller estimates of that overall association across line breaks, drawings and paragraph breaks.
5. Position-specific forms: paragraph-opening gallows, line-start `y`, `d`, `s`, line-end `m`, bare `o` openings on labels.
6. Successive lines that avoid the same opening.
7. A vocabulary in which about 70% of word types occur once.
8. Gradual drift of vocabulary through the book, with two poles (Currier A and B).

The tested models reproduce several word-level statistics. The cited comparisons do not document a model reproducing items 3–7 together. A match would establish that those statistics can arise under the model; attributing it to the historical scribes would require independent evidence.

## Not verified

- Timm and Schinner (2020), Greshko (2025) and Kinnison (2026) were read as abstracts or through other papers, not in full.
- Caniatti and Claude's comparisons with 79 scribes cannot be rerun, because their repository is private.
- The Amador García preprint was not opened.
- No peer-reviewed publication of the 2026 boundary results was found by 1 December 2026.

## Direct comparison added on 1 December

Voynichizer v21 was published on 4 October 2026. Its arrangement step explicitly scores adjacent-word features. A fresh read-back in this investigation recovered the public 608-byte message, and the released fixture has 0.189 bits of page-shuffle-corrected edge dependence within lines and 0.003 across a line break. This is direct evidence that the aggregate edge/line contrast can coexist with a count-based message channel. The fixture supplies no drawing or gap widths. Comparisons of more specific geometry or claims about the historical book require different evidence. [Measured comparison](../../text-analysis/boundaries/published-generator-notes.md) · [Dated upstream version](https://github.com/AndreottiVIII/voynichizzatore/commit/4b1383c4320e7448e98f0d106bce4163374c4d7f)


### Direct ink, modern readers and an order intervention, 1 December 2026

Gheuens’s survey released a sourced comparison of ink width and modern word-break judgments. Its 47 manually measured or·aiin cases gave 31 matches to pairs of consecutive editorial boxes. The crosswalk and two complete-line visual readings further qualify the earlier pixel-scale claims. The generator's wide-rectangle failure remains unresolved on ink measurements. [New measurements, matched cases and limits](../SPACING.md) · [Source, release and attribution](../../inputs/reader-spaces/NOTICE.md)

In the modern fixture, three within-page shuffles destroyed the measurable end-to-start pattern and preserved all 608 plaintext bytes. Three whole-book shuffles changed every page's word counts and led the decoder to reject the files. This verifies the result in the specific construction used as a control. [Interventions and independent decoder check](../../text-analysis/boundaries/message-controls/README.md)
