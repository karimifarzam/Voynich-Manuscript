# Reproducing the analyses

The pinned environment is Python 3.12 with NumPy and lxml at the versions in [requirements.txt](../requirements.txt). The replay was also verified on Python 3.13 with NumPy 2.5. The quick check uses only the standard library. The primary scan, both IVTFF editions, the normalized Latin comparison passages and the word rectangles are included. The replay reads local files and takes about two minutes.

```sh
python3 scripts/reproduce.py quick
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/reproduce.py all
```

On Windows, activate the environment with `.venv\Scripts\activate`, or call the Python executable inside that directory directly. Run commands from the repository root. Use `python scripts/reproduce.py --help` for the available analyses.

| Command after `python scripts/reproduce.py` | What it checks |
|---|---|
| `quick` | Gallows counts, the 17-place ring and the simultaneous zodiac-name search. |
| `q`, `endings`, `objects` | Word-boundary effects, held-out spelling families and the masked botanical judgments. |
| `calendar`, `names`, `ring-order`, `body-column`, `outer-column` | Separate hypotheses about readable names, ordinal positions and manuscript layout. |
| `junction`, `distance`, `registers`, `predict-q`, `labels-q` | The boundary study: the link between neighbouring words by kind of boundary and by measured gap, openings by context, prediction of `q` on held-out quires, and the label lookup with `q` ignored. |
| `all` | All 26 analyses and all 91 computational result tables from the four studies. |

The runner verifies the five source-input hashes, executes each original analysis in a fresh temporary directory, verifies the names of the output tables, and compares every CSV row and cell with the reference version. It tolerates platform line endings. A mismatch exits with a failing status. To keep intermediate files or alter a parameter, run the experiment’s original script with its documented arguments. The original CSVs remain available in Git. [Input hashes](input-sha256.txt) · [Expected tables per analysis](expected-tables.csv)

### Inspect one published result

```sh
python decipherment/nulls/q-prefix.py --inputs transcriptions --output build/q
```

Open `build/q/matched-tests.csv` for the randomization results and `build/q/character-counts.csv` for the counts by edge character. Start with the ZL split-spaces rows that match the same base, position and paragraph-opening status. Compare the IT rows separately.

### What comes from observation

The word rectangles used by `distance` are a semi-automated reading of the page images by the voynichese.com project. They are an input, like the transliterations. [Licence and limits](../inputs/geometry/NOTICE.md)

The 209 scan notes, the folio crosswalk, caption-to-object assignments, masked ratings and marked positions of the f66r columns are human- or AI-interpreted inputs. Recalculating a statistic checks the analysis conditional on those inputs. It does not recreate the historical act of writing or yield a second independent set of image judgments. The [blank image sheets and scoring criteria](../decipherment/objects) let a fresh reader score the images before opening the key.

To regenerate those sheets in a new directory with the optional image dependencies installed:

```sh
python decipherment/objects/make_blind_sheets.py facsimile/Voynich_Manuscript.pdf build/blind
```

The [PDF build](../publication/README.md) has a separate command. The repository keeps the published PDFs alongside their editable sources so reading the reports requires no setup.
