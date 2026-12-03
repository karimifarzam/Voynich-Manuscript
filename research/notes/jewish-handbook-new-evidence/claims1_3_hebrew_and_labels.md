# Claims 1 and 3: Hebrew or an abjad as the underlying system, and one-off plant labels

Compiled 2026-12-01. All web sources were read through Exa in this session. Not repeated here: what `research/hypothesis/hebrew-and-labels.md`, `research/knowledge-base/02` and `04`, `interpretation/hannig/` and `interpretation/astromagia-ciphers/hebrew.md` already hold (Hauer and Kondrak's headline numbers, Morgenstern, Koppel, Hannig, Rubin, the label census, the mezuzah and Genizah ciphers, Abulafia, atbash).

Conventions. Grades: [peer-reviewed], [proceedings], [preprint], [blog], [catalogue]. Each point ends with **Strength** (for the claim it bears on) and **Undercut** (what weakens it). **[own computation]** marks numbers I computed in this session from public files; they are exploratory, unreviewed, and the scripts are not in the repository (recipe in section 2).

---

## 1. Which studies since 2010 bear on Hebrew or an abjad as the underlying system?

### Takeaway
No study since Hauer and Kondrak gives positive, independent evidence for Hebrew. The most that later calibrated work says is that Hebrew (with Arabic) is where the tests lose power, and the measurements of entropy, vowel detection and morphological complexity all count against an ordinary abjad.

### Cited Findings

**Favouring or leaving room for Hebrew or an abjad**

- **Reddy and Knight (2011)** [proceedings]. Data: 43 Currier B pages, 17,597 tokens, 3,920 types, 35 characters, against 19,327 words of the Quran (Buckwalter), the Wall Street Journal and Sinica Chinese. No Hebrew text was tested. A two-state letter HMM gave the word grammar a\*b (last character against all others), which they also obtained for undiacritized Arabic and devowelled English; word-type lengths are binomial as in Buckwalter Arabic and devowelled English. Their wording: "A more likely explanation is that the script is an abjad". **Strength: weak to moderate, for an abjad only.** **Undercut:** Bowern and Lindemann attribute the a\*b result to glyphs confined to word-final position, and abjads have higher, not lower, conditional entropy (below). — [Reddy and Knight](https://aclanthology.org/W11-1511.pdf)
- **Zhang and Sheng (arXiv 2610.34499, October 2026)** [preprint]. Programs for copying and for ciphers are fitted with equal search budgets and judged on 15 held-out statistics; solvers are first checked on enciphered controls in 16 languages, among them "medieval Hebrew, classical Arabic and classical Persian written as consonants". One cipher survives: a two-key nomenclator whose scribe miscopies 37 to 56 percent of words. "The first set stays open in Arabic, where one control reaches a gap of only 0.074 against 0.115 for ZL, and both sets stay open in Hebrew." **Strength: weak.** The cipher "remains open only in Arabic and Hebrew" because true Hebrew controls do not score above the manuscript, so the test is undecided there; it is not a detection of Hebrew. **Undercut:** language models for 13 of the languages were trained on only 84,000 to 1.3 million words; the surviving cipher needs more than half of all words miscopied. — [abstract and section 3](https://arxiv.org/abs/2610.34499v2) · [section 6.3](https://arxiv.org/html/2610.34499)
- **Schwartz (1 October 2026, self-described preliminary, partly AI-generated)** [preprint]. 130 reading hypotheses in 18 languages, fitted on half of each hand's pages and scored on the rest; Hebrew is scripture "with the vowel points removed". "The nearest simple substitution, into Hebrew, falls 2.8 bits per word short of the passing mark"; the nearest consonantal reading falls 2.1 short. For the fixed-rule anagram (the last stage of Hauer and Kondrak's method): "A Hebrew reading fails only the language ranking, and an Arabic one passes outright, but so does an Arabic reading of most disguised German and English herbal and recipe texts. The test is therefore uninformative for both Semitic languages." **Strength: weak.** Hebrew is the least-bad substitution target, and still fails. **Undercut:** the passing mark was set on scripture and accepts a correct reading of other genres in about one trial in a hundred; one threshold "was widened after its own Hebrew control missed it". — [summary](https://bootloops.ai/summaries/voynich.html) · [paper, sections 3 to 4.2](https://bootloops.ai/voynich.pdf)
- **Bowern and Gaskell (2022)** [proceedings]. 22 text manipulations, 42 metrics, 893 comparisons; all source texts are in the Latin alphabet, so no Hebrew. "The closest matches are with the text manipulations that remove phonemic contrasts ..., that remove vowels, or that sort letters in words into alphabetical order"; devowelled Uzbek, Turkish and Latin are among the nearest, but "no manuscript is as close as the other samples of Voynichese". **Strength: weak, for vowel omission plus letter sorting as a mechanism.** **Undercut:** several gibberish samples are equally close. — [CEUR paper 6](https://ceur-ws.org/Vol-3313/paper6.pdf)
- **Turenne (arXiv 2609.20835, 2026)** [preprint]. States that Voynich tokens "behave similarly to those of consonantal writing systems such as Hebrew or Arabic" (28 frequent symbols against 22 to 74 phonetic units in 13 languages), then concludes the book is a pastiche, not a language. Frequency-rank conversion into 13 medieval languages, Hebrew included, by 39 ChatGPT queries gave no readable words. **Strength: very weak** (no benchmark, LLM-based). — [ar5iv text](https://ar5iv.labs.arxiv.org/html/2609.20835)
- **Hromada (arXiv 2107.05381, 2021)** [preprint]. An evolutionary search maps zodiac labels to lists of feminine names; fitness is best for Balto-Slavic, Balkan or Hebrew name lists, and for Hebrew it is "significantly better" when the characters of each token are reversed. **Strength: very weak** (a crib search with many free mappings; three language strata tie). — [arXiv](https://doi.org/10.48550/arxiv.2107.05381)
- **Keldysh Institute group (2016)** [preprint]. Letter-frequency fits and Hurst exponents on Takahashi's text against Indo-European and Uralic texts with vowels removed; no Semitic language. Conclusion: a vowelless mixture of two languages. The two versions disagree on the mix: 60% Germanic and 40% Romance in the Russian preprint, 30% and 70% in the English one. **Strength: weak, for vowel omission; none for Hebrew.** — [Russian preprint](https://doi.org/10.20948/prepr-2016-52) · [arXiv 1611.09122](https://arxiv.org/html/1611.09122)

**Against Hebrew or an abjad**

- **Lindemann and Bowern (arXiv 2010.14697)** [preprint]. Conditional character entropy h2: Hebrew Wikipedia 3.664 (28 characters, 194,947 words), Arabic 3.702; historical abjads 3.5 to 4; every Voynich subset 1.91 to 2.56. Adding niqqud to Genesis lowers h2 by 0.25 bits, so omitting vowels moves entropy the wrong way. "If Voynichese is an abjad, it is a highly unusual one." **Strength against a plainly written or simply substituted Hebrew: strong.** **Undercut:** says nothing about verbose or many-to-one encodings, which can lower h2. — [sections 4.4 to 4.5 and appendix B](https://arxiv.org/html/2010.14697v2)
- **Bowern and Lindemann (2021)** [peer-reviewed]. Sukhotin's algorithm picks EVA a, o, e, i as vowels, and "almost all words in MS408 have one of the characters picked out", whereas in abjads many words have none. On the Hebrew proposal: "not proven at best, and more accurately unconvincing". — [section 2.3.1](https://lukelindemann.com/docs/annual_review_2020.pdf) · [section 5.2](https://alumniacademy.yale.edu/sites/default/files/2021-07/The%20Linguistics%20of%20the%20Voynich%20Manuscript.pdf)
- **Acedo (2019)** [peer-reviewed]. Two-state HMM on 228,836 characters of Takahashi's EVA separates a, c, e, o, y as likely vowels; if the script is an abjad it "would be impure". **Strength against a pure abjad: moderate.** **Undercut:** EVA splits glyphs arbitrarily; one run. — [Acedo](https://www.mdpi.com/2297-8747/24/1/14)
- **Lindemann (2022)** [proceedings]. MATTR (window 1,000) and share of the 70 commonest words, 160 Wikipedia languages in ten families, plus Genesis in Hebrew as a historical control. Family ranking by distance: full text Iranian, Germanic, Indic, Romance, Slavic, Celtic, Semitic (7th of 10); Voynich A puts Semitic 5th, Voynich B 7th. "Semitic languages like Hebrew and Arabic ... are possible but less likely candidates." **Strength against: mild.** **Undercut:** the Hebrew Genesis control itself ranked Semitic only third (after Uralic and Turkic). — [CEUR paper 9](https://ceur-ws.org/Vol-3313/paper9.pdf)
- **Hauer and Kondrak's own alphagram result** [peer-reviewed]. The minimum alphagram distance of Voynich words is 0.996, "less than half the corresponding number for Hebrew", and the ratio of expected to minimum distance is "below 2 for any of the five languages, but above 4 for the VMS". The letter order inside Voynich words is therefore unlike Hebrew's; Hebrew fits only if letters were re-sorted. — [section 5.3](https://aclanthology.org/Q16-1006.pdf)

**Criticism and replication of Hauer and Kondrak (beyond what the repository has)**

- **Zandbergen** [blog]: the result holds strictly for Currier B in Currier's 35-symbol alphabet; Hebrew has 22 letters (27 with finals) and the paper never says how 35 symbols map to them; the translated first line is Currier A; the UDHR sample is modern Hebrew; the obvious next step, repeating the analysis with the other transliterations, had not been done. — [voynich.nu](https://www.voynich.nu/misc/misc_01.html)
- **Gorman** [blog, computational linguist]: the language-identification method and evaluation "appear to be sound", but nothing shows the manuscript is a substitution cipher with anagrams, and total vowel omission would be atypical. — [Wellformedness](https://www.wellformedness.com/blog/another-pseudo-decipherment-voynich-manuscript/)
- **Argamon, quoted in The Verge** [news]: the method gives no likelihood for its best match; "Someone has to have the highest score". — [The Verge](https://www.theverge.com/2018/2/1/16959454/voynich-manuscript-mystery-ai-decoded-debunked)
- **Averyanov (July 2026)** [blog]: reports that eight languages passed through "the Voynich cipher model" leave the same fingerprint, so "Hebrew winning such a ranking is not evidence about Hebrew". No data or code on the page. — [voynich.site](https://voynich.site/en/hypotheses/hebrew-anagrams/)
- No published replication was found. My own exploratory re-run is in section 2.

**Neutral, one line each**

- Amancio et al. (2013): New Testament in 15 languages including Hebrew and Arabic; their own control could not name the language of known books (English ranked behind Greek and Russian), so no language verdict. — [PLOS ONE](https://journals.plos.org/plosone/article?id=10.1371%2Fjournal.pone.0067310)
- Montemurro and Zanette (2013): no language comparison beyond showing language-like keyword structure (already in knowledge-base 04).
- Jaskiewicz (2011) and Hauer and Kondrak's letter-frequency method: Moldavian, Thai, Mazatec; not Hebrew. — [section 2.1](https://aclanthology.org/Q16-1006.pdf)
- Zelinka et al. (2023), neural comparison of glyph shapes with seven Indian scripts only: irrelevant to Hebrew. — [Applied Soft Computing](https://doi.org/10.1016/j.asoc.2023.110217)
- Parisel (2025), cited by Zhang and Sheng: glyph sequences are slightly more predictable read right to left; Schwartz found the ordinary order fits best of eleven. Not read at first hand. — [Zhang and Sheng, section 2](https://arxiv.org/abs/2610.34499v2)

### Inferences
- The defensible wording for claim 1 is narrow: Voynich word shapes (length and repeated-letter patterns) resemble Hebrew's more than other languages'; no test has shown Hebrew content.
- Every calibrated study that included Hebrew found either a failure (Schwartz) or no power (Zhang and Sheng, Schwartz's anagram row). A design that wants to say something about Hebrew must first show its test recovers Hebrew from a disguised medieval Hebrew control.

### Gaps
- Full texts of Bowern and Lindemann's section 5.2 sources, Parisel 2025 and Timm and Schinner's 2021 review were not read.
- I found no 2020–2026 neural language-identification paper that reports a Hebrew score for the manuscript.

---

## 2. What exactly did Hauer and Kondrak do, and are code and data public?

### Takeaway
The code is public and the method is simple enough to redo in a few lines; the Voynich file and the UDHR splits are not distributed. Redone with public data, Hebrew does rank first on Currier B, but it also ranks first for Latin enciphered with the Naibbe cipher and for meaningless generator text, so the ranking reflects Voynich-like word shape, not plaintext language.

### Cited Findings

**Procedure, from the paper**
- Voynich text: 43 Currier B pages obtained privately from Reddy and Knight (17,597 words, 95,465 characters, 35 Currier symbols). Zandbergen identifies them as the 20 biological pages (ff. 75–84) and 23 recipe pages (ff. 103–116r). The source file was `voynich.now`. — [paper 5.1](https://aclanthology.org/Q16-1006.pdf) · [Zandbergen](https://www.voynich.nu/misc/misc_01.html) · [Reddy and Knight 2.2](https://aclanthology.org/W11-1511.pdf)
- Comparison set: the UDHR in 380 languages from the SeedLing corpus (eight dropped for formatting), mean 1,710 words and 11,073 characters, split 66% training, 17% development, 17% test. Texts are in their native scripts; no vowels were removed for language identification. — [paper 3.4](https://aclanthology.org/Q16-1006.pdf) · [SeedLing paper](https://aclanthology.org/W14-2211/) · [SeedLing data](https://github.com/alvations/SeedLing)
- Word comparison: each word becomes its "decomposition pattern", the sorted counts of its distinct symbols (seems → 2,2,1). Texts are compared by Bhattacharyya distance between pattern distributions. The pattern ignores letter identity and order but needs word spaces, and "the effectiveness of the method comes partly from capturing the distribution of word lengths". — [paper 3.2](https://aclanthology.org/Q16-1006.pdf)
- Trial decipherment: greedy swap search maximising a character-bigram model, 20 random restarts, at most 5 × alphabet-size iterations, swaps drawn from the 10 least common bigrams. It assumes letter order is intact, so it is inconsistent with the anagram hypothesis. — [paper 3.3](https://aclanthology.org/Q16-1006.pdf)
- Vowels and order in the decipherment stage: five corpora (Tanach 309,934 words; King James, Italian and Vulgate Bibles; Quran); vowels stripped to make "abjad versions" of English, Italian and Latin, whose pattern distances to the Voynich text are 0.159, 0.176 and 0.245 against Hebrew's 0.020; words stored as alphagrams (letters sorted), unscrambled by a word-trigram Viterbi decoder (unigrams only for the 72-word herbal sample). — [paper 4.2–4.3, 5.1, 5.4](https://aclanthology.org/Q16-1006.pdf)

**Code and data**
- Code: `bmhauer/hk-langid`, Perl, CC BY-SA 4.0, last commit 10 February 2016. The README says data are not included "due to limitations of both licensing and space". The solver builds on `bmhauer/hhk-decipherment`. — [repository](https://github.com/bmhauer/hk-langid)
- Details visible only in the code (`langid_probdist.pl`, `ProbDist.pm`), read in this session: the command was `-c 'udhr-unicode/*.tes' -p 'udhr-unicode/*.tra' -d pattern`; patterns are counted over word tokens, not types; text is lower-cased and a punctuation class is deleted; words are split on white space and words over 50 characters skipped; characters are Unicode code points, so the five Hebrew final forms count as separate symbols; distance is −ln Σ√(p·q) over the union of patterns. — [repository files](https://github.com/bmhauer/hk-langid)
- Replication hazard: the default deletion class includes the digits 0–9 and `*`, which are glyph codes in Currier's alphabet (4, 8, 9, 2). The flag `-s` switches deletion off for the ciphertext; the published character count implies the digits were kept. — [repository files](https://github.com/bmhauer/hk-langid)
- Hauer's MSc thesis reprints the experiment. — [University of Alberta](https://ualberta.scholaris.ca/server/api/core/bitstreams/5da373f7-c85e-4a64-b0b6-5e0132dd8139/content)

**Exploratory re-run [own computation]**
Recipe: token-level decomposition patterns and Bhattacharyya distance exactly as in `ProbDist.pm`; comparison set is NLTK's copy of the UDHR (313 usable whole files, not the authors' 380 training splits); Voynich text is paragraph loci of the biological and stars sections from the repository's ZL3b and IT2a files, clean tokens only, read with `text-analysis/boundaries/ivtff.py`. Three unit conventions: raw EVA letters; benches (ch, sh, cth, ckh, cph, cfh) as one unit; "Currier-like" (benches plus each run of i with its final n, r, m or l as one unit). Data: [NLTK UDHR](https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/corpora/udhr.zip) · [control texts](https://github.com/lrozanova/voynich-units) · [Naibbe cipher](https://www.tandfonline.com/doi/full/10.1080/01611194.2025.2566408) · [Hebrew Bible](https://github.com/openscriptures/morphhb)

| Text (tokens) | Units | Nearest sample, distance | Hebrew rank of 313 |
|---|---|---|---|
| Voynich B, ZL (17,493) | Currier-like | Hebrew 0.021; next Persian 0.045 | 1 |
| Voynich B, ZL | benches | Hebrew 0.026; next Arabic 0.055 | 1 |
| Voynich B, ZL | raw EVA | Hebrew 0.041; next Arabic 0.060 | 1 |
| Voynich B, IT (17,632) | all three | Hebrew 0.021 / 0.026 / 0.040 | 1 |
| Herbal A, ZL (7,667) | Currier-like | Beti 0.029; Hebrew 0.070 | 12 |
| Herbal A, ZL | raw EVA | Hebrew 0.035 | 1 |
| **Naibbe ciphertext of Latin**, Pliny (34,764) | Currier-like / benches / EVA | Hebrew 0.028 / 0.031 / 0.044; next Arabic | 1 |
| **Naibbe ciphertext of Latin**, Caesar (40,000) | Currier-like / benches / EVA | Hebrew 0.029 / 0.033 / 0.046 | 1 |
| **Self-citation generator**, seeds 1, 2, 3 (37,502 each) | Currier-like | Hebrew 0.029; Beti 0.049 (Hebrew 0.059); Hebrew 0.029 | 1, 4, 1 |

The bullets below use the same data files as the table.

- The published 0.020 is reproduced (0.021) with different UDHR files and an approximated Currier alphabet, on both transliterations. **Strength: the ranking itself is robust for Currier B.**
- Word length alone already ranks Hebrew first for Voynich B (length-only distance 0.012).
- Noise floor: two disjoint 1,150-token samples of Voynich B differ by a median 0.012; a 1,150-token sample against Hebrew gives a median 0.026 (5–95%: 0.022–0.031). The nearest non-Hebrew UDHR text to Hebrew is Arabic at 0.037, so the authors' statement that Hebrew is closer to the Voynich sample than to any other UDHR text also reproduces.
- Biblical Hebrew matches only when glyph groups are merged. Distance from Voynich B to the whole Hebrew Bible: 0.039 with Currier-like units (it would rank 3rd, behind the two modern Hebrew files), 0.068 with benches merged (6th), 0.126 with raw EVA letters (51st). Genesis alone: 0.054, 0.093, 0.164. Modern UDHR Hebrew averages 4.5 letters a word, Genesis 3.8.
- Cross-check: a fuller re-run was being built in the repository while I worked (`interpretation/hebrew-ranking/`, untracked on 1 December, using the 388-file `udhr2` set, Genesis and Ibn Tibbon's *Kuzari*). Where the two overlap they agree: Genesis against the whole text in EVA letters is 0.143 in both, and its `controls.csv` also puts Hebrew first or second for the Naibbe text.
- Italian, Latin, Catalan, Occitan and Spanish are at 0.16–0.22 (ranks 114–230); their devowelled versions at 0.14–0.21, in line with the paper's 0.159–0.245.
- **Undercut, decisive for the inference to plaintext:** the method names Hebrew for texts whose plaintext is known to be Latin (Naibbe) and for text with no plaintext (self-citation). Naibbe was fitted to Voynich B word statistics, so this is expected, and it is the point: the statistic is a property of the word-forming system.

### Inferences
- Hauer and Kondrak's finding can be kept as a description (Voynich B words have Hebrew-like length and letter-repeat patterns) and should not be cited as evidence about the plaintext language.
- A fair test needs enciphered controls: medieval Hebrew, Latin and Italian run through the same candidate cipher, with the question whether the Hebrew control is closer to the manuscript than the others. With Naibbe the answer is already that Latin suffices.
- Currier A with merged units loses the Hebrew ranking, and Biblical Hebrew is near only with merged units, so any claim must state Currier language, alphabet and which Hebrew.

### Gaps
- The exact Voynich file and UDHR splits are unpublished; I did not contact the authors.
- The re-run uses 313 whole NLTK files, not the authors' 380 training splits; the scripts live only in the session scratch directory.
- Trial decipherment and the anagram decoder were not re-run.

---

## 3. Which features of written Hebrew are measurable and comparable?

### Takeaway
Published numbers exist for letter frequencies, prefix particles and abbreviations; word-length, word-final and doubling statistics had to be computed. The features that separate Hebrew from Voynichese most sharply are word-final predictability, doubled letters and adjacent repetition, and all three go against a direct letter-for-glyph Hebrew.

### Cited Findings

**Published**
- Final-form letters in three modern corpora (weighted): ך 0.39%, ם 2.68%, ן 1.36%, ף 0.22%, ץ 0.19% of letters, 4.84% together. Ben-Yehuda Project texts of 900–1700 (6,541,179 letters, finals merged): ו 12.12%, י 11.12%, מ 8.47%, ה 7.34%, ל 6.88%, א 6.59%. — [Hebrew Wikipedia, letter frequency](https://he.wikipedia.org/wiki/%D7%A9%D7%9B%D7%99%D7%97%D7%95%D7%AA_%D7%90%D7%95%D7%AA%D7%99%D7%95%D7%AA_%D7%91%D7%A2%D7%91%D7%A8%D7%99%D7%AA)
- Mean word length, modern prose forms: 290 letters in 61.5 words, about 4.7. — [HHD dataset paper](https://beratkurar.github.io/papers/icfhr2020_the_hhd_dataset.pdf)
- Prefix particles in the Torah, counted as morphemes: ו 13,768 of 125,807; article ה 9,109; ל 5,727; ב 3,881; מן 2,005; כ 571. — [Mova, Biblical Hebrew particles](https://mova.elamur.ai/free/en/docs/languages/hbo/05-pronouns-particles/)
- Share of written tokens that carry an attached word: 36,783 of 114,648 (32%) in the Modern Hebrew treebank; 2,438 of 5,288 (46%) in the post-rabbinic sample (Rashi, Shulḥan Arukh and others). The lexicon allows 174 prefix sequences. — [Mova, UD Hebrew](https://mova.elamur.ai/free/en/docs/languages/he/he/11-ud-analysis/) · [Itai, Wintner and Yona](https://aclanthology.org/L06-1031.pdf)
- Abbreviations: "one out of every 5-10 words" in printed rabbinic texts; 114,814 of 564,554 words (20%) in a responsa corpus, 42,687 of them ambiguous. Medieval marks: one to three dots, slanting or horizontal line, semicircle. — [BEREL](https://arxiv.org/pdf/2208.01875) · [HaCohen-Kerner et al.](https://aclanthology.org/P08-2016.pdf) · [Shafrir](https://www.academia.edu/38217682/The_abbreviations_in_ancient_and_modern_hebrew_pdf)
- Letter numerals and abbreviations in a real Hebrew herbal: the BnF transcription of hébreu 1199 f. 67v has ל' יום (30 days), ט''ו ימים (15 days), ג' ימים, ב'ל', ואח'כ and the like, roughly two dozen in about 500 words by my hand count. — [BnF catalogue](https://archivesetmanuscrits.bnf.fr/ark:/12148/cc8082r)

**Computed for the Hebrew Bible [own computation]** (Westminster Leningrad Codex with morphology, 305,507 written words, consonants only) — [data](https://github.com/openscriptures/morphhb). Voynich figures marked [own] are from the repository's ZL3b and IT2a files; the others are those already quoted in knowledge-base 04 from [Lindemann and Bowern](https://arxiv.org/pdf/2010.14697) (final glyphs), [Zandbergen](https://www.voynich.nu/extra/sol_ent.html) (first and last entropy), [Stolfi](https://www.voynich.nu/hist/stolfi/word-length-distr.html) (type length) and [Bowern and Lindemann](https://info-quest.org/documents/PDF/Bowern-2021-The-linguistics-of-the-voynich-manu.pdf) (repeats).

| Feature | Hebrew Bible | Voynich | Reading |
|---|---|---|---|
| Mean token length | 3.92 letters (sd 1.28); modern UDHR 4.5 | 4.45 units, ZL paragraphs [own] | compatible with plene Hebrew |
| Mean type length | 5.09 | 5.5 (Stolfi); 5.63 [own] | close |
| Tokens of length 2 / 3 / 4 / 5 / 6 | 14.8 / 23.7 / 30.8 / 19.7 / 8.3% | not computed | test |
| Ends in a final-form letter | 25.0% | n.a. | — |
| Commonest final letter; top six | 13.5%; 65.1% | 41% (y); 93% | **against** |
| Entropy of last letter; first letter | 3.78; 3.80 bits | 2.54; 3.21 bits | **against** |
| Begins with ו ה ב ל כ מ ש (any function) | 57.9% | n.a. | — |
| Carries a one-letter prefix particle | 36.1% (ו 16.7, ה 7.5, ל 4.8, ב 4.3, מ 1.9, כ 0.9) | qo- 17.3% of B, 9.2% of A [own] | see below |
| One-letter words | 0% | 3.3% (ZL), 1.7% (IT) [own] | fits a text with letter numerals |
| Adjacent doubled letter | 2.9% | 24.7% EVA, 12.7% Currier-like [own] | **against** |
| Any repeated letter in the word | 19.8% | 25.1% [own] | close; this drives section 2 |
| Immediate word repeats | 0.12% | 0.84–0.94% | **against** |
| Hapax share of types; ten commonest words | 51.9%; 13.6% | about 69%; 14.5–15.7% | mixed |

- The conjunction ו and Voynich qo- [own computation]: both mark about a sixth of words (16.7%; 17.3% in Currier B); both are almost absent where bare names are expected (qo- begins 0.8% of ZL label tokens); stripping leaves an attested word in 88.0% of ו tokens and 92–94% of qo- tokens in Currier B (82–84% in A). But ו-words avoid each other (8.8% after another ו-word against a base of 16.7%; 4.4% in Leviticus; 20.0% only in the lists of 1 Chronicles), while qo-words attract (21.1% against 17.3%). Longest runs: ten in the Bible (39 runs of six or more), six in Voynich B. **Strength: suggestive at best.** **Undercut:** the frequency match fails in Currier A; q is followed by o 98% of the time, so the unit is two glyphs.

### Inferences
- Tests worth specifying in advance: word-final entropy and top-six share; doubled-unit rate under each alphabet; share and placement of one-unit words (numerals should cluster before words for "days", "drams"); whether a single initial element behaves like ו (rare in labels and after itself in prose, common in lists).
- Biblical Hebrew is a poor control for a fifteenth-century medical text. Medieval prose uses שֶׁ־ far more, writes more vowels with ו and י, and abbreviates heavily.

### Gaps
- No published word-length distribution or word-final statistics for unpointed medieval Hebrew were found; no medieval Hebrew medical corpus was measured here.
- Abbreviation rates are for rabbinic legal prose, mostly printed; the rate in medical manuscripts is unknown.

---

## 4. Precedents before 1500 for Hebrew in another or an invented script, or written left to right

### Takeaway
Jews did write Hebrew in another people's script (Karaites, in Arabic letters) and kept alphabets of invented signs, but I found no medieval Jewish scribe writing Hebrew left to right. The only Hebrew text written left to right in mixed and cryptic letters is ancient (Qumran 4Q186), and medieval Hebrew in Latin letters comes from Christian hands.

### Cited Findings
- **Karaite Bibles in Arabic script.** Mostly tenth and eleventh centuries, Palestine and Egypt; one colophon gives Ramla, 395 AH (1004–1005). They transcribe the reading tradition, were private copies, and stopped after the Crusader conquest; other Karaite Hebrew texts stayed in Hebrew script. **Strength: moderate** as proof that Jews could detach Hebrew from its script. **Undercut:** a known script, no secrecy, four centuries early, Near East. — [Khan 2020](https://brill.com/view/journals/ihiw/8/2-3/article-p233_4.xml) · [Genizah Fragments](https://genizahfragments.lib.cam.ac.uk/2021/07/22/throwback-thursday-uncovering-the-karaites/)
- **Invented alphabets in Jewish magical manuscripts.** Medieval "alphabets of angels" give each sign a Hebrew equivalent; New York Public Library Heb. 190 (1460s, from the lands of Islam) copies many in a row; in Europe, Nehemiah ben Shlomo of Erfurt (thirteenth century) wrote a commentary on the signs. Bohak notes they "seem to have been of no use whatsoever in deciphering the actual charaktêres" beside them. **Strength: moderate** for the idea of a private Jewish script near the Voynich date; **weak** for long prose. — [Bohak 2011](https://www.academia.edu/37186551/Gideon_Bohak_The_Charakt%C3%AAres_in_Ancient_and_Medieval_Jewish_Magic_Acta_Classica_Universitatis_Scientiarum_Debreceniensis_vol_47_2011_25_44)
- **Qumran 4Q186** (first century BCE to first century CE): a Hebrew zodiacal physiognomy "written from left to right" in square, palaeo-Hebrew, Greek and Cryptic A letters, mostly without final forms; "no other known examples of Jewish texts written entirely in reversed order and in mixed scripts". Geller explains the direction as copying an Akkadian text in Greek letters. **Strength: weak** (unknown in the Middle Ages), though the subject, astrology and the body, is apt. — [Popović 2006](https://pure.rug.nl/ws/portalfiles/portal/2844605/00d_intro.pdf) · [Popović 2019](https://pure.rug.nl/ws/portalfiles/portal/231387310/Scripts_and_Scribal_Practice.pdf) · [Geller 2024](https://doi.org/10.33137/aestimatio.v4.42936)
- **Qumran cryptic scripts**: eight or nine scrolls in Cryptic A, a one-to-one substitution for Hebrew whose contents are not secret; Cryptic B was read in 2025 as the same kind of system. — [Ben-Dov](https://cris.tau.ac.il/en/publications/the-scope-and-purpose-of-encrypted-writing-at-qumran/) · [Oliveiro 2025](https://pure.rug.nl/ws/portalfiles/portal/1536541346/dsd-article-p159_4.pdf)
- **Hebrew in Latin letters, left to right.** Lord's Prayer in Hebrew in a sacramentary of about 870 from Essen; the translator "could have been a Jew, a Christian, or an apostate". A Latin manuscript of the first half of the fifteenth century in Prague (Metropolitan Chapter H XIV) notates the Jewish taḥanun prayer with the Hebrew in Latin letters, probably taken down by a Christian from a Jewish singer. **Strength: weak** (Christian use). — [Berkowitz 2020](https://beyond-the-elite.huji.ac.il/sites/default/files/beyond-the-elite/files/hebrew_translation_of_the_carolingian_lords_prayer_a_case_study_in_using_linguistics_to_understand_history.pdf) · [Stellmacher](https://music.phil.muni.cz/media/3177108/stellmacher-abstrakt.pdf)
- **Thirteenth-century English Hebrew–Latin psalters**: Hebrew still runs right to left even where the book opens "in the Latin manner"; BnF hébreu 113 was used by a Jewish master teaching Christians. — [Kidd](http://500yearsoftreasures.blogspot.com/) · [Dahan](https://doi.org/10.2143/rej.158.1.519306)
- **Jewish use of Latin script was rare.** "Only on rare occasions did Jews write Latin or Romance using the Latin script"; "Latin literacy being extremely limited in Jewish milieu because of practical and symbolic reasons"; Judeo-Italian in Latin letters appears from the sixteenth century. Some physicians did learn Latin. — [Baum](https://turia.uv.es/index.php/MCLM/en/article/download/29869/33779/124821) · [Minervini](https://www.iris.unina.it/retrieve/handle/11588/873358/470873/2021_Judeo-Romance%20in%20Italy%20and%20France.pdf) · [Iancu-Agou](https://doi.org/10.1163/9789004252868_009)

### Inferences
- A Jewish scribe writing left to right in an invented script would be without known medieval parallel. The hypothesis has to carry that cost, or posit a convert or a Christian Hebraist, or a script designed to look Latin.
- Arabic script runs right to left, so the Karaite case is not a precedent for direction.

### Gaps
- Scribal ciphers in Hebrew colophons were not searched systematically (Beit-Arié's SfarData would be the source).
- Lead that failed: I found no Jewish text of 1200–1500 in mirror or reversed writing.

---

## 5. Would a Judeo-language text in an invented script look like Hebrew?

### Takeaway
Probably not. Judeo-Italian, Judeo-Occitan and Old Yiddish write most vowels with א, ו, י (and ע in Yiddish), so their word shapes follow the Romance or German original, and Romance word shapes, with or without vowels, are far from the Voynich pattern.

### Cited Findings
- Judeo-Italian texts in Hebrew letters run from the eleventh to the sixteenth century, mainly Bible and prayer-book translations in a central-southern koine; a prayer book sample writes every vowel with points and with ו, י, א, ה. — [Ryzhik](https://www.degruyterbrill.com/document/doi/10.1515/9783110302271-009/html) · [Jewish Languages FAQ](https://www.jewishlanguages.org/about)
- Judeo-Occitan: glosses, medico-botanical glossaries (thirteenth to fifteenth centuries), two Esther poems, a fifteenth-century prayer book, an account book of 1374. Scribes "often omitted the punctuation", leaving e/i, o/u, p/f, b/v ambiguous. — [Minervini](https://www.iris.unina.it/retrieve/handle/11588/873358/470873/2021_Judeo-Romance%20in%20Italy%20and%20France.pdf) · [Jochnowitz](https://jochnowitz.net/Essays/George-Jochnowitz-Judeo-Provencal.pdf)
- Catalan, Castilian, Aragonese and Portuguese medical texts were copied in Hebrew script, mostly in the fifteenth century. — [Baum](https://turia.uv.es/index.php/MCLM/en/article/download/29869/33779/124821)
- Old Yiddish (1250–1500): dated texts from 1272 and the Cambridge codex of 1382; vowels partly omitted "following the Hebrew tradition of defective spelling", partly written with ו, י, א and the Yiddish innovation ע for /e/; Hebrew words keep Hebrew spelling. — [Kahn, Yampolskaya and Szendrői](https://homepage.univie.ac.at/kriszta.eszter.szendroei/assets/files/YWS-REVISIONFINAL.pdf)
- A Latin–German drug glossary in Hebrew letters of about 1500 (Leiden Or. 4732/1; 381 and 193 entries) leaves most German terms unvowelled. — [Bos and Fischer](https://www.academia.edu/45300305/A_Glimpse_into_Medical_Practice_among_Jews_around_1500_Latin_German_Pharmaceutical_Glossaries_in_Hebrew_Characters_Extant_in_Ms_Leiden_Universiteitsbibliotheek_Cod_Or_4732_1_SCAL_15_fols_1a_17b)
- Lindemann and Bowern class Yiddish with the Hebrew-script abjads, which "have a somewhat higher h2 on average" than alphabets. — [section 4.4](https://arxiv.org/html/2010.14697v2)
- Hauer and Kondrak's letter-frequency method (their least reliable) put Mozarabic 3rd, Italian 8th and Ladino 10th; their pattern method put devowelled Italian at 0.176. — [paper 5.2, 5.4](https://aclanthology.org/Q16-1006.pdf)
- [own computation, section 2 recipe]: against Voynich B, Italian 0.20–0.21 (rank about 215 of 313), Occitan 0.16, Catalan 0.17–0.18, Latin 0.17–0.19; devowelled Italian 0.21, Catalan 0.16, Latin 0.14, German 0.12; Hebrew 0.021. — [NLTK UDHR](https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/corpora/udhr.zip)

### Inferences
- If the author wrote a Judeo-Romance vernacular, claim 1 ("Hebrew") would be false in the linguistic sense, and Hauer and Kondrak's statistic would not support it either.
- A mixed text (Hebrew frame, vernacular plant and drug names) is what the herbals in section 6 actually show; its statistics would be a mixture.

### Gaps
- NLTK's UDHR has no Yiddish or Ladino file, and no machine-readable Judeo-Italian or Judeo-Occitan text of 1300–1500 was located. Strength of this section: indicative only.

---

## 6. Medieval Hebrew herbals and plant-name lists: how are plant names written?

### Takeaway
In every Hebrew herbal and glossary checked, plant names are overwhelmingly Latin, Italian, Occitan or Arabic words spelled in Hebrew letters, and Hebrew botanical vocabulary was admittedly lacking. In the one illustrated Hebrew herbal each name heads its entry once and the text then says "this herb". That supports the mechanism of claim 3, but Voynich labels do not show the statistical signature such names have.

### Cited Findings
- **Paris, BnF, hébreu 1199, verified.** Catalogue: "Liber Plantis [hébreu]", "ca 1500", paper, 74 leaves, 200 × 150 mm, "Ecriture de type italien du Nord", digitised with the National Library of Israel (Ktiv). Ff. 1–66v are plates; "Une partie des dessins est pourvue de légendes en latin mêlé d'italien"; some plates are marked "[pas de nom de plante en hébreu]". — [BnF catalogue](https://archivesetmanuscrits.bnf.fr/ark:/12148/cc8082r) · digitisation, as cited in the repository and not re-fetched: [Gallica](https://gallica.bnf.fr/ark:/12148/btv1b10545274f)
- Gottlieb dates it to the end of the fifteenth century, northern Italy, within the "Alchemical Herbals"; 72 of the 98 plants are illustrated; each picture is captioned "in Hebrew and Latin or Italian in Hebrew transliteration", sometimes also in Latin letters. — [Gottlieb, abstract](https://doi.org/10.1017/9781009389792.007) · [volume introduction](https://www.ncbi.nlm.nih.gov/books/NBK606146/)
- The names in the catalogue are transliterated vernacular: salsifriqa, luminellas, squdari'ya (herba scudaria), artwtyqah mwntaryah (herba artetica montaria), sypwly marys (cipola maritima), palma qryst. — [BnF catalogue](https://archivesetmanuscrits.bnf.fr/ark:/12148/cc8082r)
- **Each name is used once.** In the transcribed entries of f. 67v the heading (אנטולא מינור, בורטינם, טורוגס, ניגראס, סטלאריאה, ביטוניקא ...) is followed by a recipe that never repeats it and says מזה העשב, "of this herb". — [BnF catalogue](https://archivesetmanuscrits.bnf.fr/ark:/12148/cc8082r)
- [own count from that transcription]: 13 name-words in ten headings average 6.2 letters, against 3.9 for biblical and about 4.5 for modern Hebrew prose; eight of the 13 end in א or ס, letters that end few Hebrew words (the Bible's commonest finals are ם, ה, י, ו, ת). — [BnF catalogue](https://archivesetmanuscrits.bnf.fr/ark:/12148/cc8082r) · [Hebrew Bible data](https://github.com/openscriptures/morphhb)
- **The alchemical herbal family**: a fixed list of 98 plants in the same non-alphabetical order; "unfamiliar names ... derived from Italian folk tradition"; seven manuscripts in the direct tradition and seventeen indirect, all northern Italian where localised; hébreu 1199 is "s. 15 late". — [Neal, after Segre Rutz](http://philipneal.net/voynichsources/alchemical/)
- **A Latin member with Hebrew plant names**: BnF lat. 17844, northern Italy, catalogued 1440–1460, digitised. Ponzi describes it as having "Hebraic annotations"; Zandbergen: "one entirely in Hebrew and one with Hebrew herb names". Gottlieb says Jews "were also involved in another Latin manuscript within this tradition" (probably this one; not confirmed). **Strength: moderate** that Jews used this herbal family within a generation of the Voynich parchment. **Undercut:** the annotations are undated. — [Biblissima](https://portail.biblissima.fr/ark:/43093/mdata37817f62b5b9ee54beb358ce5d13e711a266042e) · [Gallica](https://gallica.bnf.fr/ark:/12148/btv1b10032359h) · [Ponzi](https://www.voynich.ninja/thread-485.html) · [Zandbergen, comment 22](https://ciphermysteries.com/2019/06/16/links-to-scans-of-alchemical-herbals)
- **Shem Tov ben Isaac of Tortosa, Sefer ha-Shimmush, book 29** (Marseille, begun 1254). List 1 has over 700 entries: a Hebrew or Aramaic lemma, an Arabic synonym, and "in about seventy percent of the entries" an Old Occitan and/or Latin term, all in Hebrew letters. The editors: "a Hebrew medico-botanical terminology had not yet been established". List 2 is ordered by the Occitan or Latin term. — [Bos, Hussein, Mensching and Savelsberg, introduction](https://www.academia.edu/4782461/Medical_Synonym_Lists_from_Medieval_Provence_Shem_Tov_Ben_Isaac_of_Tortosa_Sefer_ha_Shimmush_Book_29_Part_1_Edition_and_Commentary_of_List_1_Hebrew_Arabic_Romance_Latin_In_cooperation_with_Martina_Hussein_Guido_Mensching_and_Frank_Savelsberg_Leiden_2011) · [Brill](https://brill.com/display/title/13749) · [review](https://scholarworks.iu.edu/journals/index.php/tmr/article/view/17463)
- Romance and Latin terms in these lists are usually unvowelled, which is why they are hard to read: a term transliterated *pyr' pwg* is Occitan *peira fog*, flint. The same article places the translation in Montpellier, 1254–1261, against Marseille in the 2011 edition's review. — [Bos, Ferre and Mensching](https://dialnet.unirioja.es/descarga/articulo/3731206.pdf)
- Shem Tov's Sefer Almansur: about 250 drugs under Arabic names in Hebrew letters with Occitan equivalents. — [Bos, Mensching and Zwink](https://doi.org/10.1163/9789004352032)
- **Macer Floridus in Hebrew**: a fragment (five chapters) in Berlin 241, copied by Solomon ben Elia in May 1414, with Occitan glosses such as *estuba* and *ortiga* inside the Hebrew; perhaps translated 1197–1199. — [Bos and Mensching 2000](https://www.academia.edu/10518311/Macer_Floridus_A_Middle_Hebrew_Fragment_with_Romance_Elements)
- **Circa instans in Hebrew**: Solomon ben Moses of Melgueil (about 1250) kept the Latin title as סירקא אצטנץ; an anonymous reworking, Sefer ha-Ezer, re-sorts 279–281 articles by the Hebrew alphabet; one copy was written in Italy in 1414 by Solomon ben Elia. — [Steinschneider, § 512](https://sammlungen.ub.uni-frankfurt.de/freimann/content/pagetext/7801444) · [Jewish Encyclopedia](https://www.jewishencyclopedia.com/articles/13883)
- **Dioscorides**: "no Hebrew translation is known", only quotations and a short list of substitute drugs. — [Jewish Encyclopedia](https://jewishencyclopedia.com/articles/5214-dioscorides-pedacius)
- Other glossaries: Vatican ebr. 356, 361, 365, 417 (Arabic–Romance, Iberia and Italy); Oxford Opp. 688 f. 117b (Latin and Italo-Romance in Hebrew letters, fifteenth-century Italy). — [Bos and Mensching 2015](https://kups.ub.uni-koeln.de/41708) · [Bos, Hajek, Kogman-Appel and Mensching 2019](https://doi.org/10.2979/aleph.19.2.0169)

**What the Voynich labels show [own computation, ZL3b]**
- Label tokens average 4.92 units and paragraph tokens 4.45, but label types (5.42) are not longer than paragraph types (5.63).
- Final units are nearly the same: y 40.2% of labels and 40.7% of paragraph words; then r, l, n, s, m in both.
- 47% of label tokens contain a repeated unit against 25% of paragraph tokens; qo- begins 0.8% against 15.0%.

### Inferences
- **For claim 3, strength moderate:** the attested Jewish practice gives a concrete reason why a plant name could occur once and look unlike the prose. A reader could not look such a word up in a Hebrew dictionary.
- **Against, strength moderate:** real transliterated names are longer than the surrounding Hebrew and end differently; Voynich labels are built like the rest of the text. Either the labels are not foreign names, or the writing system erases the difference. Zodiac labels are as unique as plant labels (knowledge-base 04), where the plant-name explanation does not apply.
- Many captions in this family begin with a class word (*herba* scudaria, *herba* rigogola). A shared opening element on labels (ok-, ot-) is not by itself odd for names.

### Gaps
- Gottlieb's chapter and Segre Rutz's book were not read in full; the content of the Hebrew notes in lat. 17844 is unknown to me.
- No complete machine-readable transcription of hébreu 1199 exists that I could find; the catalogue gives captions for ff. 4v–30r and text for ff. 67v–68r only.

---

## 7. Has anyone compared Voynich label uniqueness with a real herbal's labels or headwords?

### Takeaway
No. The published comparisons set Voynich labels against Voynich running text or against the running text of known books, never against the caption or headword list of a real herbal.

### Cited Findings
- Zandbergen (page extended September 2026): hapax 80% for 299 zodiac labels and 89% for 234 pharma labels, against 42–70% for equal samples of Voynich text. For 299-word chunks of known texts: a Latin alchemical herbal 36%, Dante 48%, a Middle Dutch romance 46%, Pliny 67%. The alchemical herbal's recipe prose is more repetitive than any Voynich section. These are running text, not labels. — [voynich.nu, labels](https://www.voynich.nu/extra/labels.html)
- Forum observation (2016): on f88r 38% and on f88v 50% of labels are unique, and many plant labels never occur in the herbal section, used as an argument against their being plant names. — [voynich.ninja thread 543](https://www.voynich.ninja/thread-543.html)
- Averyanov (October 2026): share of distinct forms 0.77–0.80 among zodiac labels against 0.20 in running text; reads them as abbreviated names; no external comparison. — [voynich.site](https://voynich.site/en/findings/labels-as-sigla/)
- Baseline implied by the genre: the alchemical herbals name 98 plants once each in a fixed order, and Shem Tov's list has over 700 lemmas once each, so near-total uniqueness is normal for a name list. — [Neal](http://philipneal.net/voynichsources/alchemical/) · [Brill](https://brill.com/display/title/13749)

### Inferences
- High uniqueness of labels is what any list of names produces and does not discriminate between hypotheses. The discriminating question is whether a caption recurs in its own entry, which the repository has already tested with negative results.
- A usable external baseline could be built from the 98-name list (Ponzi's forum transcription or Segre Rutz's edition) and the hébreu 1199 captions: rate of repeated name-words, share of names recurring in entry text, name length against prose length.

### Gaps
- No such baseline has been published; Ponzi's and Gheuens's blogs were searched only through Exa and may hold unindexed posts.
