# validate

Written separately from the producer code and imports nothing from `src/` or `scripts/`.

- `validate_extension.py`: recomputes every count from the raw dev JSONLs and checks planted corruptions. `--dry` prints the record instead of writing it; without `--dry` it refuses to overwrite `results/extension-validation.json`.
- `compare_rerun.py`: compares `results/rerun/` with `results/extension/`; refuses to overwrite `results/rerun.json`.
