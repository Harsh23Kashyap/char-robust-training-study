# Exact worst-case training against A3T(search) on character-level SST-2

[Open the interactive study](https://harsh23kashyap.github.io/char-robust-training-study/)

An independent study of "Robustness to Programmable String Transformations via Augmented Abstract Training" by Yuhao Zhang, Aws Albarghouthi and Loris D'Antoni (ICML 2020, arXiv 2002.09579); not affiliated with or endorsed by its authors.

## Question

On character-level SST-2 with the perturbation space {(TSwapPair,1),(TSubAdj,1)}, does training on the exact worst case of the space change exhaustive and clean accuracy compared with A3T(search)?

## Finding

Inconclusive. No test numbers exist. The sealed run stopped at its opening gate on 300 development sentences, so the 1,448-sentence test cohort was never scored and exact worst-case training was never run.

At the gate (seed 0, first 300 of 872 GLUE SST-2 validation sentences, 155 of them positive):

- Normal training: clean 169 of 300 (56.3 percent), exhaustive 69 of 300 (23.0 percent).
- A3T(search), the control: clean 155 of 300 (51.7 percent), exhaustive 155 of 300 (51.7 percent).

A3T(search) predicted positive for 300 of 300 sentences, so its exhaustive accuracy measures a constant classifier. The gate needed at least 60 percent clean accuracy and failed.

## What was reproduced, extended and built

- Reproduced: nothing at the paper's scale. The baseline is a PyTorch reimplementation trained on 4,000 of 67,349 sentences; its verdict against the paper's Table 5 is outside tolerance (BASELINE_FIDELITY.md).
- Extended and measured: the sealed extension ran to its opening gate and stopped there, as PROTOCOL.md requires.
- Application: a static page where you pick a development sentence and compare how far each model's margin moves under its worst character slip, with an export that records its provenance.

## Install and run

From this folder, with the toolkit at `../../toolkit`:

```
cd environment && UV_PROJECT_ENVIRONMENT=$PWD/.venv uv sync --frozen --python 3.12 && cd ..
PYTHONPATH=../../toolkit environment/.venv/bin/python -m pytest -q tests
python3 -B validate/validate_extension.py --dry
cd website && npm ci && npm run build && npm run check && npm run preview
```

The validator and the tests need the SST-2 files and the artifact files described in `environment/README.md`. The full sealed run takes about 30 minutes on a laptop CPU when it stops at the gate; the command is in PROTOCOL.md.

## Evidence labels

Each claim in CLAIMS.md has one label: actual local execution (the gate run), separately implemented local validation (28 of 28 checks, 6 of 6 planted corruptions rejected), clean rerun (300 of 300 rows identical for each method), authored diagnostic (the quoted Table 5 figures), locally QA checked (the site, 39 of 39 checks).

## Limits

- One seed and 300 development sentences.
- The collapse of A3T(search) may come from this reimplementation or its scale, not from A3T. This was not separated.
- HotFlip accuracy, seeds 1 and 2, full-scale training, word-level and AG News experiments are unrun.

## Licenses and credits

Our code is MIT (LICENSE). Data and third-party sources are in DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

Built by Harsh Kashyap.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
