"""Development-slice baseline: Normal against A3T(search), seed 0. Writes results/baseline/ and refuses to overwrite."""
import json
import os
import sys
import time

import torch

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.abspath(os.path.join(PKG, "..", "..", "toolkit")))

import a3t_char as A  # noqa: E402
from prt import integrity  # noqa: E402

ROOT = os.path.abspath(os.path.join(PKG, "..", ".."))
OUT = os.path.join(PKG, "results", "baseline")
N_TRAIN, N_DEV, EPOCHS, BATCH, LR, SEED = 4000, 300, 3, 32, 1e-3, 0


def main():
    if os.path.exists(OUT):
        sys.exit(f"refusing to overwrite {OUT}")
    os.makedirs(OUT)
    torch.set_num_threads(4)
    p = A.data_paths(ROOT)
    train_rows = A.load_tsv(p["train"], N_TRAIN)
    dev_rows = A.load_tsv(p["dev"], N_DEV)
    vocab = A.Vocab([s for s, _ in A.load_tsv(p["train"])])
    table = A.adjacency_tensor(vocab.adjacency(p["keys"]), vocab.size)
    train = A.encode_rows(vocab, train_rows)
    dx, dl, dy = A.encode_rows(vocab, dev_rows)
    progress = os.path.join(OUT, "progress.jsonl")
    summary = {"n_train": N_TRAIN, "n_dev": N_DEV, "epochs": EPOCHS, "seed": SEED}
    for method in ("normal", "a3t_search"):
        torch.manual_seed(SEED)
        model = A.CharCNN(vocab.size)
        t0 = time.time()
        A.train(model, train, table, method, EPOCHS, BATCH, LR, SEED,
                log=lambda r: integrity.append_progress(progress, r))
        t1 = time.time()
        acc = A.accuracy(model, dx, dy)
        ex = torch.cat([A.exhaustive_correct(model, dx[s:s + 50], dl[s:s + 50], dy[s:s + 50], table)
                        for s in range(0, N_DEV, 50)])
        t2 = time.time()
        summary[method] = {"clean_correct": int(acc.sum()), "exhaustive_correct": int(ex.sum()),
                           "train_seconds": round(t1 - t0, 1), "eval_seconds": round(t2 - t1, 1)}
        torch.save(ex, os.path.join(OUT, f"{method}_exhaustive.pt"))
        integrity.append_progress(progress, {"method": method, **summary[method]})
    with integrity.open_new(os.path.join(OUT, "summary.json")) as f:
        json.dump(summary, f, indent=1)
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
