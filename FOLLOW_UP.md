# Robustness diagnostic and proposed follow-up

The diagnostic directly recounts the saved 300 development rows. It does not retrain, evaluate the sealed test cohort, establish novelty, or contradict the paper. Binary clean predictions are reconstructed from gold labels and correctness bits. The model predicts positive on 300/300; its 155/300 exhaustive count equals the positive-label count. The Normal arm has 192 positive and 108 negative predictions; merely predicting both classes does not establish robustness.

Sources reviewed 9 December 2026:
- Zhang, Albarghouthi and D’Antoni, ICML 2020, arXiv 2002.09579v4: https://arxiv.org/html/2002.09579v4 . The method combines concrete search and abstract reasoning over programmed transformations. Paper results remain distinct from this reduced-scale implementation.
- Official artifact README: https://github.com/ForeverZyh/A3T . The released implementation is the first reference for transformation semantics; no claim of a complete source-code audit is made here.
- Same authors, EMNLP 2021: https://aclanthology.org/2021.emnlp-main.82/ . Later work concerns certified robustness in LSTMs; it must be considered before making novelty claims about programmable-transformation certification. Its experiments were not rerun here.

Unrun proposal: first compare bound tightness and transformation-budget semantics on enumerable short inputs, then prospectively register matched training arms for the current hull, a source-faithful one-substitution bound and exact search. Freeze data, schedule, budget, seeds and class-specific gates before any new outputs. Diagnose collapse with prediction distribution, clean/exhaustive confusion matrices and bound width. Keep the original test cohort sealed until a new development gate passes. This may isolate a reimplementation issue; it is not yet an improvement to A3T.
