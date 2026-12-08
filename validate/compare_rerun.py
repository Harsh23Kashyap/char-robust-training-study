"""Compare the clean rerun (results/rerun/) with the sealed run (results/extension/) by PROTOCOL.md rerun rules.

Rule: same gate decision (the verdict), and each method's clean and exhaustive accuracy within 2 points.
Writes results/rerun.json (exclusive create). Imports nothing from src/ or scripts/.
"""
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
METHODS = ("normal", "a3t_search")
TOL_POINTS = 2.0
MIN_GAP, MIN_CLEAN = 0.10, 0.60


def acc(run_dir):
    out = {}
    for m in METHODS:
        with open(os.path.join(PKG, run_dir, f"dev-{m}-seed0.jsonl")) as f:
            rows = [json.loads(line) for line in f if line.strip()]
        assert [r["idx"] for r in rows] == list(range(300)), f"{run_dir} {m}: idx not 0..299"
        out[m] = {k: 100.0 * sum(r[k] for r in rows) / len(rows) for k in ("clean", "exhaustive")}
        out[m]["n"] = len(rows)
    out["gate_passed"] = (out["a3t_search"]["exhaustive"] - out["normal"]["exhaustive"] >= 100 * MIN_GAP
                          and out["a3t_search"]["clean"] >= 100 * MIN_CLEAN)
    return out


def main():
    first, again = acc("results/extension"), acc("results/rerun")
    diffs, compared = [], ["gate_passed"]
    if first["gate_passed"] != again["gate_passed"]:
        diffs.append({"field": "gate_passed", "first": first["gate_passed"], "rerun": again["gate_passed"]})
    for m in METHODS:
        for k in ("clean", "exhaustive"):
            compared.append(f"{m}.{k}")
            d = again[m][k] - first[m][k]
            if abs(d) > TOL_POINTS:
                diffs.append({"field": f"{m}.{k}", "first": round(first[m][k], 2), "rerun": round(again[m][k], 2),
                              "difference_points": round(d, 2)})
    with open(os.path.join(PKG, "results", "rerun", "started.txt")) as f:
        started = f.read().strip()
    rec = {
        "label": "clean rerun",
        "environment": "same locked uv environment (environment/.venv, environment/uv.lock), no rebuild; "
                       "python -B with PYTHONDONTWRITEBYTECODE=1, PYTHONNOUSERSITE=1, XDG_CACHE_HOME set to a new "
                       "empty directory per job; outputs in the new directory results/rerun/",
        "started": started,
        "commands": [
            "cd ../../toolkit && python3 -m prt heavy -- /usr/bin/env "
            "PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 XDG_CACHE_HOME=<pkg>/results/rerun/nocache-" + m + " "
            "<pkg>/environment/.venv/bin/python -B <pkg>/scripts/train_eval.py --method " + m + " --seed 0 "
            "--split dev --out <pkg>/results/rerun/dev-" + m + "-seed0.jsonl" for m in METHODS],
        "scope": "every method the sealed run executed (normal and the a3t_search control, seed 0, dev slice); the "
                 "sealed run stopped at its opening gate, so no test-cohort or exact_search run exists to repeat",
        "compared": compared,
        "excluded_fields": ["train_seconds", "eval_seconds", "per-sentence margins (compared only through the "
                            "0/1 outcomes they produce)"],
        "tolerances": {"gate_passed": "exact", "accuracy_points": TOL_POINTS},
        "first": first, "rerun": again,
        "matched": not diffs, "differences": diffs,
    }
    with open(os.path.join(PKG, "results", "rerun.json"), "x") as f:
        json.dump(rec, f, indent=1)
    print(f"matched={rec['matched']} differences={diffs}")


if __name__ == "__main__":
    main()
