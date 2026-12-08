"""Character-level SST2 model, exact exhaustive accuracy for {(TSwapPair,1),(TSubAdj,1)}, and A3T(search) training.

PyTorch reimplementation of the mechanism in Zhang, Albarghouthi, D'Antoni, ICML 2020 (arXiv 2002.09579).
Model shape follows models/char_SST2.py of https://github.com/ForeverZyh/A3T@46b4aabc (MIT):
embedding 150, Conv1D(100, 5) + ReLU, AveragePooling1D(5), Flatten, Dense(2).

The network is linear after a per-window ReLU, so the class margin is a sum of per-window terms.
A perturbation only changes the windows that cover the edited characters; the margin change of two
edits with disjoint windows is the sum of their single changes. Exhaustive accuracy is computed exactly
from this decomposition instead of enumerating every string.
"""
import csv
import os

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

MAX_LEN = 268
WIDTH = 5
POOL = 5
DIM = 150
KERNELS = 100


def load_tsv(path, limit=None):
    rows = []
    with open(path, encoding="utf-8") as f:
        reader = csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
        next(reader)
        for sentence, label in reader:
            rows.append((sentence, int(label)))
            if limit and len(rows) >= limit:
                break
    return rows


def load_test(path):
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append((line[2:], int(line[0])))
    return rows


class Vocab:
    def __init__(self, sentences):
        self.map = {" ": 0}
        for s in sentences:
            for c in s:
                if c not in self.map:
                    self.map[c] = len(self.map)
        self.unk = len(self.map)
        self.size = self.unk + 1

    def encode(self, s):
        x = np.zeros(MAX_LEN, dtype=np.int64)
        ids = [self.map.get(c, self.unk) for c in s[:MAX_LEN]]
        x[: len(ids)] = ids
        return x, len(ids)

    def adjacency(self, key_path):
        adj = [set() for _ in range(self.size)]
        with open(key_path, encoding="utf-8") as f:
            for line in f:
                parts = line.strip().split()
                if parts and parts[0] in self.map:
                    adj[self.map[parts[0]]].update(self.map[c] for c in parts[1:] if c in self.map)
        return [sorted(a) for a in adj]


def encode_rows(vocab, rows):
    xs, ls, ys = [], [], []
    for s, y in rows:
        x, n = vocab.encode(s)
        xs.append(x)
        ls.append(n)
        ys.append(y)
    return torch.tensor(np.stack(xs)), torch.tensor(ls), torch.tensor(ys)


def adjacency_tensor(adj, size):
    k = max(1, max(len(a) for a in adj))
    table = torch.full((size, k), -1, dtype=torch.long)
    for c, a in enumerate(adj):
        if a:
            table[c, : len(a)] = torch.tensor(a)
    return table


