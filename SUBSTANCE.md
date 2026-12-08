# Substance

## What an expert learns

In a 4,000-sentence PyTorch reimplementation of character-level A3T(search), the model predicted positive for 300 of 300 development sentences, so its 51.7 percent exhaustive accuracy measured a constant classifier and the planned comparison with exact worst-case training was stopped before any test sentence was scored.

## Strongest objection

The collapse is likely a property of this reimplementation (about 6 percent of the training data, fixed epochs, an interval hull looser than one substitution) rather than of A3T, so the study says little about the paper's method and nothing about exact worst-case training, which was never trained.

## Auditor verdict

Accept, as an honest inconclusive result at quick depth. All 12 of 12 claims trace to existing evidence (one pointer in C1 was broken and has been fixed to results/extension/dev-gate.json#/passed, which reads false). The study does not support any claim about exact worst-case training, and the site and FINDINGS.md say so. It is thin as research: the one measured fact is that this reimplementation of A3T(search) collapsed to the positive class on 300 of 300 development sentences.
