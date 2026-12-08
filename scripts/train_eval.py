"""Train one (method, seed) and write per-sentence outcomes on the sealed evaluation cohort."""
import argparse
import json
import os
import random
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
N_TRAIN, EPOCHS, BATCH, LR, LAM_MAX = 4000, 6, 32, 1e-3, 0.5
EVAL_CHUNK = 50
COHORT_N, COHORT_SEED = 1448, 263


def cohort(rows, split):
    """Dev split: first 300 GLUE validation sentences. Test split: seeded sample of the artifact test file."""
    if split == "dev":
        return rows[:300]
    keep = sorted(random.Random(COHORT_SEED).sample(range(len(rows)), COHORT_N))
    return [rows[i] for i in keep]


def bounds(model, x, lengths, y, table):
    """Exact worst-case margin and the A3T(search) interval bound, per sentence."""
    with torch.no_grad():
        model.eval()
        exact = A.worst_margin(model, x, lengths, y, table)
        wd, bd = model.margin_weights(y)
        emb = A.abstract_embed(model, table)
        m0 = A.base_terms(model, x, wd, bd, emb)
        ds = A.swap_deltas(model, x, lengths, wd, emb)
        interval = m0 + torch.minimum(ds.amin(1), torch.zeros_like(m0))
    return exact, interval


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--method", choices=sorted(A.LOSSES), required=True)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--split", choices=("dev", "test"), required=True)
    args = ap.parse_args(argv)
    torch.set_num_threads(4)
    p = A.data_paths(ROOT)
    all_train = A.load_tsv(p["train"])
    vocab = A.Vocab([s for s, _ in all_train])
    table = A.adjacency_tensor(vocab.adjacency(p["keys"]), vocab.size)
    train = A.encode_rows(vocab, all_train[:N_TRAIN])
    test_rows = cohort(A.load_tsv(p["dev"]) if args.split == "dev" else A.load_test(p["test"]), args.split)
    tx, tl, ty = A.encode_rows(vocab, test_rows)

    torch.manual_seed(args.seed)
    model = A.CharCNN(vocab.size)
    progress = args.out + ".progress.jsonl"
    t0 = time.time()
    A.train(model, train, table, args.method, EPOCHS, BATCH, LR, args.seed,
            log=lambda r: integrity.append_progress(progress, {**r, "seed": args.seed}), lam_max=LAM_MAX)
    t1 = time.time()
    with integrity.open_new(args.out) as f:
        for s in range(0, len(ty), EVAL_CHUNK):
            sl = slice(s, s + EVAL_CHUNK)
            clean = A.accuracy(model, tx[sl], ty[sl])
            exact, interval = bounds(model, tx[sl], tl[sl], ty[sl], table)
            for k in range(len(clean)):
                f.write(json.dumps({"idx": s + k, "method": args.method, "seed": args.seed,
                                    "clean": int(clean[k]), "exhaustive": int(exact[k] > 0),
                                    "exact_margin": round(float(exact[k]), 5),
                                    "interval_margin": round(float(interval[k]), 5)}) + "\n")
    integrity.append_progress(progress, {"method": args.method, "seed": args.seed,
                                         "train_seconds": round(t1 - t0, 1),
                                         "eval_seconds": round(time.time() - t1, 1)})


if __name__ == "__main__":
    main()
