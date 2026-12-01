# The missing leaves

[Open the illustrated gallery (PDF, 30 pages)](missing-leaves.pdf) · [View all 28 sides together](contact-sheet.jpg) · [Read the Latin-character EVA transcriptions](transcripts.tsv) · [Trace every sampled or invented form](word-sources.tsv)

Fourteen skipped folio numbers in the later foliation of Beinecke MS 408 allow 28 recto and verso placeholders. The gallery gives each one a distinct fictional design. The opening pages explain the method. On each following page the English text describes the artist’s intention and offers another possible design. Two links lead to the surviving pages on either side of that gap. A missing foldout might have exposed more than two panels. The original number and size of the missing surfaces remain unknown. [Physical evidence for each side](../losses/README.md) · [Yale manuscript record](https://collections.library.yale.edu/catalog/2002046) · [Foliation and collation](https://www.voynich.nu/descr.html)

## What the surviving book supports

| PDF pages | Fictional sides | Evidence used to choose a page type |
|---|---|---|
| 3–4 | f12r–v | f11v and f13r both have a whole-plant design. Plant identity, text and orientation remain open. |
| 5–16 | f59r–f64v | Three inferred missing bifolia lie between primarily textual f58v with one star and whole-plant f65r. Plain text, marginal stars and plants illustrate the range. Their order is arbitrary. |
| 17–18 | f74r–v | Following the surviving archer, an ordered zodiac series suggests Capricorn and Aquarius. The choice of goat, pouring vessel, thirty positions, side assignment and the two-ring layout all belong to the reconstruction. |
| 19–22 | f91r–f92v | The entire gathering is missing. Whole plants on the neighboring f90v1 and f93r suggest a weak herbal comparison. Two sides offer plain writing as another possibility. |
| 23–26 | f97r–f98v | The entire gathering across the transition from f96v’s whole plant to f99r’s containers and small specimens is missing. The sequence shown here is one of many. |
| 27–30 | f109r–f110v | A missing central bifolium separates f108v and f111r. Long passages accompanied by marginal stars have comparatively strong local support. The intended subject, number of entries, colors and meaning of each star remain unknown. |

The case for each gap and the conjectured conjugate leaf are documented separately. The design table identifies each chosen visual, its English description and its alternative. [Per-side evidence and Yale links](../losses/losses.csv) · [Editable designs](design.tsv)

## Where the writing comes from

The gallery contains **1,810 positions in 347 lines or individual labels**. At 1,782 positions it samples a surviving Zandbergen–Landini (ZL 3b) occurrence. At 28 positions it supplies a different invented spelling, one per side. EVA records graphic forms using Latin characters. A word selected for the picture of a goat supplies no reading for “goat.” [Normalized ZL and Takahashi transcriptions](../../transcriptions/) · [Transcription catalogue](https://www.voynich.nu/transcr.html) · [IVTFF format](https://www.voynich.nu/software/ivtt/IVTFF_format.pdf)

For example, the first fictional line on f12r reads **or chol daiin ykydy ckhy oeees**. Its fourth form, **ykydy**, takes **yky** from *ykychy* at f11r.3, slot 4, then **dy** from *dydy* at f14v.7, slot 4. The matching internal unit is **y**. All five other forms in the line have individual source addresses. The English caption on that side describes the picture of a fruiting stem. [Line transcriptions](transcripts.tsv) · [Token-by-token origins](word-sources.tsv)

1. For each missing side the generator uses a fixed window of surviving leaf numbers. The windows are 10–14 for Q2, 55–66 for Q8, 70–73 for Q12, 89–95 for Q16, 94–100 for Q18 and 106–113 for Q20, inclusive. These windows can cross gathering boundaries. Physical neighbors shown in the footer designate the whole gap.
2. The source bank admits clear lowercase occurrences up to 14 EVA characters, with the reader’s uncertainty flags empty. Running text draws from IVTFF P0/P1, zodiac labels from Lz, and labels beneath specimen drawings from Lf/Lc. Each eligible occurrence in its bank has equal weight. Individual draws use replacement. Word order, line lengths and page geometry are invented and the model makes no grammatical prediction.
3. The pseudorandom seed is the first eight bytes of the SHA-256 digest of the UTF-8 string formed by joining “MS408-lost-sides-v1|” and the side name, interpreted as an unsigned big-endian integer. Processing follows the order in the design table. Each side receives one constructed form. The algorithm joins two donors at a common internal unit, keeps the first donor through that unit and takes the second donor after it. It accepts three to ten units if they re-segment identically in the project reader. The EVA groups ch, sh, cth, ckh, cph and cfh count as single units here.
4. Each new spelling must be absent from all normalized first readings in both complete input files and from the previously generated examples. Each multiword line must differ from every *complete* recorded locus in both input files. Shorter sequences and ordinary single labels can recur in the surviving book. Other readings, transcriptions and editorial segmentations may change measures of novelty.

Output slots and line numbers begin at 1. Donor slots and unit indices begin at 0. A locus such as f72r2.24 refers to the transcription’s panel and locus numbering. The typeface input column records capitalization needed for joined digital forms. [Sampler](sample.py) · [Corpus reader](../../boundaries/ivtff.py)

## Pictures and type

**Eleven botanical illustrations** are details cropped from the *Carrara Herbal*, British Library, Egerton MS 2020, Padua, about 1390–1404. The source manuscript is a historical comparison to the Voynich's illustrated herbal genre. Each crop is visibly credited on its gallery page and links to a specific Commons photograph bearing the PD-Art notice. Some Commons entries repeat the same legacy British Library illustration ID for distinct photographs. The provenance register therefore uses the precise Commons filename, crop coordinates, and source and cropped-image hashes. No source folio identification is inferred from those repeated IDs. [British Library catalogue](https://searcharchives.bl.uk/catalog/032-001982947) · [Commons collection](https://commons.wikimedia.org/wiki/Category:Carrara_Herbal_(c.1400)_-_BL_Egerton_MS_2020) · [Artwork register](art-sources.csv)

**Six new AI-generated illustrations** depict a goat, a water carrier, three containers, two roots, two containers and four detached leaves. The source sheet and exact crops are included. The marginal stars, wheels, page layouts and colors are modern design choices. The series contains eleven botanical layouts, five plain-text layouts, seven starred layouts, two zodiac wheels and three specimen layouts. [Original modern illustration sheet](art/assisted-sheet.png) · [Per-side design table](design.tsv)

**Fairfax EVA HD** reproduces the project's EVA forms in an open-licensed digital font. Copyright 2017–2019 Kreative Software, SIL Open Font License 1.1. The reserved names are listed in the supplied license. The font is bundled unmodified at upstream revision 481434bb3be79783a20c2d66a1648bdf9fa0866f. The renderer follows the default lowercase ch, uppercase Sh, and uppercase medial gallows in cKh, cTh, cPh and cFh for joined figures. The regularized shapes and spacing identify a typographic example. [Upstream typeface](https://github.com/kreativekorp/voynich-unicode/tree/481434bb3be79783a20c2d66a1648bdf9fa0866f) · [License](fonts/OFL.txt) · [Upstream mapping](fonts/EVA-MAPPING.txt) · [Landini’s EVA reference, p. 4](https://voynich.nu/hist/gabriel/eva2_reference.pdf)

## Rebuild and verify

From the repository root, the first command builds the PDF, contact sheet and both transcript tables offline. The second independently checks the listed donor addresses, windows, registers, spelling joins, novelty against both editions, correspondence of lines and token slots, artwork hashes, 28 side titles and 56 Yale links. The final command verifies the release files against the recorded SHA-256 digests. The digests identify file contents and carry no assertion of historical authenticity.

~~~sh
python -B interpretation/reconstructions/build.py
python -B interpretation/reconstructions/verify.py
(cd interpretation/reconstructions && sha256sum -c checksums.sha256)
~~~

The release build used Python 3.12.14, ReportLab 4.4.9, Pillow 13.0.0 and PyMuPDF 1.26.6. Running the release build twice in that environment reproduced identical PDF, image and transcript bytes. For alternate PDF or contact-sheet output locations, pass the paths via `--output` and `--contact`. The sample tables are regenerated in this folder. [Renderer](build.py) · [Validation](verify.py) · [All file checksums](checksums.sha256)
