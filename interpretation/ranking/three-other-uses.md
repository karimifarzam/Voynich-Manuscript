# Three other jobs the Voynich might have done

These possibilities ask what a reader could have done with the volume. Each explains some gatherings better than others. The [earlier ranking](README.md) compares explanations for the whole manuscript.

## A dealer’s guide to recognizing and grading goods

A merchant buying a dried root faces a problem a herbalist drawing the living plant can ignore. Which part arrives at market, how can it be identified after drying or cutting, and how does a buyer spot a substituted or inferior batch? The Voynich drawings of whole plants and the rows of detached plant parts and vessels could serve those complementary tasks. A useful period comparison is Francesco Balducci Pegolotti’s Florentine trading manual, compiled around 1340. In its chapter on recognizing merchandise he explains how to shake saffron over a board to reveal sand added to increase its weight. He describes grading safflower by the color and foam of a test liquid. [Pegolotti’s chapter on merchandise, p. 360](https://cdn.ymaws.com/sites/www.medievalacademy.org/resource/resmgr/maa_books_online/evans_0024_bkmrkdpdf.pdf#page=417) · [Safflower, p. 372](https://cdn.ymaws.com/sites/www.medievalacademy.org/resource/resmgr/maa_books_online/evans_0024_bkmrkdpdf.pdf#page=429) · [Saffron, p. 376](https://cdn.ymaws.com/sites/www.medievalacademy.org/resource/resmgr/maa_books_online/evans_0024_bkmrkdpdf.pdf#page=433)

For the Voynich, look for a recurrent pair of terms distinguishing independently identifiable grades or states of several commodities. A real test would learn the distinction on some samples and predict which term accompanies a new sample before revealing its label. Earlier [cross-folio fragment comparisons](../../text-analysis/patterns/plant/README.md) identify pairs worth trying but establish neither a commodity nor a grade. The crowded pools and astronomical wheels remain difficult to explain in a buyer’s guide.

## A workshop model book for learning to draw

The Göttingen Model Book (SUB Göttingen, 8° Cod. Ms. Uffenb. 51 Cim., about 1450) shows the same painted foliage in a succession of operations, then demonstrates it in another palette. A Bohemian model book of about 1410–20 in Vienna preserves individual studies on small boards. These books gave another maker forms to copy. If some Voynich pages served that purpose, a root could be exaggerated to teach or display its outline. People or plants could repeat because they were models. [Göttingen model book, manuscript and catalogue](https://gdz.sub.uni-goettingen.de/id/DE-611-HS-3572793) · [Folio-by-folio stages](https://diglib.hab.de/?catalog=Wolfinger&db=mss&id=goe-sub-uffenb-51&lang=en&list=ms) · [Vienna model book](https://www.khm.at/kunstwerke/sog-wiener-musterbuch-91010)

The useful evidence would be a copied irregularity, such as the same oddly placed rootlet or kink, repeated with a sequence of added lines or color. Looking for mirrored as well as same-direction copies allows tracing from the other side of an exemplar. Generic similarities are widespread in pictures of plants. The long writing-only passages pose a difficulty for a collection of models.

## A book of lots for consulting a question

In a south German book dated 1450, a verse beside a ram sends the reader to the king of England. Several pages later a heading naming that king appears above his picture and the answers. This gives meaning to emblems and separate text entries by showing the instruction that connects them. One could ask whether a reader of the Voynich selected a position on a wheel and followed it to a passage marked by a star. [BSB Cgm 312, f6v, ram and instruction](https://www.digitale-sammlungen.de/en/view/bsb00093677?page=16) · [F9v, king and answers](https://www.digitale-sammlungen.de/en/view/bsb00093677?page=22) · [Manuscript contents and date](https://kdih.badw.de/datenbank/handschrift/80/11/1)

One simple route can already be checked. Take the twelve star inscriptions f67r2.52–63 and look for their spelling at an entry opening in the final quire. We counted marked paragraph openings with a legible first word. None of the twelve matched in either the Takahashi edition (285 eligible openings) or the Zandbergen–Landini edition (273). The check allows a caption to occupy several opening words or to be joined into one. A route using positions or numbers makes a different prediction. Stars and editorial paragraph starts do not coincide consistently, so this does not exhaust possible destinations. A persuasive reading would recover one working route, then correctly predict a second from a different wheel. The extensive plant gatherings would still need an explanation. [Voynich source wheel](../../folios/reader/sections/astronomical.md#f67r2) · [Stars and paragraph starts](../../folios/baths-text/dimperio/README.md)

To reproduce the exploratory check, run this from the repository root with the two bundled transcriptions. IVTFF code T designates physical quire 20. Doubtful spaces are split using the shared reader. Each opening comparison stops at the end of its first line.

```python
from boundaries import ivtff

for edition in ("IT", "ZL"):
    captions, openings = [], []
    for page in ivtff.load(edition):
        for line in page.loci:
            words = tuple(t.text if t.clean else None for t in line.tokens)
            if page.name == "f67r2" and 52 <= line.number <= 63:
                assert words and None not in words
                captions.append(words)
            if (page.quire == "T" and line.kind in ("P0", "P1") and words
                    and words[0] and line.tokens[0].para_start):
                openings.append(words)
    hits = sum(any(start[:len(label)] == label or start[0] == "".join(label)
                   for start in openings) for label in captions)
    print(edition, len(captions), len(openings), hits)
```
