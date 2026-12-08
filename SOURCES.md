# Sources

All accessed 2026-12-06.

- Paper: Yuhao Zhang, Aws Albarghouthi, Loris D'Antoni. Robustness to Programmable String Transformations via Augmented Abstract Training. ICML 2020 (PMLR 119). arXiv 2002.09579v4, https://arxiv.org/abs/2002.09579, PDF sha256 305c4bf59c6f048e2e38cb15e239e7ba4c0523b999389e6e4ed6181d4caa601c. arXiv license applies. Used for: method, evaluation, Table 5 numbers, limitations.
- Code (paper artifact): https://github.com/ForeverZyh/A3T, tag `artifacts`, commit 46b4aabc3e0212653e9354b8d76e371ad88a398f. MIT license. Used for: character-level SST2 model definition, data loading, keyboard adjacency map, experiment commands.
- Code (library): PyPI `a3t` 0.0.1, wheel a3t-0.0.1-py3-none-any.whl, sha256 9fe114e0c248bef5a3930948bd1f397d58f9dcd47f2f581589e4eea4bd3f53b8. MIT license. Used for: candidate PyTorch path (not yet installed).
- Data: SST2 from GLUE via TensorFlow Datasets, https://www.tensorflow.org/datasets/catalog/glue (training and validation sets); SST2 test file `dataset/sst2test.txt` (1,820 lines) and `dataset/en.key` in the MIT repository above. Used for: planned training and evaluation.
- Professor page: https://cseweb.ucsd.edu/~ldantoni/ and https://cseweb.ucsd.edu/~ldantoni/students.html. Used for: authorship check of candidate papers.
- Rejected candidate code: https://github.com/annapmeyer/antidote-P at commit e59154d5cda906735c615bcbb753b8fafa4cb4aa (no license file). Used for: gate check only.
- Rejected candidate paper: arXiv 2408.12539 (LOUD), source bundle read for its implementation section; artifact https://doi.org/10.5281/zenodo.14934344 (not downloaded). Used for: gate check only.
