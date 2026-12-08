"""Accept an exported case comparison only if every outcome matches dist/data.json and the provenance hash matches."""
import json
import os
import sys

DATA = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def check(path):
    exp = json.load(open(path))
    data = json.load(open(DATA))
    problems = []
    if exp.get("schema") != 1:
        problems.append("schema is not 1")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 does not match the site data")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version does not match")
    known = {c["id"] for c in data["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= known:
        problems.append("claim_ids missing or unknown")
    rows = {r["idx"]: r for r in data["rows"]}
    cases = exp.get("cases") or []
    if not cases:
        problems.append("no cases")
    for c in cases:
        r = rows.get(c.get("idx"))
        if r is None:
            problems.append(f"case {c.get('idx')} is not a development sentence in the data")
            continue
        if c.get("label") != r["label"]:
            problems.append(f"case {c['idx']}: label differs")
        for m in ("normal", "a3t_search"):
            got = c.get(m) or {}
            if got.get("clean") != r[m]["clean"] or got.get("exhaustive") != r[m]["exhaustive"]:
                problems.append(f"case {c['idx']}: {m} outcome differs")
            if (got.get("margin_sign") or 0) != (1 if r[m]["margin"] > 0 else -1):
                problems.append(f"case {c['idx']}: {m} margin sign differs")
    return problems


if __name__ == "__main__":
    found = check(sys.argv[1])
    for p in found:
        print("FAIL", p)
    print("export check", "FAIL" if found else "PASS")
    sys.exit(1 if found else 0)
