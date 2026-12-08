# scripts

- `baseline_dev.py`: development baseline (Normal and A3T(search) on 300 dev sentences).
- `train_eval.py`: training and evaluation of one method and seed; writes one JSONL row per sentence.
- `run_extension.py`: the sealed run. Checks the seal, runs the opening dev gate, and stops if the gate fails. Refuses to overwrite results.

Run them only through the toolkit's heavy queue; the exact command is in `../PROTOCOL.md` under Unrun.
