"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def resolve(rel):
    """Shared downloads live in the cache folder two levels above the package."""
    local = os.path.join(PKG, rel)
    return local if os.path.exists(local) else os.path.join(PKG, "..", "..", rel)


def rows():
    """One record per development sentence: gold label and each method's outcome and exact worst-case margin sign."""
    labels = [int(line.rstrip("\n").split("\t")[-1]) for line in open(resolve("cache/datasets/glue-sst2/SST-2/dev.tsv")).readlines()[1:]]
    per = {}
    for method in ("normal", "a3t_search"):
        for line in open(os.path.join(PKG, "results", "extension", f"dev-{method}-seed0.jsonl")):
            r = json.loads(line)
            per.setdefault(r["idx"], {})[method] = {"clean": r["clean"], "exhaustive": r["exhaustive"], "margin": r["exact_margin"]}
    return [{"idx": i, "label": labels[i], **per[i]} for i in sorted(per)]


def gate():
    rec = json.load(open(os.path.join(PKG, "results", "extension-validation.json")))["recomputed"]["dev_counts"]
    return {m: {"clean": rec[m]["clean"], "exhaustive": rec[m]["exhaustive"], "n": 300} for m in ("normal", "a3t_search")}


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(resolve(rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    data["rows"] = rows()
    data["gate"] = gate()
    assert len(data["rows"]) == 300
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
