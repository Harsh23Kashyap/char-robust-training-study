# Gap

Paper: Zhang, Albarghouthi, D'Antoni, Robustness to Programmable String Transformations via Augmented Abstract Training, ICML 2020, arXiv 2002.09579v4.

## Demonstrated

- A3T trains against a perturbation space S split by hand into S_aug (enumerated or HotFlip-searched) and S_abs (interval abstraction through the first affine layer). Shown on AG News and SST2, word and character level.
- On character-level SST2 with {(TSwapPair,1),(TSubAdj,1)} (Table 5), exhaustive accuracy on the test set rises from 23.0 percent (Normal) to 48.7 percent (A3T(search)), while clean accuracy falls from 77.0 to 70.2.
- Assumptions: the first layer is affine (no RNNs), the split S_aug and S_abs is a hyperparameter set by hand (footnote 4), budgets are 1 because exhaustive enumeration grows quickly.

## Reproducible here

- The character model and both training regimes are small enough for a CPU laptop at reduced training scale (4,000 of 67,349 training sentences, 3 to 6 epochs; the 3-epoch development baseline did not reproduce the ordering, see BASELINE_FIDELITY.md). The test file and keyboard map are in the MIT artifact.
- Exhaustive accuracy can be computed exactly and cheaply for this architecture: the margin is a sum of per-window terms after ReLU, so edits with disjoint windows add. tests/test_a3t_char.py checks this against brute-force enumeration (36 of 36 sentences agree).
- Not reproducible here: the TensorFlow 1.13 artifact itself, HotFlip baselines, word-level and AG News experiments, full-scale training.

## Weakness

- The interval abstraction for TSubAdj in our implementation (and in any per-position box) admits a substitution at every position at once, a much larger set than the budget of 1 it stands for. Training against it may cost clean accuracy for robustness outside the stated space.
- For this architecture the abstraction is not needed to find the worst case: the window decomposition gives the exact worst case over the whole space {(TSwapPair,1),(TSubAdj,1)} at a cost comparable to the swap search alone. The paper does not compare against exact worst-case training over the full space, because enumeration was assumed too expensive.

## Prior work

- The paper itself compares augmentation only (random, HotFlip), abstraction only (47.0 exhaustive, 58.8 clean on this space, Section 5.2 text) and the two A3T variants. It does not train on the exact worst case of the full space.
- Huang et al. 2019 (verified robustness to symbol substitutions via interval bound propagation), whose character model A3T reuses, trains with interval bounds only.
- No search for later work was done at quick depth; a later paper may already do exact worst-case training for convolutional text models.

## Outcomes

- Useful: exact worst-case training reaches exhaustive accuracy within 3 points of A3T(search) or above it, with higher clean accuracy, on the same cohort. That would say the abstraction's looseness costs accuracy on this space.
- Tie: both differences inside the equivalence margins in PROTOCOL.md.
- Failure of the idea: exact worst-case training has lower exhaustive accuracy than A3T(search) beyond the margin, which would say the looser abstraction regularises in a way that helps.
- Inconclusive: the baseline ordering (A3T(search) above Normal on exhaustive accuracy) does not reproduce at this scale.
