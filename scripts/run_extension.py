"""Sealed extension run: every (method, seed) through train_eval.py, one receipt each, then the analysis."""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.abspath(os.path.join(PKG, "..", "..", "toolkit")))

from prt import integrity  # noqa: E402

METHODS = ("normal", "a3t_search", "exact_search")
SEEDS = (0, 1, 2)
MARGIN_EXH = 0.03
Z = 1.96


def check_ready(pkg, run_dir):
    problems = integrity.check_seal(pkg)
    if problems:
        raise SystemExit(f"seal check failed: {problems}")
    if os.path.exists(run_dir):
        raise SystemExit(f"refusing to overwrite {run_dir}")


def paired(a, b):
    """Mean of a - b over paired 0/1 outcomes with a normal-approximation 95 percent interval."""
    n = len(a)
    d = [x - y for x, y in zip(a, b)]
    mean = sum(d) / n
    var = sum((v - mean) ** 2 for v in d) / (n - 1)
    half = Z * math.sqrt(var / n)
    return {"n": n, "diff": mean, "lo": mean - half, "hi": mean + half,
            "discordant": sum(1 for v in d if v != 0)}


def analyse(rows):
    """Average each sentence's outcome over seeds per method, then compare exact_search with a3t_search."""
    by = {}
    for r in rows:
        by.setdefault(r["method"], {}).setdefault(r["idx"], []).append(r)
    out = {}
    idx = sorted(by["a3t_search"])
    for metric in ("exhaustive", "clean"):
        mean = {m: [sum(r[metric] for r in by[m][i]) / len(by[m][i]) for i in idx] for m in by}
        out[metric] = {m: sum(v) / len(v) for m, v in mean.items()}
        out[metric + "_exact_minus_a3t"] = paired(mean["exact_search"], mean["a3t_search"])
        out[metric + "_a3t_minus_normal"] = paired(mean["a3t_search"], mean["normal"])
    gaps = [r["exact_margin"] - r["interval_margin"] for r in rows if r["method"] == "a3t_search"]
    out["mechanism_mean_gap_a3t"] = sum(gaps) / len(gaps)
    e, c = out["exhaustive_exact_minus_a3t"], out["clean_exact_minus_a3t"]
    if e["lo"] > -MARGIN_EXH and c["lo"] > 0:
        verdict = "supported"
    elif e["hi"] < -MARGIN_EXH:
        verdict = "refuted"
    elif -MARGIN_EXH < e["lo"] and e["hi"] < MARGIN_EXH and -MARGIN_EXH < c["lo"] and c["hi"] < MARGIN_EXH:
        verdict = "tie"
    else:
        verdict = "inconclusive"
    out["verdict"] = verdict
    return out


DEV_MIN_GAP, DEV_MIN_CLEAN = 0.10, 0.60


def _one(py, run_dir, split, method, seed):
    out = os.path.join(run_dir, f"{split}-{method}-seed{seed}.jsonl")
    rec = integrity.run_with_receipt(
        [py, os.path.join(HERE, "train_eval.py"), "--method", method, "--seed", str(seed), "--out", out,
         "--split", split],
        os.path.join(run_dir, f"{split}-{method}-seed{seed}.receipt.json.gz"), cwd=PKG, timeout=14400)
    integrity.append_progress(os.path.join(run_dir, "progress.jsonl"),
                              {"split": split, "method": method, "seed": seed, "returncode": rec["returncode"],
                               "seconds": rec["seconds"]})
    if rec["returncode"] != 0:
        raise SystemExit(f"{split} {method} seed {seed} failed; see receipt")
    with open(out) as f:
        return [json.loads(line) for line in f]


def dev_gate(rows):
    """Revised design must show the paper's ordering on the development slice with a non-collapsed A3T model."""
    acc = {m: {k: sum(r[k] for r in rows if r["method"] == m) / sum(1 for r in rows if r["method"] == m)
               for k in ("clean", "exhaustive")} for m in ("normal", "a3t_search")}
    ok = (acc["a3t_search"]["exhaustive"] - acc["normal"]["exhaustive"] >= DEV_MIN_GAP
          and acc["a3t_search"]["clean"] >= DEV_MIN_CLEAN)
    return {"accuracy": acc, "passed": ok}


def main():
    run_dir = os.path.join(PKG, "results", "extension")
    check_ready(PKG, run_dir)
    os.makedirs(run_dir)
    py = os.path.join(PKG, "environment", ".venv", "bin", "python")
    gate = dev_gate(_one(py, run_dir, "dev", "normal", 0) + _one(py, run_dir, "dev", "a3t_search", 0))
    with integrity.open_new(os.path.join(run_dir, "dev-gate.json")) as f:
        json.dump(gate, f, indent=1)
    if not gate["passed"]:
        raise SystemExit("development gate failed: verdict inconclusive, test cohort not evaluated")
    rows = []
    for method in METHODS:
        for seed in SEEDS:
            rows += _one(py, run_dir, "test", method, seed)
    with integrity.open_new(os.path.join(run_dir, "analysis.json")) as f:
        json.dump(analyse(rows), f, indent=1)


if __name__ == "__main__":
    main()
