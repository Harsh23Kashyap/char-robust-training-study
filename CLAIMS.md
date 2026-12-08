# Claims

Every sentence and number that may appear on the site or in the email. Evidence paths are relative to the package root. C8 quotes the paper (arXiv 2002.09579v4, Table 5, page 8); no evidence label covers a quoted figure, so it carries the label for authored text and is not a local result.

- C1 (actual local execution): The primary result is inconclusive: the sealed run stopped at its opening gate, so the 1,448-sentence test cohort was never scored and exact worst-case training was never run.
  Evidence: results/extension-run.json#/primary_result, results/extension/dev-gate.json#/passed, PROTOCOL.md. Display values: 1,448.
- C2 (actual local execution): On 300 development sentences, Normal training scored 169 of 300 clean (56.3 percent) and 69 of 300 exhaustive (23.0 percent).
  Evidence: results/extension-validation.json#/recomputed/dev_counts/normal, results/extension/dev-gate.json#/accuracy/normal. Display values: 300, 169, 56.3, 69, 23.0.
- C3 (actual local execution): A3T(search) scored 155 of 300 clean and 155 of 300 exhaustive (51.7 percent each).
  Evidence: results/extension-validation.json#/recomputed/dev_counts/a3t_search, results/extension/dev-gate.json#/accuracy/a3t_search. Display values: 155, 300, 51.7.
- C4 (separately implemented local validation): A3T(search) predicted the positive class for 300 of 300 development sentences, so its exhaustive accuracy reflects a constant classifier.
  Evidence: results/extension-validation.json#/recomputed/a3t_search_clean_equals_positive_label. Display values: 300.
- C5 (actual local execution): The gate required A3T(search) clean accuracy of at least 60 percent and an exhaustive gap of at least 10 points; the gap was 28.7 points and clean accuracy was 51.7 percent.
  Evidence: results/extension-run.json#/dev_gate, results/extension-validation.json#/recomputed/dev_exhaustive_gap_points. Display values: 60, 10, 28.7, 51.7.
- C6 (locally frozen): The models were trained on 4,000 of 67,349 GLUE SST-2 training sentences for 6 epochs and scored on the first 300 of 872 validation sentences, 155 of them positive.
  Evidence: PROTOCOL.md, results/extension-validation.json#/recomputed/dev_positive_labels. Display values: 4,000, 67,349, 6, 300, 872, 155.
- C7 (actual local execution): An earlier baseline with 3 epochs and the curriculum weight rising to 1.0 collapsed the same way: A3T(search) 155 of 300 clean and exhaustive, Normal 165 of 300 clean and 70 of 300 exhaustive.
  Evidence: results/baseline/summary.json, BASELINE_FIDELITY.md. Display values: 3, 1.0, 155, 300, 165, 70.
- C8 (authored diagnostic): The paper's Table 5 reports Normal at 77.0 percent clean and 23.0 percent exhaustive, and A3T(search) at 70.2 percent clean and 48.7 percent exhaustive.
  Evidence: BASELINE_FIDELITY.md, SOURCES.md. Display values: 5, 77.0, 23.0, 70.2, 48.7.
- C9 (separately implemented local validation): A separate validator recomputed every count from raw outputs: 28 of 28 checks pass and 6 of 6 planted corruptions are rejected.
  Evidence: results/extension-validation.json#/checks, results/extension-validation.json#/corruption_tests. Display values: 28, 6.
- C10 (clean rerun): A clean rerun gave identical outcomes on 300 of 300 rows for both methods and the same gate decision.
  Evidence: results/rerun.json#/matched, results/rerun.json#/rerun. Display values: 300.
- C11 (actual local execution): The exact exhaustive computation agrees with brute-force enumeration on 36 of 36 short sentences.
  Evidence: tests/test_a3t_char.py. Display values: 36.
- C12 (authored diagnostic): Our setup differs from the paper's: about 6 percent of the training data, fixed epochs with no early stopping, a PyTorch reimplementation and a looser substitution hull.
  Evidence: BASELINE_FIDELITY.md, PROTOCOL.md. Display values: 6.
