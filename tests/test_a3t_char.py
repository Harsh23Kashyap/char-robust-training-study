import os
import sys

import pytest
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))

import a3t_char as A  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
PATHS = A.data_paths(ROOT)


def _setup(seed):
    torch.manual_seed(seed)
    rows = A.load_test(PATHS["test"])
    short = [r for r in rows if len(r[0]) <= 40][:12]
    vocab = A.Vocab([s for s, _ in rows])
    adj = vocab.adjacency(PATHS["keys"])
    table = A.adjacency_tensor(adj, vocab.size)
    model = A.CharCNN(vocab.size)
    with torch.no_grad():
        model.fc.weight.mul_(40.0)
    return model, vocab, adj, table, short


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_exhaustive_matches_brute_force(seed):
    model, vocab, adj, table, rows = _setup(seed)
    x, lengths, y = A.encode_rows(vocab, rows)
    pred = model(x).argmax(1)
    fast = A.exhaustive_correct(model, x, lengths, pred, table)
    for b in range(len(rows)):
        ref, n = A.brute_force_correct(model, x[b], int(lengths[b]), int(pred[b]), adj)
        assert n > 1
        assert bool(fast[b]) == ref


def test_interval_bound_is_sound():
    model, vocab, adj, table, rows = _setup(3)
    x, lengths, y = A.encode_rows(vocab, rows[:4])
    wd, bd = model.margin_weights(y)
    lb = A.base_terms(model, x, wd, bd, A.abstract_embed(model, table))
    with torch.no_grad():
        for b in range(4):
            base = x[b].tolist()
            for j in range(int(lengths[b])):
                for c in adj[base[j]]:
                    v = list(base)
                    v[j] = c
                    logits = model(torch.tensor([v]))[0]
                    m = logits[y[b]] - logits[1 - y[b]]
                    assert float(m) >= float(lb[b]) - 1e-4


def test_swap_deltas_match_full_forward():
    model, vocab, adj, table, rows = _setup(4)
    x, lengths, y = A.encode_rows(vocab, rows[:3])
    wd, bd = model.margin_weights(y)
    emb = A.concrete_embed(model)
    m0 = A.base_terms(model, x, wd, bd, emb)
    ds = A.swap_deltas(model, x, lengths, wd, emb)
    with torch.no_grad():
        for b in range(3):
            for i in range(int(lengths[b]) - 1):
                v = x[b].clone()
                v[i], v[i + 1] = x[b, i + 1], x[b, i]
                logits = model(v.unsqueeze(0))[0]
                m = logits[y[b]] - logits[1 - y[b]]
                assert abs(float(m) - float(m0[b] + ds[b, i])) < 1e-3
