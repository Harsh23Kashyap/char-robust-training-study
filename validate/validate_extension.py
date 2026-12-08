"""Independent validator for the sealed extension run (results/extension/).

Reads only raw outputs, PROTOCOL.md rules and the GLUE dev labels. Imports nothing from src/ or scripts/.
Writes results/extension-validation.json (exclusive create, never overwrites).
"""
import copy
import gzip
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ROOT = os.path.abspath(os.path.join(PKG, "..", ".."))
RUN = os.path.join(PKG, "results", "extension")
DEV_TSV = os.path.join(ROOT, "cache", "datasets", "glue-sst2", "SST-2", "dev.tsv")
METHODS = ("normal", "a3t_search")
N_DEV = 300                      # PROTOCOL.md Data: first 300 of 872 validation sentences
MIN_GAP, MIN_CLEAN = 0.10, 0.60  # PROTOCOL.md Analysis plan: opening gate
BOUND_TOL = 1e-3                 # rounding of margins to 5 decimals in the JSONL


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def read_jsonl(path):
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def dev_labels():
    with open(DEV_TSV) as f:
        lines = f.read().splitlines()[1:]
    return [int(line.rsplit("\t", 1)[1]) for line in lines[:N_DEV]]


def validate(rows, gate, run_rec):
    """rows: {method: list of dicts}. Returns (checks, recomputed)."""
    checks = []

    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    counts = {}
    for m in METHODS:
        r = rows[m]
        check(f"{m}: row count is {N_DEV}", len(r) == N_DEV, f"{len(r)} rows")
        check(f"{m}: idx is 0..{N_DEV - 1} in file order (dev slice membership and order)",
              [x.get("idx") for x in r] == list(range(N_DEV)))
        check(f"{m}: method and seed fields constant", all(x.get("method") == m and x.get("seed") == 0 for x in r))
        check(f"{m}: clean and exhaustive are 0 or 1",
              all(x.get("clean") in (0, 1) and x.get("exhaustive") in (0, 1) for x in r))
        check(f"{m}: exhaustive implies clean (x is in its own perturbation space)",
              all(x["clean"] >= x["exhaustive"] for x in r))
        bad = [x["idx"] for x in r if x["exhaustive"] != int(x["exact_margin"] > 0)]
        check(f"{m}: exhaustive equals exact worst-case margin above 0", not bad, f"{len(bad)} mismatches")
        bad = [x["idx"] for x in r if x["interval_margin"] > x["exact_margin"] + BOUND_TOL]
        check(f"{m}: interval margin is a lower bound on the exact margin", not bad, f"{len(bad)} violations")
        counts[m] = {"clean": sum(x["clean"] for x in r), "exhaustive": sum(x["exhaustive"] for x in r)}

    for m in METHODS:
        for k in ("clean", "exhaustive"):
            got = gate["accuracy"][m][k]
            check(f"dev-gate.json {m} {k} accuracy matches recount",
                  abs(got - counts[m][k] / N_DEV) < 1e-12, f"recount {counts[m][k]}/{N_DEV}, file {got}")
            want = run_rec["dev_gate"][m][k]
            check(f"extension-run.json {m} {k} matches recount", want == f"{counts[m][k]}/{N_DEV}",
                  f"recount {counts[m][k]}/{N_DEV}, file {want}")
    gap = (counts["a3t_search"]["exhaustive"] - counts["normal"]["exhaustive"]) / N_DEV
    clean_a3t = counts["a3t_search"]["clean"] / N_DEV
    passed = gap >= MIN_GAP and clean_a3t >= MIN_CLEAN
    check("opening gate decision recomputed from PROTOCOL.md rule matches dev-gate.json",
          passed == gate["passed"] == run_rec["dev_gate"]["passed"],
          f"gap {gap * 100:.1f} points (floor 10), a3t_search clean {clean_a3t * 100:.1f} percent (floor 60)")
    check("extension-run.json exhaustive gap matches recount",
          abs(run_rec["dev_gate"]["exhaustive_gap_points"] - round(gap * 100, 1)) < 1e-9)

    labels = dev_labels()
    pos = sum(labels)
    a3t_eq_label = sum(int(x["clean"] == y) for x, y in zip(rows["a3t_search"], labels))
    recomputed = {
        "primary_endpoint": None,
        "primary_endpoint_note": "inconclusive: gate failed, test cohort not evaluated, so no exhaustive difference exists",
        "dev_counts": counts,
        "dev_positive_labels": pos,
        "dev_exhaustive_gap_points": round(gap * 100, 1),
        "dev_a3t_search_clean_percent": round(clean_a3t * 100, 1),
        "gate_passed": passed,
        "a3t_search_clean_equals_positive_label": f"{a3t_eq_label}/{N_DEV}",
    }
    return checks, recomputed


