# Exposure ledger

Every look at data that could inform the design, in order.

- 2026-12-06: tests read the first 12 test-file sentences of 40 characters or fewer (36 checks across 3 seeds) through random-weight models only. No trained model has seen or been scored on the test file; no test-file accuracy has been computed.
- 2026-12-06: timing check computed losses on the first 32 GLUE training sentences and exhaustive evaluation of an untrained model on the first 300 GLUE validation sentences (development slice). Values were not used.
- 2026-12-06: baseline attempt 1 trained Normal on 8,000 training sentences; stopped before any accuracy was computed (results/baseline-attempt1-aborted/).
- 2026-12-06: baseline attempt 2 (results/baseline/) scores Normal and A3T(search), seed 0, on the 300-sentence development slice. These numbers inform the cohort size in PROTOCOL.md. The development slice is disjoint from the evaluation cohort (GLUE validation set against the artifact's test file).
