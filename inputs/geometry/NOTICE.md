# Word rectangles on the page images

`word-boxes.csv` gives one row per transcribed word on 223 pages: the page name, the word's index in reading order, its EVA spelling, and the left edge, top edge, width and height of its rectangle. Coordinates are on a 3-pixel grid in a layout about 600 pixels wide. The file has 37,464 rows and SHA-256 `9998da2aafefc8e4c7688bbe10bd5c30f9305b05c353954acebd28e38d00c71a`.

## Origin

The rectangles were made by the Voynichese project (voynichese.com), which bound an EVA transcription based on Takahashi's to areas of the Beinecke page images by a semi-automated process. The project released the data under the [Apache License 2.0](LICENSE-2.0.txt).

> Copyright (C) 2014 The Voynichese Project. Licensed under the Apache License, Version 2.0. You may obtain a copy of the License at http://www.apache.org/licenses/LICENSE-2.0

[Project description of the data](https://github.com/voynichese/voynichese/blob/wiki/DataSets.md)

## Changes made here

The per-page JavaScript files were read from the reproducibility archive of Rozanova and Temerev (2026), commit `956a7c4fc39981f4d116fa3f4edfccce6d065571`, folder `data/voynich-units/morphometry_voynichese/voynichese_boxes`. Each file's word list and rectangle list were joined into rows and the pages concatenated in folio order. No coordinate or spelling was altered. Pages f101r, f101v, f116v and the Rosettes foldout have no rectangles.

[Archive](https://github.com/lrozanova/voynich-units) · [Paper](https://arxiv.org/abs/2608.17096)

## Cautions

The project does not document how the rectangles were drawn. They are a third reading of where each word begins and ends, alongside the two transliterations, and should not be treated as measurements of ink. The pages f68r3, f68v3, f70r2, f70v2, f72r3, f72v3, f89r2, f89v2, f101r1 and f101v2 have text outside the project's viewport.
