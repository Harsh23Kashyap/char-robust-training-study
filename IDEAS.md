# Ideas

## Candidates

1. Exact worst-case training. Replace both halves of the A3T(search) objective with the exact worst case over {(TSwapPair,1),(TSubAdj,1)}, found by the window decomposition, and compare exhaustive and clean accuracy with A3T(search). Cheap here; tests whether the interval abstraction's looseness costs accuracy.
2. Reversed split. Abstract TSwapPair (box over the two swapped characters) and search TSubAdj, the opposite of Table 1. Tests whether the hand-chosen split matters on this space. Needs a swap abstraction we have not checked for soundness.
3. Budget-aware abstraction. Replace the all-positions interval hull for TSubAdj with a bound that allows one substitution (per-window maximum change, then the single worst window). Tests the same looseness question as candidate 1 while keeping an abstraction.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is Huang et al. 2019 (interval bound propagation for symbol substitutions, cited by A3T for the character model), which trains with interval bounds only and so does not test exact worst-case training. The A3T paper itself reports abstraction-only training (Section 5.2) but not exact worst-case training over the full space.

## Chosen hypothesis

Candidate 1. Mechanism: the TSubAdj interval hull in A3T(search) covers strings with many substitutions, outside the budget-1 space that exhaustive accuracy measures, so A3T(search) pays clean accuracy for robustness the metric never credits. Training on the exact worst case of the measured space removes that excess.

Prediction: exact worst-case training (method `exact_search`) has exhaustive accuracy no more than 3 points below A3T(search) and clean accuracy higher than A3T(search), on the sealed evaluation cohort.

Outcomes that can be told apart:
- Supported: exhaustive difference (exact_search minus a3t_search) above minus 3 points and clean difference above 0, both with the confidence bounds in PROTOCOL.md.
- Refuted (abstraction helps): exhaustive difference below minus 3 points with its upper bound below minus 3.
- Tie: both differences inside the equivalence margins.
- Mechanism check: the A3T(search) interval bound on the training objective should be far below the exact worst-case margin (mean gap in margin units, reported); if the two are close, the looseness mechanism cannot explain any difference.
