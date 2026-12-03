# Word association vectors

These four NumPy archives contain sparse feature vectors for exact spellings. The file name identifies the transcription (Takahashi, IT, or Zandbergen–Landini, ZL) and whether it includes clean words alone or all normalized first readings. Each row links a spelling to neighboring words, layout, glyph order and folio occurrences. The weights describe associations whose meaning still requires an outside check. [Feature definitions, normalization, example queries and limitations](../VECTORS.md) · [Query tool](../query.py)

From the repository root, run `python text-analysis/lexicon/query.py qokedy --edition ZL --features context` to inspect a word using context alone. The [word atlas](../README.md) also reports tests on held-out leaves.
