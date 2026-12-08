# Environment

Fresh machine setup (macOS or Linux, CPU only, about 1 GB free disk for the environment):

1. Install uv (https://docs.astral.sh/uv/).
2. From this folder:

```
UV_PROJECT_ENVIRONMENT=$PWD/.venv uv sync --frozen --python 3.12
```

3. Data. Place the inputs at these paths relative to the folder that holds `projects/` and `cache/`:
   - `cache/datasets/glue-sst2/SST-2/` from https://dl.fbaipublicfiles.com/glue/data/SST-2.zip (unzipped).
   - `cache/repos/A3T-artifacts/` as `git clone https://github.com/ForeverZyh/A3T` checked out at commit 46b4aabc3e0212653e9354b8d76e371ad88a398f (only `dataset/sst2test.txt` and `dataset/en.key` are read).
   Check the sha256 values listed in ../FEASIBILITY.md.
4. Tests: `.venv/bin/python -m pytest -q ../tests` (needs the toolkit's `prt` package on the path for tests/test_runner.py).
