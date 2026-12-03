# The Six Gates: a predicted mystical reading

**This folder answers one question: if the Voynich Manuscript were a Hebrew and Aramaic handbook of Kabbalistic teaching, what would each page most likely say?** The answer is a PDF that sets every public scan beside a predicted English reading. [Open the PDF](six-gates.pdf)

The reading has 2,076 pieces of English, about 71,500 words: running text read as running text, and labels, herb pages and starred entries read one by one.

**It is conjecture, not a translation.** Nobody can read the script. The reading starts from the assumption that the book is Jewish and mystical, and asks what would follow. It does not test that assumption, and the tests elsewhere in this repository have not confirmed it.

The folder stands apart from the rest of the repository. The readings were written without consulting the other studies, and nothing here changes them. It is also separate from the two imagined readings in the [folder above](../README.md), the first edition and Astra, which another session wrote independently from the same premise. It is named for the six gates of the book it assumes.

## How a page is read

1. **The picture.** Each scan was looked at, and what is drawn decides what the page is about.
2. **The layout.** A page is divided into the pieces a reader takes in one at a time: a paragraph, a label beside a drawing, a ring of writing round a wheel, a spoke. Each piece gets English about as long as the original. Running text is read as running text, and the bathing section is read as one continuous discourse. Labels, herb pages and the starred entries are read one by one.
3. **Recurring words.** 136 common words each have one fixed motif. The motif comes from a Hebrew or Aramaic word that the modern transliteration happens to resemble. The letters of that transliteration are not sounds, so this is a device for consistency and no more. In the PDF, words in blue echo the recurring words of that piece. [Word table](anchors.csv)
4. **The assumed book.** A handbook in six gates: herbs, the heavens, the months, the waters of purification, compounds and daily remedies. [Plan, voice and rules](CONVENTIONS.md)

## What is here

| File | What it holds |
|---|---|
| [six-gates.pdf](six-gates.pdf) | All 209 public scans with their readings beside them, on 302 sheets. Foldouts and crowded diagrams first get a full-size sheet of the whole page, and their reading follows in columns beside a small copy. Long readings run on to continuation sheets. A contents sheet and the PDF's bookmarks lead to each part and each scan. |
| [pages/](pages/) | One file per scan: what is drawn, what the page is taken to say, what shaped the reading, and the English for each piece. |
| [CONVENTIONS.md](CONVENTIONS.md) | The assumed plan of the book, the label rules, the voice, the length rules and a worked example. |
| [anchors.csv](anchors.csv) | The 136 recurring words, the Hebrew or Aramaic word each is read as, and its motif. |
| [pages.csv](pages.csv) | All 209 scans with their panels, and how many pieces and words each has. |
| [labels.csv](labels.csv) | Every label spelling, the scans it occurs on and the name or names it was given. |
| `layout.py`, `check.py`, `labels.py`, `build.py` | Cut the scans and layouts, check the readings against the layouts, index the label names, and build the PDF. |
| `ivtff.py` | A copy of the transliteration reader, kept here so that the folder does not depend on other code. |

## Rebuild

```
python publications/mystical-reading/six-gates/layout.py
python publications/mystical-reading/six-gates/check.py
python publications/mystical-reading/six-gates/labels.py
python publications/mystical-reading/six-gates/build.py
```

The scripts read the public facsimile in `inputs/facsimile/`, the Zandbergen–Landini transliteration in `inputs/transcriptions/` and the scan list `inputs/facsimile/scan-register.csv`. They need `pymupdf`, `Pillow`, `reportlab` and the DejaVu fonts. `layout.py` writes its images and layouts to `work/`, which is not kept in the repository.

## Limits

- The scans are those of the public facsimile, mostly 1,536 pixels tall. Small details were enlarged from them and cannot be sharper than the source.
- The transliteration gives the order of labels but not their position, so a label's name is matched to a drawing by its order and the look of the page.
- Folio 101v is one page in two panels, on scans 179 and 180. Its ten lines of writing run across the fold, so they are read once, with scan 179. The second panel's plant labels were never transcribed and have no reading.
- The pages were written in separate batches from the same conventions, with an AI model looking at each scan. A label spelling keeps one meaning wherever it occurs, though its form can vary between a Hebrew-style name ("Kalli'el, Bride of God") and its English ("The Bride"). Single signs in lists are the exception: on list pages they stand for numbers, directions or initials, so their sense depends on the list.
- The last page, f116v, is mostly in a later hand and in ordinary letters. Its reading says so.