def run_level_checks():
    checks = []
    prog = read_jsonl(os.path.join(RUN, "progress.jsonl"))
    checks.append({"name": "progress.jsonl lists exactly the two dev runs with return code 0",
                   "ok": [(p["split"], p["method"], p["returncode"]) for p in prog]
                   == [("dev", m, 0) for m in METHODS], "detail": f"{len(prog)} rows"})
    for m in METHODS:
        rec = json.load(gzip.open(os.path.join(RUN, f"dev-{m}-seed0.receipt.json.gz")))
        cmd = rec["cmd"]
        ok = (rec["returncode"] == 0 and cmd[cmd.index("--method") + 1] == m and cmd[cmd.index("--split") + 1] == "dev"
              and cmd[cmd.index("--out") + 1].endswith(f"results/extension/dev-{m}-seed0.jsonl"))
        checks.append({"name": f"receipt for {m} names this method, the dev split and this output", "ok": ok})
    test_files = [f for f in os.listdir(RUN) if f.startswith("test-") or f == "analysis.json"]
    checks.append({"name": "no test-cohort outputs or analysis.json exist (gate stopped the run)",
                   "ok": not test_files, "detail": ", ".join(test_files)})
    return checks


def corruptions(rows, gate, run_rec):
    def mutate(fn):
        r = copy.deepcopy(rows)
        fn(r)
        return all(c["ok"] for c in validate(r, gate, run_rec)[0])

    def reorder(r):
        r["normal"][3], r["normal"][4] = r["normal"][4], r["normal"][3]

    def score_change(r):
        x = next(x for x in r["a3t_search"] if x["exhaustive"] == 1)
        x["exact_margin"] = -abs(x["exact_margin"]) - 0.5

    def membership(r):
        r["normal"][10] = dict(r["normal"][10], idx=400)

    def drop_row(r):
        del r["a3t_search"][-1]

    def label_flip(r):
        x = next(x for x in r["normal"] if x["clean"] == 1 and x["exhaustive"] == 0)
        x["clean"] = 0

    def gate_flip():
        g = copy.deepcopy(gate)
        g["passed"] = True
        return all(c["ok"] for c in validate(rows, g, run_rec)[0])

    out = [{"name": n, "rejected": not mutate(fn)} for n, fn in
           [("reorder two normal rows", reorder), ("change one a3t_search exact margin sign", score_change),
            ("replace a dev idx with one outside the slice", membership), ("drop the last a3t_search row", drop_row),
            ("flip one normal clean outcome", label_flip)]]
    out.append({"name": "flip the recorded gate decision", "rejected": not gate_flip()})
    return out


def main():
    names = [f"results/extension/dev-{m}-seed0.jsonl" for m in METHODS] + [
        "results/extension/dev-gate.json", "results/extension/progress.jsonl", "results/extension-run.json",
        "results/extension/dev-normal-seed0.receipt.json.gz", "results/extension/dev-a3t_search-seed0.receipt.json.gz"]
    inputs = {n: sha(os.path.join(PKG, n)) for n in names}
    inputs[os.path.relpath(DEV_TSV, ROOT)] = sha(DEV_TSV)
    rows = {m: read_jsonl(os.path.join(RUN, f"dev-{m}-seed0.jsonl")) for m in METHODS}
    with open(os.path.join(RUN, "dev-gate.json")) as f:
        gate = json.load(f)
    with open(os.path.join(PKG, "results", "extension-run.json")) as f:
        run_rec = json.load(f)
    checks, recomputed = validate(rows, gate, run_rec)
    checks += run_level_checks()
    ctests = corruptions(rows, gate, run_rec)
    rec = {"validator": "validate/validate_extension.py", "inputs": inputs,
           "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in ctests),
           "checks": checks, "corruption_tests": ctests, "recomputed": recomputed}
    out = os.path.join(PKG, "results", "extension-validation.json")
    if "--dry" in sys.argv:
        print(json.dumps(rec, indent=1))
        return
    with open(out, "x") as f:
        json.dump(rec, f, indent=1)
    print(f"passed={rec['passed']} checks={sum(c['ok'] for c in checks)}/{len(checks)} "
          f"corruptions rejected={sum(t['rejected'] for t in ctests)}/{len(ctests)}")


if __name__ == "__main__":
    main()
