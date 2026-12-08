# tests

- `test_a3t_char.py`: exact exhaustive accuracy against brute-force enumeration on short sentences.
- `test_runner.py`: the runner refuses a changed seal and refuses to overwrite results. Needs the toolkit on `PYTHONPATH`.

Run: `PYTHONPATH=../../toolkit environment/.venv/bin/python -m pytest -q tests` from the package folder.
