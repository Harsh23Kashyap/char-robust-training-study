# Data and licenses

| Item | Source | Version | License | Use here |
|---|---|---|---|---|
| A3T paper | https://arxiv.org/abs/2002.09579 | v4 | not checked in this package; see the abstract page | Method, Table 5 figures quoted in FINDINGS.md |
| A3T artifact code | https://github.com/ForeverZyh/A3T | tag artifacts, commit 46b4aabc3e0212653e9354b8d76e371ad88a398f | MIT | Read only; `dataset/sst2test.txt` and `dataset/en.key` are read as inputs. No code copied. |
| GLUE SST-2 | https://dl.fbaipublicfiles.com/glue/data/SST-2.zip | as downloaded 2026-12-06, sha256 in FEASIBILITY.md | not checked in this package; see https://gluebenchmark.com | Training (4,000 of 67,349 sentences) and the 300-sentence development slice |
| Our code (src/, scripts/, tests/, validate/, website/) | this package | 2026-12-06 | MIT (LICENSE) | All results |

Data kept out of the package: the SST-2 files and the artifact clone live in a shared cache outside this folder; `environment/README.md` gives the download steps and FEASIBILITY.md the sha256 values. The site shows sentence positions and gold labels only, no sentence text.
