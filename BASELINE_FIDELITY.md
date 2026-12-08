# Baseline fidelity

Written 2026-12-06 before any baseline training was run.

## Reported

Table 5 of arXiv 2002.09579v4 (page 8), character-level SST2, perturbation space {(TSwapPair,1),(TSubAdj,1)}, test accuracy / HotFlip accuracy / exhaustive accuracy in percent:

- Normal training: 77.0 / 36.5 / 23.0
- A3T(search): 70.2 / 57.1 / 48.7

The authors release code (MIT) but no trained checkpoints, logs or prediction files, so a released-output replay is not possible. The baseline is the smallest run that can show the reported ordering.

## Ours

- Framework: PyTorch 2.5.1 on CPU, a separate implementation of the artifact's model (embedding 150, Conv1D 100 x 5, ReLU, average pooling 5, linear), not the TensorFlow 1.13 artifact.
- Training data: the first 4,000 of 67,349 GLUE SST-2 training sentences (the paper uses all of them). Lowered from 8,000 before any accuracy was computed: attempt 1 (results/baseline-attempt1-aborted/) was stopped during evaluation for speed and produced no accuracy; 3 epochs, batch 32, Adam lr 0.001, no early stopping (the paper uses early stopping with patience 5).
- A3T(search): the swap part is searched exhaustively for the worst case, the TSubAdj part is abstracted by an interval hull of each character with its QWERTY neighbours at every position at once. This hull is looser than a budget of one substitution; DiffAI's exact domain construction in the artifact was not read. The curriculum weight rises linearly from 0 to 1 over the first half of training (the paper also ramps it linearly; the exact schedule was not read).
- Development slice: the first 300 of 872 GLUE SST-2 validation sentences. The 1,821-sentence test file is not touched before the seal.
- Exhaustive accuracy is computed exactly with a window decomposition (checked against brute-force enumeration in tests/test_a3t_char.py, 36 of 36 short sentences agree across 3 seeds). HotFlip accuracy is not computed.
- One seed (0) per method for the baseline.
- TSubAdj follows the artifact's dataset/en.key: 25 lines, one adjacent key per lowercase letter (for example q to s, a to x), so each letter has exactly one substitute.

## Tolerance

Stated before running. Absolute accuracies are not expected to match the paper at this scale. The baseline counts as reproducing the paper's ordering if, on the 300-sentence development slice:

1. Normal clean accuracy is at least 65 percent (the paper reports 77.0 with about 17 times more data).
2. A3T(search) exhaustive accuracy exceeds Normal exhaustive accuracy by at least 10 points (the paper's gap is 25.7 points).
3. A3T(search) clean accuracy is no more than 12 points below Normal (the paper's drop is 6.8 points).

Missing condition 2 means the ordering is not reproduced at this scale; then the training scale is raised once, recorded here, before the protocol is sealed.

## Verdict

Filled 2026-12-06 after attempt 2 (results/baseline/summary.json, log results/logs/baseline_dev.log, code hashes results/logs/baseline_code_sha256.txt). Development slice, 300 sentences, 155 of them positive.

- Normal: clean 165 of 300 (55.0 percent), exhaustive 70 of 300 (23.3 percent). Training 259 s, evaluation 41 s.
- A3T(search): clean 155 of 300 (51.7 percent), exhaustive 155 of 300 (51.7 percent). Training 880 s, evaluation 31 s.

Verdict: outside tolerance; the ordering is not reproduced in a meaningful way.

- Condition 1 fails: Normal clean accuracy is 55.0 percent, below the 65 percent floor. Normal training loss was still falling at epoch 3 (0.698, 0.649, 0.578), so the model is undertrained at 4,000 sentences and 3 epochs.
- Condition 2 passes on the numbers (51.7 against 23.3, a 28.3-point gap) but the A3T(search) model has collapsed: its clean and exhaustive counts are both 155, which equals the number of positive sentences, so it predicts the positive class for every input and is trivially robust. This is not the paper's effect.
- Condition 3 passes on the numbers (3.3-point drop) for the same trivial reason.

Decision, made before the seal and recorded in PROTOCOL.md: the curriculum weight on the worst-case term is capped at 0.5 instead of 1.0 (with weight 1.0 the clean term vanishes for the second half of training), training runs 6 epochs instead of 3, and the sealed run starts with a development-slice gate that stops the run as inconclusive unless A3T(search) has clean accuracy of at least 60 percent and exhaustive accuracy at least 10 points above Normal. The revised design was not run in this stage; a rerun of this baseline at the revised settings is listed as unrun.
