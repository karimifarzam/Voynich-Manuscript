# Where the number 24 actually occurs

Folio **68r2 has 24 star-label inscriptions**. It has **59 drawn stars**. In the bathing section, none of 19 complete illustrated faces and none of the 16 separately enumerated tubs or pools contains 24 people in D’Imperio’s published inventory. The measured correspondence on f68r2 is therefore quite precise: what occurs 24 times is a nearby inscription in an astronomical drawing. Whether those inscriptions name stars, and whether their number has any relationship to bridal ornaments, are separate questions. [Yale f68r foldout](https://collections.library.yale.edu/catalog/2002046?child_oid=1006196) · [D’Imperio, figure 13, printed p. 91](https://www.nsa.gov/portals/75/documents/about/cryptologic-heritage/historical-figures-publications/publications/misc/voynich_manuscript.pdf#page=93) · [Predefined counting units](design.md)

## The exact hit and the near hit on the same photograph

![Two views of the same field on f68r2. All 59 stars are marked on the right. Twenty-four circles indicate adjacent written groups and 35 squares indicate stars without one.](f68r2-59-stars.jpg)

The two faces above and below the field sit in their own inscribed circles. Around and between the faces, the **outer border has 23 stars**, 11 on the left and 12 on the right. None has a separate label. The interior has **36 stars**, of which 24 have a nearby group of writing and 12 do not. I marked every visible star on the supplied scan before checking Jorge Stolfi’s 1998 description. His count also gives 23 on the border and 36 within, and allows 24 or possibly 25 labeled sites. His collation notes an older split entry. Association of writing with a particular star is a visual judgment. [All 59 marked coordinates](f68r2-points.csv) · [Image totals](f68r2-image.csv) · [Stolfi’s 1998 description and collation](https://www.voynich.nu/q09/f068r2_tr.txt)

In both pinned transcriptions, f68r2.7–30 are 24 separate *star-label loci*. One, f68r2.25, is transcribed `odair.chol`, so there are **25 word slots** across those 24 places. On the same unfolded recto, f68r1 has 29 star-label loci, f68r2 has 24, and f68r3 has 11. One locus on f68r3 sits beside a cluster of seven stars. A label locus, a written word, and a star can therefore give three different counts even on one sheet. [All three panels in both transcriptions](f68r-labels.csv) · [Cluster and connector on f68r3](../../pleiades/text/README.md) · [Source PDF, scan 123](https://dn721207.ca.archive.org/0/items/TheVoynichManuscript/Voynich_Manuscript.pdf#page=123)

## The complete visual groups examined

| Fixed unit | Coverage | Counts, including closest to 24 |
| --- | --- | --- |
| Physical sides of quire 13, f75–84 | 10 numbered leaves, 20 sides | 19 carry the bathing-section imagery. F76r is a text face. |
| People per illustrated bathing face | All 19 faces, 230 figures | 4–33. Closest is 29 on f75v. |
| People per explicitly enumerated pool or tub | 16 enclosures across 9 faces, 155 depictions | 6–19. The lower pool on f75v has 19. D’Imperio distinguishes it from the 10 people above. |
| Figure-label positions per illustrated bathing face | All 19, both transcriptions | 0–20. All 20 on f75v form ten columns with two inscriptions apiece. |
| Figure positions per zodiac ring or short top row | 28 bands on 12 surviving panels | 4–20. The outer band on f72v1 has 20. |
| Figure positions per whole zodiac panel | All 12 surviving panels | Four panels have 15 each, Pisces has 29, and seven have 30 each. |

There are **no counts of 23, 24 or 25** in these last five series. The 16 basins are the subset whose occupants can be directly read from D’Imperio’s table. Scattered groups, rows without an identified pool, and the seven architectural windows of f78v are outside this basin count. The same people reappear in the face and pool totals and the same zodiac positions in the ring and panel totals. F74 is missing between the extant zodiac sequence and quire 13. The surviving zodiac pictures show ten different signs. These counts describe the surviving material and cannot recover a lost cycle. [All 20 bathing faces](bathing-faces.csv) · [Pool occupancies](bathing-pools.csv) · [All zodiac positions by band and panel](zodiac-figures.csv) · [Physical losses and evidence for f74](../../../folios/losses/README.md)

Counting a person once provides no count of their ornaments. A person may wear several, hold an object, or wear none. The earlier photographic screen of all 19 faces found no securely identifiable transfer of a garment, crown or jewel to one bride; it recorded the ambiguous gesture on f80r. The astronomical 24 would carry more weight for the bridal reading if an independently identified object, text, or corresponding order linked its stars to such a scene. [The 19-face screen](../../feminine/pools/README.md) · [Complete result summary](summary.csv)

## Reproduce

From the repository root run `python interpretation/bridal-ornaments/counts/count.py --output /tmp/voy-24`. The six generated CSVs tabulate D’Imperio’s figure-13 transcription, the pre-existing zodiac band roster, the pinned IVTFF sources and the manually marked f68r2 star centers. They do not rely on a translation. To draw the plate, run `python interpretation/bridal-ornaments/counts/plate.py --output /tmp/voy-24` with Pillow, Poppler’s `pdftoppm` and DejaVu Sans. The coordinates are pixels from the upper left of the 815 × 821 crop. It is extracted at (920,305) from supplied PDF page 123 rendered with `-scale-to 3100`. [Count script](count.py) · [Plate script](plate.py) · [D’Imperio source rows](../../../folios/baths-text/dimperio/figure-13.csv) · [Zodiac source rows](../../sefer-ha-razim/text/groups.csv)
