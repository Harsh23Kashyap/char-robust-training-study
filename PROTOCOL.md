# Protocol: exact worst-case training against A3T(search) on character-level SST2

## Status at registration

UNRUN; locally frozen. Registered 2026-12-06 at quick depth. Nothing in this protocol has been run on the evaluation cohort. The development baseline at an earlier setting (BASELINE_FIDELITY.md) was outside tolerance; the design below was changed in response and has not been run.

## Question

On character-level SST2 with the perturbation space {(TSwapPair,1),(TSubAdj,1)} of Zhang, Albarghouthi, D'Antoni (ICML 2020), does training on the exact worst case of that space change exhaustive and clean accuracy relative to A3T(search), which searches the swaps and abstracts the substitutions with intervals?

## Hypothesis

The TSubAdj interval hull covers strings with a substitution at every position at once, far outside the budget-1 space that exhaustive accuracy measures. Exact worst-case training removes that excess, so it keeps exhaustive accuracy within 3 points of A3T(search) and raises clean accuracy. Directional prediction: exhaustive difference (exact_search minus a3t_search) above minus 3 points, clean difference above 0.

## Data

- Training: the first 4,000 of 67,349 sentences of GLUE SST-2 train.tsv (sha256 in FEASIBILITY.md).
- Vocabulary: every character in the full training file; unseen characters map to one unknown id. Strings truncated to 268 characters as in the artifact.
- TSubAdj: the artifact's dataset/en.key, one adjacent key per lowercase letter (25 letters).
- Development slice (used before the seal and by the run's opening gate): the first 300 of 872 GLUE SST-2 validation sentences.

## Evaluation cohort

Rule fixed now: 1,448 sentences drawn from the 1,821 labelled sentences of the artifact's dataset/sst2test.txt with `random.Random(263).sample(range(1821), 1448)`, kept in file order (scripts/train_eval.py, `cohort`). A seeded sample is used instead of a prefix so the rule does not depend on file order (labels alternate often in the file: 910 label changes across 1,821 lines). The development slice is disjoint from this cohort and no trained model has been scored on the test file (results/exposure-ledger.md).

Size: the smallest cohort whose expected 95 percent interval half-width on the paired exhaustive difference is at most 4 points. Using the development discordance of 181 of 300 (0.603, Normal against A3T(search), the only paired estimate available), n = 0.603 x (1.96 / 0.04)^2 = 1,448. A 3-point half-width would need 2,576 sentences and 2.5 points 3,709, both more than the 1,821 available.

## Methods

PyTorch reimplementation (src/a3t_char.py) of the artifact's character CNN: embedding 150, Conv1D 100 kernels of width 5, ReLU, average pooling 5, linear to 2 classes. Adam, learning rate 0.001, batch 32, 6 epochs, no early stopping. Curriculum weight lambda rises linearly from 0 to 0.5 over the first half of training and stays at 0.5; loss (1 - lambda) CE(x) + lambda worst-case loss.

- normal: cross-entropy only.
- a3t_search: worst-case loss is softplus of minus the lowest interval margin over x and every adjacent swap of x, with each character replaced by the interval hull of itself and its adjacent key.
- exact_search: worst-case loss is softplus of minus the exact minimum margin over every string in {(TSwapPair,1),(TSubAdj,1)}(x), computed by the window decomposition.

Seeds 0, 1, 2 per method, one model per (method, seed), trained by scripts/train_eval.py and orchestrated by scripts/run_extension.py.

Mechanism check: for each a3t_search model and each cohort sentence, the gap between the exact worst-case margin and the A3T interval bound (exact minus interval), averaged over sentences and seeds (`mechanism_mean_gap_a3t`). A gap near 0 would mean the abstraction is not loose on this space and the hypothesis has no mechanism.

## Control

A3T(search) with the same model, data, epochs, curriculum, seeds and evaluation, the paper's best method on this space. Normal training is a secondary reference to confirm the paper's ordering.

## Primary endpoint

Exhaustive accuracy on the cohort: the fraction of sentences for which every string in {(TSwapPair,1),(TSubAdj,1)}(x) is classified correctly (margin above 0), computed exactly. Primary contrast: exact_search minus a3t_search. Numerical target: difference above minus 3 points with the lower 95 percent bound above minus 3 points, and the clean-accuracy difference with lower bound above 0.

## Analysis plan

- Independent unit: the test sentence. Each sentence's outcome per method is averaged over the 3 seeds, then paired across methods; no further clustering.
- Method: mean paired difference with a normal-approximation 95 percent interval (scripts/run_extension.py, `paired`); discordant sentence counts are reported.
- Minimum detectable effect: with the development discordance rate 0.603 and 1,448 sentences, the expected half-width is 4.0 points, so differences smaller than about 4 points in either direction will not be resolved.
- Discordant-pair floor: at least 50 sentences whose seed-averaged outcomes differ between exact_search and a3t_search; below that the result is reported as inconclusive.
- Equivalence margin: 3 points for both exhaustive and clean accuracy. A tie needs both intervals inside plus or minus 3 points; at this cohort size that is reachable only if discordance is far lower than on the development slice.
- Verdicts (`analyse`): supported if exhaustive lower bound above minus 3 and clean lower bound above 0; refuted if exhaustive upper bound below minus 3; tie as above; otherwise inconclusive.
- Opening gate: the run first trains normal and a3t_search, seed 0, and scores them on the development slice. If A3T(search) clean accuracy is below 60 percent or its exhaustive accuracy is not at least 10 points above Normal, the run stops, the test cohort is not evaluated, and the verdict is inconclusive.

## Secondary measures

- Clean accuracy per method (also part of the target).
- a3t_search minus normal on exhaustive and clean accuracy (does the paper's ordering hold at this scale).
- Mechanism gap described under Methods.
- Training and evaluation seconds per run, from receipts.

## Costs

Measured 2026-12-06 on this laptop with other jobs running: A3T(search) training took 880 s for 4,000 sentences and 3 epochs, Normal 259 s, one exact_search batch about 12 s. Estimated for the sealed run: Normal about 9 minutes per seed, A3T(search) about 30 minutes per seed, exact_search up to 2.5 hours per seed; total about 9.5 hours including the gate. All through `python3 -m prt heavy`.

## Rerun tolerance

A clean rerun with the same seeds must give the same verdict, and each method's cohort exhaustive and clean accuracy within 2 points of the first run (CPU nondeterminism in PyTorch reductions can move individual margins near 0).

## Failure handling

- A failed (method, seed) run stops the orchestration; its receipt and progress file are kept; a fix is written as AMENDMENT-1.md and run in a new directory.
- The opening gate failing ends the run as inconclusive; no tuning on the test cohort follows.
- Runners check the seal (`prt.integrity.check_seal`) before starting and refuse to overwrite results/extension/.

## Validation scope

tests/test_a3t_char.py checks the decomposition against brute-force enumeration (36 of 36 short sentences), swap deltas against full forward passes, and the interval bound against concrete substitutions. tests/test_runner.py checks the seal refusal, the overwrite refusal, the verdict rules and the development gate. A separate validator from raw outputs has not been written.

## Unrun

- The sealed extension: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py`
- The development baseline at the revised settings (lambda cap 0.5, 6 epochs); it runs as the opening gate of the command above.
- HotFlip accuracy, the HotFlip and random-augmentation baselines, full-scale training, word-level and AG News experiments.
- A novelty search for later work on exact worst-case training of convolutional text models.
