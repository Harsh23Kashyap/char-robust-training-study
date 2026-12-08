# Feasibility

Checked 2026-12-06 on an Apple silicon laptop, CPU only.

## Tools

- uv 0.11.31 (Homebrew), Python 3.12.13 managed by uv.
- PyTorch 2.5.1, numpy 2.1.3, pytest 8.3.4, pinned in environment/pyproject.toml and locked in environment/uv.lock (sha256 e1f805e0010f4d7da40a2b3754928cf02af22f60f1c29e58ca98dea0fa4d46a2).
- The paper's artifact pins tensorflow-gpu 1.13.1 and keras 2.3.1, which have no wheels for this platform, so the mechanism is reimplemented in src/a3t_char.py (model shape from the MIT artifact).

## Install commands used

```
cd environment
uv lock --python 3.12
UV_PROJECT_ENVIRONMENT=$PWD/.venv uv sync --python 3.12
```

The virtual environment is 400 MB and is not part of the package deliverable; it is rebuilt from the lockfile.

## Pinned inputs

- GLUE SST-2, https://dl.fbaipublicfiles.com/glue/data/SST-2.zip, zip sha256 d67e16fb55739c1b32cdce9877596db1c127dc322d93c082281f64057c16deaa, stored at cache/datasets/glue-sst2/. train.tsv (67,349 sentences) sha256 48eac26399f8456935f81dd9e3a745c1430adb6c62e233ccfe22db4a0d15d1d1; dev.tsv (872 sentences) sha256 54a9c12c77e402fc14d6a66a506f24d999f596b0176eb777c972cccc2f9cc4b0.
- Test file dataset/sst2test.txt (1,821 labelled sentences; `wc -l` reports 1,820 because the last line has no newline) sha256 a369a81b017813a3e7767abb1bccbc8a1624c4798432ed2ce397d72ed61ea654 and keyboard map dataset/en.key sha256 0ff1926f48f080eb25b8c2099409692fa37ebd1ffa4ba7d8aaa48d44316c458a, both from https://github.com/ForeverZyh/A3T at commit 46b4aabc3e0212653e9354b8d76e371ad88a398f (MIT), stored at cache/repos/A3T-artifacts/.

## Preflight

- tests/test_a3t_char.py: 5 of 5 pass. The window decomposition agrees with brute-force enumeration of {(TSwapPair,1),(TSubAdj,1)} on 36 of 36 short test sentences (12 per seed, 3 random-weight models); swap deltas match full forward passes; the TSubAdj interval bound is below every concrete single substitution checked.
- tests/test_runner.py: 5 of 5 pass (seal check, refusal to overwrite, verdict rules, development gate rejects a collapsed model).
- Measured cost on one batch of 32 training sentences (one call each, other packages' jobs running at the same time): Normal 0.2 to 0.9 s, A3T(search) 0.3 to 3.1 s, exact worst-case training 11.7 s before the near-pair reuse change. Exhaustive evaluation of 300 sentences took 19.1 s.
- Not measured yet: full time of an exact_search training run; estimated at 125 batches x 6 epochs x up to 12 s, about 2.5 hours per seed at most, 7.5 hours for 3 seeds.
