# A spelling predicts section labels and also exposes their confound

The literal EVA sequence `eo` occurs in **4.93%** of clean paragraph tokens on the 43 early herbal leaves in this sample (338/6,853), **25.06%** on the four later herbal leaves (204/814), and **25.18%** on the six pharmaceutical leaves (564/2,240). These are the Zandbergen–Landini counts with doubtful spaces split, restricted to Currier A and hand 1. In other words, the four late herbal leaves have almost exactly the pharmaceutical rate. Zandbergen’s related 2024 RF table explicitly grouped late herbal with predominantly pharmaceutical material in its high-eo category. The editions and grouping differ. [Original comparison](https://voynich.nu/extra/rz_lang.html) · [Leaf counts](section-spelling-leaves.csv)

Hold out an entire quire, fit on the other quires, and classify each leaf by the nearer training class. Using only the leaf’s eo rate correctly classifies 44/47 herbal and 6/6 pharmaceutical leaves in all three transcription/spacing versions. All three mistaken herbal leaves are late (87, 90 and 96). In quire O, which contains two leaves of each kind, this rule calls **all four pharmaceutical**. This is the most important qualification on its 96.8% pooled balanced accuracy.

| Representation in the original cosine classifier | ZL split | ZL joined | Takahashi |
|---|---:|---:|---:|
| All whole-word spellings | 79.1% | 79.1% | 79.1% |
| Remove every token containing eo | 78.0% | 69.7% | 78.0% |

Removing eo words leaves predictive spelling information. With ZL split, the reduced model gets 42/47 herbal and 4/6 pharmaceutical leaves right. Deleting an equal number of randomly chosen tokens per leaf in 199 draws gives a mean of 79.4% and an empirical central range of 69.7–87.5%. The ablation result falls inside that range for all three readings. In mixed quire O the two classes also interleave when ranked by the full and reduced vocabulary scores. Four leaves yield only six assignments of two pharmaceutical labels. This comparison offers little leverage for separating subject from place in the book.

The baseline uses the same reader, leaf aggregation, cosine centroids and training/test definitions as the original study. The scalar-only model uses each training class’s mean leaf rate, fitting it independently in every fold. It contains no vocabulary identities. All full-vocabulary predictions were verified against the archived classifier. [Protocol](../../research/protocols/section-spelling.md) · [Scores](section-spelling-scores.csv) · [Controls](section-spelling-controls.csv) · [Mixed-quire ranks](section-spelling-mixed-quire.csv) · [Original classifier](held-out-predictions.csv)
