# What the zodiac order can recover

**The four-legged creature on f73r occupies the Scorpio position.** The wheel immediately before it centers on a two-pan balance. The next centers on a human crossbow bearer, a form explicitly captioned *Sagittarius* in a Lake Constance-region manuscript of 1425–1428. A separate Austrian manuscript puts Scorpio between those two signs. With those two pictures as anchors, and allowing consecutive panels either to repeat a sign or to advance one sign, Scorpio is the only possible middle identity. This explains why the zoologically puzzling creature belongs in that slot. It supplies no sounds or words for the creature, the accompanying star, or the surrounding labels. [Libra on f72v1](https://collections.library.yale.edu/catalog/2002046?child_oid=1006205) · [Creature on f73r](https://collections.library.yale.edu/catalog/2002046?child_oid=1006206) · [Archer on f73v](https://collections.library.yale.edu/catalog/2002046?child_oid=1006207) · [Captioned archer, St. Gallen, Cod. Sang. 827, p. 18](https://www.e-codices.ch/en/csg/0827/18)

**Verify an identification**

[All covered-emblem trials](results.csv) · [Code for reproducing the trials](check.py) · [Bologna Gemini and Lake Constance Sagittarius photographs](../../research/visual-sources/zodiac/README.md) · [The Hebrew month-length comparison](../../interpretation/sukkot/calendar.md)

## Independent source and traversal

The Morgan Library’s *De sphaera*, MS M.722, f. 18r, made in Austria about 1425, has a circular diagram with twelve named signs. The catalogue’s clockwise inventory begins with Gemini, Taurus, Aries and Pisces. Read around that same wheel in the opposite direction from Aries and the labels give **Aries → Taurus → Gemini → Cancer → Leo → Virgo → Libra → Scorpio → Sagittarius → Capricorn → Aquarius → Pisces → Aries**. The spelling varies, including *THAURUS* and *SCORPIUS*. Both the photograph and the catalogue were checked. The photograph supplies a European comparison of suitable date and the order used below. No direct copying between the manuscripts is needed for this comparison. [Morgan image and catalogue](https://ica.themorgan.org/manuscript/page/7/128487) · [Folio photograph](https://ica.themorgan.org/icaimages/7/m722.018r.jpg)

The test follows the current order of the Voynich zodiac panels. It takes the forward sign direction from the order of recognizable surviving emblems, including the two bulls before Gemini. It uses each center's customary identification as the comparison answer. It does not use the later month annotations or any transcribed text. The physical series is open at its ends. No edge joins Sagittarius back to Pisces. [Illustrated motifs and photographs](../motifs/README.md#zodiac-emblems) · [Panel and foldout register](../wheels/register.csv)

| Retained panels in traversal order | Central subjects |
|---|---|
| f70v2 → f70v1 → f71r | Pisces → Aries → Aries |
| f71v → f72r1 → f72r2 | Taurus → Taurus → Gemini |
| f72r3 → f72v3 → f72v2 | Cancer → Leo → Virgo |
| f72v1 → f73r → f73v | Libra → Scorpio → Sagittarius |

## Masking results

The script removes the target identity from the information available to the predictor. It enumerates the **entire historical set of twelve**, using only the immediately adjacent surviving anchors. The others need never be eliminated by guessing what was previously used. A repeated sign is allowed on any panel in the first test. A forward step may wrap from Pisces to Aries. An endpoint supplies only one anchor and is excluded from both scores. [Script](check.py) · [All 26 masks, candidates and anchors](results.csv)

| What is supplied about the hidden panels | Result | What follows |
|---|---|---|
| One panel is covered. A sign may repeat or advance one place. | **6 of 10 two-sided masks** have exactly one candidate, which agrees in all six cases. Gemini, Cancer, Leo, Virgo, Libra and Scorpio resolve. | Each of the four Aries/Taurus panels has two candidates. Their neighbors alone cannot reveal which half of a pair the covered panel contains. |
| The two sheep pictures are already recognized as one subject, and likewise the two bulls. An entire distinct group is covered, and the remaining groups advance one place. | **8 of 8 interior groups** resolve, including the full Aries and full Taurus groups. | This uses the extra information that the two halves depict the same sign. It does not independently discover the split convention. |
| Two adjacent panels are covered without being told they share one subject. Repeats and single steps are allowed. | The stretch between Pisces and Taurus permits **Pisces–Aries, Aries–Aries, Aries–Taurus**. Between Aries and Gemini it permits **Aries–Taurus, Taurus–Taurus, Taurus–Gemini**. | An Aries somewhere in the first pair and a Taurus somewhere in the second are forced. Their repetition is learned from the pictures. |
| A sign may repeat and **one intervening sign may be skipped** between the two anchors. | The single f73r mask now permits **Libra, Scorpio or Sagittarius**. | The unique Scorpio reading depends on a local sequence without omissions. Allowing an unmarked insertion with arbitrary content would loosen the constraint further. |
| The last two surviving pictures, f73r–v, are covered together. Only the preceding scales are visible. | Four paths survive, of which **Scorpio–Sagittarius** is one. If only f73v is masked and Scorpio is visible, either **Scorpio or Sagittarius** fits. | The last ring’s crossbow image supplies information that a two-sided sequence check cannot supply at the edge. |

**A photographic check.** The supplied PDF’s scan 130 leaves the f72r3 panel folded behind its neighbor. Between the Gemini couple and the long-tailed quadruped identified as Leo, the rule yields Cancer. The unfolded exposure shows two opposed clawed crustaceans. This verifies the inferred subject against a different view of surviving ink. We had already seen that exposure in compiling the atlas, so the exercise is retrospective. The Morgan manuscript depicts Cancer as a lobster-like crab, while its Scorpio is a conventional scorpion and its Sagittarius a centaur. Sequence correspondence survives those changes in how the signs are drawn. [Supplied exposure](https://collections.library.yale.edu/catalog/2002046?child_oid=1006203) · [Unfolded Cancer](https://voynich.nu/q11/f072r3_crd.jpg) · [Leo and Virgo](https://collections.library.yale.edu/catalog/2002046?child_oid=1006204) · [Morgan wheel](https://ica.themorgan.org/manuscript/page/7/128487)

**Scope.** These are logical consequences conditional on the historical order, chosen traversal, local continuity and the anchor identifications. They measure internal agreement, and the trials reuse neighboring images. A different reading order, an added independent picture or a missing internal panel would change the candidate sets. At the edges there is no second anchor. Capricorn and Aquarius are absent as surviving centers, and the test assigns neither one to an unseen side. There is physical evidence of a missing f74 after Sagittarius. Placing those two signs on its two sides additionally assumes a completed twelve-sign series, continued order, and a particular distribution of images across the lost leaf. [Q12 collation and the limits of reconstruction](../losses/README.md) · [Voynich quire 12](https://www.voynich.nu/q12/index.html)

Run from the repository root with Python 3 and its standard library. The script writes the checked-in CSV by default. To reproduce it in a comparison file, use:

```sh
python3 folios/zodiac-sequence/check.py --output /tmp/voynich-zodiac-sequence.csv
diff -u folios/zodiac-sequence/results.csv /tmp/voynich-zodiac-sequence.csv
```