class CharCNN(nn.Module):
    def __init__(self, vocab_size):
        super().__init__()
        self.embed = nn.Embedding(vocab_size, DIM)
        self.conv = nn.Conv1d(DIM, KERNELS, WIDTH)
        self.n_pos = MAX_LEN - WIDTH + 1
        self.fc = nn.Linear(KERNELS * (self.n_pos // POOL), 2)

    def forward(self, x):
        h = F.relu(self.conv(self.embed(x).transpose(1, 2)))
        h = F.avg_pool1d(h, POOL)
        return self.fc(h.flatten(1))

    def window_weights(self):
        """Per-window, per-kernel weight of each class logit: shape (2, KERNELS, n_pos)."""
        q = self.n_pos // POOL
        w = self.fc.weight.view(2, KERNELS, q) / POOL
        full = torch.zeros(2, KERNELS, self.n_pos, dtype=w.dtype)
        full[:, :, : q * POOL] = w.repeat_interleave(POOL, dim=2)
        return full

    def margin_weights(self, y):
        """Margin (true minus other logit) weights per window (B, KERNELS, n_pos) and bias (B,)."""
        w = self.window_weights()
        sign = (1 - 2 * y).float().view(-1, 1, 1)
        wd = (w[0] - w[1]).unsqueeze(0) * sign
        bd = (self.fc.bias[0] - self.fc.bias[1]) * (1 - 2 * y).float()
        return wd, bd

    def boxes(self, x, adj_table):
        """Interval hull of each character with its adjacent keys (TSubAdj abstraction), (lo, hi)."""
        e = self.embed.weight
        cand = adj_table[x]
        valid = cand >= 0
        ce = e[cand.clamp(min=0)]
        own = e[x].unsqueeze(-2)
        big = torch.finfo(e.dtype).max
        lo = torch.where(valid.unsqueeze(-1), ce, torch.full_like(ce, big)).amin(-2)
        hi = torch.where(valid.unsqueeze(-1), ce, torch.full_like(ce, -big)).amax(-2)
        return torch.minimum(lo, own.squeeze(-2)), torch.maximum(hi, own.squeeze(-2))

    def tables(self, lo, hi):
        """Per-tap projections of each vocabulary box: centre (WIDTH, V, KERNELS), radius or None."""
        w = self.conv.weight
        tc = torch.einsum("vd,kdt->tvk", (lo + hi) / 2, w)
        if lo is hi:
            return tc, None
        return tc, torch.einsum("vd,kdt->tvk", (hi - lo) / 2, w.abs())

    def window_terms(self, seg, tabs, wd):
        """Lower bound of each window's margin term. seg: (..., n_chars) ids; wd: (..., KERNELS, n_win)."""
        tc, tr = tabs
        n_win = seg.shape[-1] - WIDTH + 1
        c = self.conv.bias + sum(F.embedding(seg[..., t:t + n_win], tc[t]) for t in range(WIDTH))
        if tr is None:
            l = u = F.relu(c)
        else:
            r = sum(F.embedding(seg[..., t:t + n_win], tr[t]) for t in range(WIDTH))
            l, u = F.relu(c - r), F.relu(c + r)
        l, u = l.transpose(-1, -2), u.transpose(-1, -2)
        return torch.where(wd > 0, wd * l, wd * u).sum(-2)


def _segments(x, starts, span):
    idx = (starts.unsqueeze(-1) + torch.arange(span)).clamp(0, MAX_LEN - 1)
    return torch.gather(x.unsqueeze(1).expand(-1, idx.shape[1], -1), 2, idx), idx


def _window_mask(model, starts, n_win):
    p = starts.unsqueeze(-1) + torch.arange(n_win)
    return p, (p >= 0) & (p < model.n_pos)


def _local_weights(model, p, wd):
    M = p.shape[1]
    return torch.gather(wd.unsqueeze(1).expand(-1, M, -1, -1), 3,
                        p.clamp(0, model.n_pos - 1).unsqueeze(2).expand(-1, -1, KERNELS, -1))


def _local_delta(model, x_seg, pert_seg, p, pmask, wd, embed_fn, tabs=None, w_loc=None, t0=None):
    """Margin change from replacing x_seg by pert_seg; windows at absolute positions p (B, M, W)."""
    w_loc = _local_weights(model, p, wd) if w_loc is None else w_loc
    tabs = embed_fn() if tabs is None else tabs
    t0 = model.window_terms(x_seg, tabs, w_loc) if t0 is None else t0
    t1 = model.window_terms(pert_seg, tabs, w_loc)
    return ((t1 - t0) * pmask).sum(-1)


def swap_deltas(model, x, lengths, wd, embed_fn):
    """Margin change of every adjacent swap (i, i+1), i < length-1; invalid positions get +inf. (B, n-1), n = longest input."""
    B = x.shape[0]
    n = max(2, int(lengths.max()))
    i = torch.arange(n - 1).expand(B, -1)
    seg, _ = _segments(x, i - (WIDTH - 1), 2 * WIDTH)
    pert = seg.clone()
    pert[..., WIDTH - 1], pert[..., WIDTH] = seg[..., WIDTH], seg[..., WIDTH - 1]
    p, pmask = _window_mask(model, i - (WIDTH - 1), WIDTH + 1)
    d = _local_delta(model, seg, pert, p, pmask, wd, embed_fn)
    valid = i < (lengths.unsqueeze(1) - 1)
    return torch.where(valid, d, torch.full_like(d, float("inf")))


def concrete_embed(model):
    def fn():
        e = model.embed.weight
        return model.tables(e, e)
    return fn


def abstract_embed(model, adj_table):
    def fn():
        lo, hi = model.boxes(torch.arange(model.embed.num_embeddings), adj_table)
        return model.tables(lo, hi)
    return fn


def base_terms(model, x, wd, bd, embed_fn):
    return model.window_terms(x, embed_fn(), wd).sum(-1) + bd


@torch.no_grad()
def exhaustive_correct(model, x, lengths, y, adj_table):
    """True where every string in {(TSwapPair,1),(TSubAdj,1)}(x) keeps the label (margin > 0)."""
    model.eval()
    return worst_margin(model, x, lengths, y, adj_table) > 0


def worst_margin(model, x, lengths, y, adj_table):
    """Exact minimum margin over {(TSwapPair,1),(TSubAdj,1)}(x); differentiable."""
    wd, bd = model.margin_weights(y)
    emb = concrete_embed(model)
    m0 = base_terms(model, x, wd, bd, emb)
    B = x.shape[0]
    inf = float("inf")
    ds = swap_deltas(model, x, lengths, wd, emb)

    K = adj_table.shape[1]
    n = max(2, int(lengths.max()))
    j = torch.arange(n).expand(B, -1)
    seg, _ = _segments(x, j - (WIDTH - 1), 2 * WIDTH - 1)
    p, pmask = _window_mask(model, j - (WIDTH - 1), WIDTH)
    sub_d = torch.full((B, n, K), inf)
    for k in range(K):
        repl = adj_table[x[:, :n], k]
        ok = (repl >= 0) & (j < lengths.unsqueeze(1))
        pert = seg.clone()
        pert[..., WIDTH - 1] = torch.where(ok, repl, seg[..., WIDTH - 1])
        d = _local_delta(model, seg, pert, p, pmask, wd, emb)
        sub_d[..., k] = torch.where(ok, d, torch.full_like(d, inf))
    ms = sub_d.amin(-1)

    pre = torch.cummin(ms, 1).values
    suf = torch.flip(torch.cummin(torch.flip(ms, [1]), 1).values, [1])
    i = torch.arange(n - 1)
    left_idx = i - WIDTH
    right_idx = i + WIDTH + 1
    far = torch.full((B, n - 1), inf)
    lm = left_idx >= 0
    far[:, lm] = torch.minimum(far[:, lm], pre[:, left_idx[lm]])
    rm = right_idx < n
    far[:, rm] = torch.minimum(far[:, rm], suf[:, right_idx[rm]])
    pair_far = ds + far

    span = 4 * WIDTH - 2
    seg2, _ = _segments(x, i.expand(B, -1) - 2 * (WIDTH - 1), span)
    p2, pmask2 = _window_mask(model, i.expand(B, -1) - 2 * (WIDTH - 1), span - WIDTH + 1)
    c = 2 * (WIDTH - 1)
    near = torch.full((B, n - 1), inf)
    swap_ok = i.expand(B, -1) < (lengths.unsqueeze(1) - 1)
    tabs = emb()
    w2 = _local_weights(model, p2, wd)
    t2 = model.window_terms(seg2, tabs, w2)
    for off in list(range(-(WIDTH - 1), 0)) + list(range(2, WIDTH + 1)):
        jj = i.expand(B, -1) + off
        jvalid = (jj >= 0) & (jj < lengths.unsqueeze(1)) & swap_ok
        orig_char = torch.gather(x, 1, jj.clamp(0, MAX_LEN - 1))
        for k in range(K):
            repl = adj_table[orig_char, k]
            ok = jvalid & (repl >= 0)
            pert = seg2.clone()
            pert[..., c], pert[..., c + 1] = seg2[..., c + 1], seg2[..., c]
            pert[..., c + off] = torch.where(ok, repl, pert[..., c + off])
            d = _local_delta(model, seg2, pert, p2, pmask2, wd, emb, tabs, w2, t2)
            near = torch.minimum(near, torch.where(ok, d, torch.full_like(d, inf)))

    worst = torch.stack([torch.zeros(B), ds.amin(1), ms.amin(1), pair_far.amin(1), near.amin(1)], 1).amin(1)
    return m0 + worst


@torch.no_grad()
def accuracy(model, x, y):
    model.eval()
    return (model(x).argmax(1) == y).float()


def a3t_search_loss(model, x, lengths, y, adj_table, lam):
    """(1 - lam) CE(x) + lam * max over z in {x} + swaps(x) of the interval CE under TSubAdj boxes."""
    ce = F.cross_entropy(model(x), y)
    if lam == 0:
        return ce
    wd, bd = model.margin_weights(y)
    emb = abstract_embed(model, adj_table)
    m0 = base_terms(model, x, wd, bd, emb)
    ds = swap_deltas(model, x, lengths, wd, emb)
    m_lb = m0 + torch.minimum(ds.amin(1), torch.zeros_like(m0))
    return (1 - lam) * ce + lam * F.softplus(-m_lb).mean()


def exact_search_loss(model, x, lengths, y, adj_table, lam):
    """(1 - lam) CE(x) + lam * CE at the exact worst case of {(TSwapPair,1),(TSubAdj,1)}(x)."""
    ce = F.cross_entropy(model(x), y)
    if lam == 0:
        return ce
    return (1 - lam) * ce + lam * F.softplus(-worst_margin(model, x, lengths, y, adj_table)).mean()


LOSSES = {"normal": a3t_search_loss, "a3t_search": a3t_search_loss, "exact_search": exact_search_loss}


def train(model, data, adj_table, method, epochs, batch_size, lr, seed, log=None, lam_max=1.0):
    x, lengths, y = data
    g = torch.Generator().manual_seed(seed)
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    steps = epochs * ((len(y) + batch_size - 1) // batch_size)
    step = 0
    for epoch in range(epochs):
        model.train()
        order = torch.randperm(len(y), generator=g)
        total = 0.0
        for s in range(0, len(y), batch_size):
            b = order[s: s + batch_size]
            lam = 0.0 if method == "normal" else lam_max * min(1.0, step / max(1, steps // 2))
            loss = LOSSES[method](model, x[b], lengths[b], y[b], adj_table, lam)
            opt.zero_grad()
            loss.backward()
            opt.step()
            total += float(loss) * len(b)
            step += 1
        if log:
            log({"epoch": epoch, "method": method, "mean_loss": total / len(y)})
    return model


def brute_force_correct(model, x_row, length, y, adj):
    """Reference: enumerate every string in the perturbation space (used by tests on short inputs)."""
    model.eval()
    base = x_row.tolist()
    variants = [list(base)]
    for i in range(length - 1):
        v = list(base)
        v[i], v[i + 1] = v[i + 1], v[i]
        variants.append(v)
    singles = list(variants)
    for v_i, v in enumerate(singles):
        swapped = set() if v_i == 0 else {v_i - 1, v_i}
        for j in range(length):
            if j in swapped:
                continue
            for c in adj[base[j]]:
                w = list(v)
                w[j] = c
                variants.append(w)
    with torch.no_grad():
        out = model(torch.tensor(variants)).argmax(1)
    return bool((out == y).all()), len(variants)


def data_paths(root):
    return {
        "train": os.path.join(root, "cache/datasets/glue-sst2/SST-2/train.tsv"),
        "dev": os.path.join(root, "cache/datasets/glue-sst2/SST-2/dev.tsv"),
        "test": os.path.join(root, "cache/repos/A3T-artifacts/dataset/sst2test.txt"),
        "keys": os.path.join(root, "cache/repos/A3T-artifacts/dataset/en.key"),
    }
