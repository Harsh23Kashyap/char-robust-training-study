# Third-party notices

- Unslop by Damir Sokolovsky (https://x.com/heydamir), CC BY 4.0, commit 620163e. Its signs list was used to review the site design in website/UNSLOP_REVIEW.md. No unslop text or code is copied into the site.
- A3T paper artifact, https://github.com/ForeverZyh/A3T, tag artifacts, commit 46b4aabc3e0212653e9354b8d76e371ad88a398f, MIT license. Read for the model definition, data loading and keyboard adjacency map; our code is a separate PyTorch reimplementation.
- GLUE SST-2, obtained through TensorFlow Datasets (https://www.tensorflow.org/datasets/catalog/glue). The site shows only sentence positions and gold labels, no sentence text.
- Site build tools: Vite and TypeScript (MIT and Apache 2.0, installed from npm as development dependencies, not shipped).
- Python environment: PyTorch 2.5.1 (BSD-3-Clause), numpy 2.1.3 (BSD-3-Clause), pytest 8.3.4 (MIT), installed from PyPI through uv and locked in environment/uv.lock; not copied into the package.
