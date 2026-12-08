# Paper selection

Checked 2026-12-06. Quick depth: candidates were taken in order and the first that passed the feasibility gate was chosen. Three of the four allowed candidates were examined; the third passed.

Gate: the professor is an author; open-access paper; code with a license; public data; runs on a CPU-only Apple laptop with free tools and pip or npm packages; a primary experiment under about 15 minutes per run (30 minutes with its clean rerun) at a scale where the effect still shows; no compile-from-source toolchain, no wall-clock timing study, no LLM generation.

## Candidate 1: Certifying Robustness to Programmable Data Bias in Decision Trees (Antidote-P)

- Venue and year: NeurIPS 2021.
- Authors: Anna P. Meyer, Aws Albarghouthi, Loris D'Antoni (UW-Madison at the time).
- Code: https://github.com/annapmeyer/antidote-P at commit e59154d5cda906735c615bcbb753b8fafa4cb4aa.
- Code license: none. The repository has no LICENSE file (checked in a shallow clone).
- Data: COMPAS, Adult Income and Drug Consumption are bundled in the repository's data folder; MNIST is fetched by a script.
- Gate result: fails. The tool is C++ built with make, and the README says "We recommend that you use a Linux system (there will be compiler issues on a Mac)". No license means the code could only be used privately.
- Substance scores: not scored (gate failed).

## Candidate 2: LOUD: Synthesizing Strongest and Weakest Specifications

- Venue and year: OOPSLA 2025; arXiv 2408.12539.
- Authors: Kanghee Park, Xuanyu Peng, Loris D'Antoni (official publication list at https://cseweb.ucsd.edu/~ldantoni/).
- Code: artifact on Zenodo, https://doi.org/10.5281/zenodo.14934344 (cited in the arXiv source); license not read.
- Gate result: fails. Section 6 of the paper says the tool "is implemented in Java, on top of the Sketch program synthesizer (v.1.7.6)". Sketch is a compile-from-source toolchain with no pip or npm release.
- Substance scores: not scored (gate failed).

## Candidate 3: Robustness to Programmable String Transformations via Augmented Abstract Training (A3T)

- Venue and year: ICML 2020 (PMLR 119); arXiv 2002.09579v4.
- Authors: Yuhao Zhang, Aws Albarghouthi, Loris D'Antoni, all listed with the Department of Computer Science, University of Wisconsin-Madison. D'Antoni is the last author.
- Open access: https://arxiv.org/abs/2002.09579
- Code: https://github.com/ForeverZyh/A3T. The `artifacts` tag (commit 46b4aabc3e0212653e9354b8d76e371ad88a398f) holds the paper's experiment scripts; the main branch is a refactored library released on PyPI as `a3t` 0.0.1 (wheel sha256 9fe114e0c248bef5a3930948bd1f397d58f9dcd47f2f581589e4eea4bd3f53b8).
- Code license: MIT, "Copyright (c) 2020 Yuhao Zhang, Aws Albarghouthi, Loris D'Antoni" (LICENSE file read at both the artifacts tag and main).
- Data: SST2 from GLUE (training and validation sets through TensorFlow Datasets, https://www.tensorflow.org/datasets/catalog/glue); the 1,820-sentence SST2 test file and the QWERTY adjacency map (`dataset/en.key`) are in the MIT repository. The character-level experiment needs no PPDB synonyms and no GloVe vectors.
- Feasibility gate:
  - Authorship: passes.
  - Access: passes (arXiv).
  - Artifact: passes with a caveat. The artifact pins tensorflow-gpu 1.13.1 and keras 2.3.1, which do not install on a current Apple laptop. The reproduction will run the same mechanism in PyTorch on CPU, either through the pip `a3t` library or a separate implementation that keeps the MIT notice.
  - Data: passes (public).
  - Compute fit: passes at reduced scale, estimated, not measured. The character-level SST2 model is small (embedding 150, one convolution with 100 kernels of width 5, average pooling of 5, one linear layer). The planned run trains Normal and A3T(search) for {(TSwapPair, 1), (TSubAdj, 1)} on a subset of the 67k training sentences for a few epochs and computes exhaustive accuracy by enumeration on a few hundred test sentences. Conservative estimate: under 15 minutes per full run.
  - Scale: the reported gap is large (exhaustive accuracy 23.0 for Normal against 48.7 for A3T(search), Table 5), so it should remain visible at reduced scale; whether it does is the first thing the baseline stage checks.
- Substance scores (out of 100):
  - Scientific value 22 of 30: a general way to combine search and interval abstraction for a programmable perturbation space, with exhaustive (not attack-based) accuracy as the metric.
  - Centrality 17 of 25: robustness certification of ML models is one of his named areas; the DSL of string transformations is a programming-languages contribution, but this is an earlier, UW-Madison paper.
  - Headroom 15 of 20: the paper states that the split between augmented and abstracted transformations is chosen by hand and calls automating it future work; that choice is cheap to vary on the small character model.
  - Scale invariance 11 of 15: the method and metric are defined per sample, so a smaller training set and test subset change absolute accuracies but not what is measured.
  - Application and fit 7 of 10: typo-robust text classification with a checkable worst-case guarantee on a stated perturbation space.
  - Total: 72 of 100.

## Chosen paper

Chosen paper: Robustness to Programmable String Transformations via Augmented Abstract Training (Zhang, Albarghouthi, D'Antoni, ICML 2020). It is the first of three candidates that passes the gate: MIT code, public data, a small CPU model, and a primary result (Table 5, character-level SST2) that is a worst-case accuracy computed by enumeration rather than a timing measurement. The main risk is the dead TensorFlow 1 environment, which the reproduction avoids by running the mechanism in PyTorch.
