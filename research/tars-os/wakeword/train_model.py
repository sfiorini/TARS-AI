#!/usr/bin/env python3
"""Train a small classifier on openWakeWord embedding features and export to ONNX
in the shape the runtime expects: input (1,16,96) float32 -> output (1,1) float32."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn

ROOT = Path(__file__).parent / "data"
torch.manual_seed(7)
np.random.seed(7)


class Net(nn.Module):
    def __init__(self, hidden=128):
        super().__init__()
        self.net = nn.Sequential(
            nn.Flatten(),
            nn.Linear(16 * 96, hidden), nn.ReLU(), nn.Dropout(0.2),
            nn.Linear(hidden, hidden // 2), nn.ReLU(), nn.Dropout(0.2),
            nn.Linear(hidden // 2, 1),
        )

    def forward(self, x):
        return self.net(x)


def main():
    pos = np.load(ROOT / "features" / "pos.npy")
    neg = np.load(ROOT / "features" / "neg.npy")
    X = np.concatenate([pos, neg]).astype(np.float32)
    y = np.concatenate([np.ones(len(pos)), np.zeros(len(neg))]).astype(np.float32)
    idx = np.random.permutation(len(X))
    X, y = X[idx], y[idx]
    n_val = len(X) // 6
    Xtr, ytr, Xva, yva = X[n_val:], y[n_val:], X[:n_val], y[:n_val]

    model = Net()
    opt = torch.optim.Adam(model.parameters(), lr=1e-3, weight_decay=1e-4)
    lossf = nn.BCEWithLogitsLoss(pos_weight=torch.tensor([len(neg) / len(pos)]))
    Xtr_t = torch.from_numpy(Xtr); ytr_t = torch.from_numpy(ytr).unsqueeze(1)
    Xva_t = torch.from_numpy(Xva); yva_t = torch.from_numpy(yva).unsqueeze(1)

    best = (1e9, None)
    for epoch in range(120):
        model.train()
        perm = torch.randperm(len(Xtr_t))
        for i in range(0, len(perm), 64):
            b = perm[i:i + 64]
            opt.zero_grad()
            loss = lossf(model(Xtr_t[b]), ytr_t[b])
            loss.backward(); opt.step()
        model.eval()
        with torch.no_grad():
            vl = nn.functional.binary_cross_entropy_with_logits(model(Xva_t), yva_t).item()
        if vl < best[0]:
            best = (vl, {k: v.clone() for k, v in model.state_dict().items()})
    model.load_state_dict(best[1])
    model.eval()
    print(f"best val loss {best[0]:.4f}")

    # threshold sweep on validation set
    with torch.no_grad():
        scores = torch.sigmoid(model(Xva_t)).squeeze(1).numpy()
    pos_s, neg_s = scores[yva == 1], scores[yva == 0]
    print(f"{'thr':>5} {'recall':>7} {'fa':>7}")
    for th in (0.3, 0.5, 0.7, 0.8, 0.9, 0.95):
        print(f"{th:5.2f} {(pos_s>=th).mean():7.1%} {(neg_s>=th).mean():7.1%}")

    out = ROOT / "hey_tars_v0.1.onnx"

    class Export(nn.Module):
        """Wrap with Sigmoid so the ONNX emits probabilities in [0,1], which is what
        openWakeWord's runtime thresholds expect."""
        def __init__(self, m):
            super().__init__()
            self.m = m
            self.sig = nn.Sigmoid()

        def forward(self, x):
            return self.sig(self.m(x))

    export_model = Export(model).eval()
    dummy = torch.zeros(1, 16, 96, dtype=torch.float32)
    torch.onnx.export(export_model, dummy, str(out), input_names=["input"],
                      output_names=["output"], opset_version=13, dynamo=False)
    print("exported", out, out.stat().st_size // 1024, "KB")
    (ROOT / "hey_tars_v0.1.json").write_text(json.dumps(
        {"name": "hey_tars", "version": "v0.1", "phrase": "hey tars",
         "input": [1, 16, 96], "threshold_suggest": 0.5}, indent=2))


if __name__ == "__main__":
    main()
