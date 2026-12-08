import json
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))

import run_extension as R  # noqa: E402
from prt import integrity  # noqa: E402


def _pkg(tmp_path):
    (tmp_path / "PROTOCOL.md").write_text("protocol\n")
    integrity.seal(str(tmp_path), ["PROTOCOL.md"])
    return tmp_path


def test_refuses_changed_seal(tmp_path):
    pkg = _pkg(tmp_path)
    (pkg / "PROTOCOL.md").write_text("edited\n")
    with pytest.raises(SystemExit, match="seal check failed"):
        R.check_ready(str(pkg), str(pkg / "results" / "extension"))


def test_refuses_overwrite(tmp_path):
    pkg = _pkg(tmp_path)
    (pkg / "results" / "extension").mkdir(parents=True)
    with pytest.raises(SystemExit, match="refusing to overwrite"):
        R.check_ready(str(pkg), str(pkg / "results" / "extension"))


def test_open_new_refuses_existing(tmp_path):
    p = tmp_path / "a.json"
    p.write_text("{}")
    with pytest.raises(FileExistsError):
        integrity.open_new(str(p))


def _rows(exh, clean):
    rows = []
    for m in R.METHODS:
        for i in range(len(exh[m])):
            rows.append({"idx": i, "method": m, "seed": 0, "exhaustive": exh[m][i], "clean": clean[m][i],
                         "exact_margin": 1.0, "interval_margin": 0.0})
    return rows


def test_analysis_verdicts():
    n = 400
    base = [1] * (n // 2) + [0] * (n // 2)
    better = [1] * (n // 2 + 40) + [0] * (n // 2 - 40)
    worse = [1] * (n // 2 - 60) + [0] * (n // 2 + 60)
    sup = R.analyse(_rows({"normal": base, "a3t_search": base, "exact_search": base},
                          {"normal": base, "a3t_search": base, "exact_search": better}))
    assert sup["verdict"] == "supported"
    ref = R.analyse(_rows({"normal": base, "a3t_search": base, "exact_search": worse},
                          {"normal": base, "a3t_search": base, "exact_search": base}))
    assert ref["verdict"] == "refuted"
    tie = R.analyse(_rows({"normal": base, "a3t_search": base, "exact_search": base},
                          {"normal": base, "a3t_search": base, "exact_search": base}))
    assert tie["verdict"] == "tie"
    assert json.dumps(tie)


def test_dev_gate_rejects_collapsed_model():
    n = 100
    rows = [{"method": "normal", "clean": int(i < 70), "exhaustive": int(i < 20)} for i in range(n)]
    rows += [{"method": "a3t_search", "clean": int(i < 52), "exhaustive": int(i < 52)} for i in range(n)]
    assert not R.dev_gate(rows)["passed"]
    rows = rows[:n] + [{"method": "a3t_search", "clean": int(i < 65), "exhaustive": int(i < 40)} for i in range(n)]
    assert R.dev_gate(rows)["passed"]
