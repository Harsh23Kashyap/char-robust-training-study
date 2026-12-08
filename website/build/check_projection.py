"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    sys.path.insert(0, os.path.dirname(__file__))
    import project_data
    if data.get("rows") != project_data.rows():
        problems.append("rows differ from results/extension JSONL files and dev labels")
    if data.get("gate") != project_data.gate():
        problems.append("gate counts differ from results/extension-validation.json")
    for m, g in data.get("gate", {}).items():
        rows = data["rows"]
        if sum(r[m]["clean"] for r in rows) != g["clean"] or sum(r[m]["exhaustive"] for r in rows) != g["exhaustive"]:
            problems.append(f"gate counts for {m} do not equal the row sums")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
