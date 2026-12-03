# Can a repeated plant drawing supply a repeated word?

The same portion of a plant sometimes appears on a full-page plant drawing and among the smaller fragments beside containers. A straightforward prediction is that a label attached to the fragment recurs as the first word, or somewhere else, in the prose beside the larger plant. This test checks that precise prediction.

## Selecting the drawings

The sample comprises all nine herbal–fragment pairs in Jorge Stolfi's illustrated “Matches between Herbal and Pharma” table. Their shapes, including pose and perspective, motivated their selection. René Zandbergen's quire descriptions identify the corresponding numbered fragments and distinguish writing attached to a plant from writing attached to the neighboring vessel. On the f89 foldout, Stolfi calls the composite page f89v3, while the loci for its writing are filed under f89v2 in the tested editions. The number for the f19r match is 240 in Zandbergen’s scheme. Selecting known matches tests label reuse directly, though their concentration on two physical folios limits generalization. [Stolfi's illustrated pairings](https://www.ic.unicamp.br/~stolfi/EXPORT/projects/voynich/work/projects/voynich/Notes/091/report/report_091.html) · [Quire 15, including f89v2](https://voynich.nu/q15/index.html) · [Quire 19, including f102](https://voynich.nu/q19/index.html)

## Counting words

The script reads two editions of the European Voynich Alphabet (EVA) transliteration separately. The one-letter and multiletter sequences represent the appearance of glyphs. Their pronunciation and meaning are unknown. The first token is the first space-delimited unit of paragraph writing on the herbal page in the edition's normal reading order. The whole-page and whole-manuscript checks include every paragraph locus (IVTFF code beginning with P). The exact-match test uses the plant labels at the five specified Lf loci. Vessel labels are excluded.

The parser splits on full stops, ambiguous spaces (commas), and gaps marked as interruptions by a drawing. It drops editorial comments and paragraph markers, uses the first transcribed alternative in square brackets, and removes grouping braces. Unreadable and rare-glyph placeholders cannot match the five plain-letter labels. Counts describe these editorial readings of the manuscript. The script verifies each input file's SHA-256 digest. [Transliteration editions and format](https://voynich.nu/transcr.html)

## Findings and controls

Four fragments have no individual label. Among the five labeled pairs, zero labels match the first word and zero appear as an exact token elsewhere on the paired herbal page. This holds in both editions, including the one case in which the editors disagree on the label's reading. The two editions describe the same manuscript and these are five observations in total. Empty count cells indicate an absent label.

As a check that the method can detect a recurrence, both editions find the f89v2 label “chokam” in the paragraph text of f52r. Four of the five forms are absent from paragraph text across the entire manuscript under this test. Even unrelated pages would therefore usually lack the labels. The result defeats a literal name-repeat rule in this sample. It cannot discriminate a plant name from an ingredient, preparation or property, or rule out inflection, abbreviation, varied spelling, cipher variation or transcription error.

## Reproduce the CSV

Obtain ZL3b-n.txt and IT2a-n.txt from the [IVTFF source directory](https://www.voynich.nu/data/), using the releases above. Run this from the folder containing the script and substitute the directory holding those two source files.

```sh
python3 check_plant_labels.py /path/to/source_files > plant_label_checks.csv
```
