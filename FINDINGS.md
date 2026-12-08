# Findings

Question: on character-level SST2 with the perturbation space {(TSwapPair,1),(TSubAdj,1)} from Zhang, Albarghouthi and D'Antoni (ICML 2020, arXiv 2002.09579), does training on the exact worst case of the space change exhaustive and clean accuracy compared with A3T(search)?

## Primary result

Inconclusive. No test numbers exist. The sealed run stopped at its opening gate on the development slice, as PROTOCOL.md requires, so the 1,448-sentence test cohort (drawn from 1,821 test sentences) was never scored and the exact worst-case method (exact_search) was never trained. Label: actual local execution, stopped at the gate.

## Control beside it

Opening gate, seed 0, first 300 of 872 GLUE SST-2 validation sentences (155 of 300 positive), PyTorch reimplementation trained on 4,000 of 67,349 training sentences for 6 epochs:

- Normal training: clean 169 of 300 (56.3 percent), exhaustive 69 of 300 (23.0 percent).
- A3T(search), the control: clean 155 of 300 (51.7 percent), exhaustive 155 of 300 (51.7 percent).

The gate needed A3T(search) clean accuracy of at least 60 percent and an exhaustive gap over Normal of at least 10 points. The gap was 28.7 points and passed. Clean accuracy was 51.7 percent and failed.

## What failed

A3T(search) predicts the positive class for 300 of 300 development sentences. A constant classifier cannot be flipped by any perturbation, so its exhaustive accuracy equals its clean accuracy and says nothing about robustness. The same collapse happened in the earlier baseline (3 epochs, curriculum weight rising to 1.0: clean 155 of 300, exhaustive 155 of 300). Capping the weight at 0.5 and doubling the epochs did not prevent it.

For reference, the paper's Table 5 reports Normal at 77.0 percent clean and 23.0 percent exhaustive, and A3T(search) at 70.2 percent clean and 48.7 percent exhaustive. Our runs do not test that result. They differ in setup: about 6 percent of the training data, a fixed epoch count with no early stopping, a separate PyTorch implementation, and a TSubAdj interval hull that covers a substitution at every position at once, where the artifact's DiffAI domain was not read. The match of Normal exhaustive accuracy to the paper's 23.0 comes from a different test set and scale, so it is not evidence of reproduction.

## Checks on what did run

- A separate validator recomputed every count from the raw outputs without importing the training code: 28 of 28 checks pass, and 6 of 6 planted corruptions are rejected.
- A clean rerun of both methods gave identical outcomes on 300 of 300 rows for each method, and the same gate decision.
- The exact exhaustive computation agrees with brute-force enumeration on 36 of 36 short sentences.

## Limits

- One seed on 300 development sentences. A difference under about 4 points could not have been resolved even on the full planned cohort.
- The collapse may come from our reimplementation or scale rather than from A3T. This was not separated.
- HotFlip accuracy was never computed.

## Unrun

- exact_search training and every test-cohort evaluation: any new attempt is a new design and needs AMENDMENT-1.md and a new run directory, for example with a different curriculum schedule.
- Seeds 1 and 2, the mechanism gap, HotFlip, full-scale training, word-level and AG News experiments.
- A novelty search for later work on exact worst-case training of convolutional text models.
