#!/usr/bin/env python3
"""Honest evaluation of the trained wake-word classifier.

  * recall on the 6 REAL owner clips held out of training entirely (w_24..w_29)
  * false-accepts per hour on the full 3-minute room recording (not the training slices)
  * scores for the owner's 10 ordinary sentences (same speaker, wrong words)
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import onnxruntime as ort
import soundfile as sf
from openwakeword.utils import AudioFeatures

SR = 16000
WIN = int(2.0 * SR)
ROOT = Path(__file__).parent / "data"
sess = ort.InferenceSession(str(ROOT / "hey_tars_v0.1.onnx"), providers=["CPUExecutionProvider"])
af = AudioFeatures(inference_framework="onnx")


def load16(p):
    x, sr = sf.read(str(p), dtype="float32", always_2d=False)
    if x.ndim > 1:
        x = x.mean(axis=1)
    if sr != SR:
        idx = np.linspace(0, len(x) - 1, int(len(x) * SR / sr))
        x = np.interp(idx, np.arange(len(x)), x).astype(np.float32)
    return x


def score(clips):
    arr = np.stack([(c * 32767).astype(np.int16) for c in clips])
    emb = af.embed_clips(arr, batch_size=32, ncpu=2).astype(np.float32)
    # fixed batch of 1, matching what the runtime feeds
    return np.array([sess.run(None, {"input": e[None, ...]})[0].reshape(-1)[0]
                     for e in emb], dtype=np.float32)


def place(x, off=0):
    out = np.zeros(WIN, dtype=np.float32)
    x = x[:WIN]
    off = min(off, WIN - len(x))
    out[off:off + len(x)] = x
    return out


# ---- recall on held-out real clips
hold = sorted(ROOT.glob("pos_real/w_2[4-9].wav"))
scores = score([place(load16(p)) for p in hold])
print("held-out real clips (never trained on):")
for p, s in zip(hold, scores):
    print(f"   {p.name}  score {s:6.3f}  {'HIT' if s >= 0.5 else 'MISS'}")
print(f"   recall @0.5: {(scores>=0.5).mean():.0%}   @0.9: {(scores>=0.9).mean():.0%}")

# ---- false accepts per hour on the full room recording
noise_path = Path.home() / "Projects" / "TARS-AI" / "research" / "tars-os"
noise = load16(Path("/tmp/p3_noise_home.wav")) if Path("/tmp/p3_noise_home.wav").exists() else None
if noise is None:
    src = ROOT / "neg_noise"
    cand = list(src.glob("*.wav"))
    noise = load16(cand[0]) if cand else np.zeros(WIN, dtype=np.float32)
n_win = max(1, (len(noise) - WIN) // (WIN // 2))
wins = [noise[i * (WIN // 2): i * (WIN // 2) + WIN] for i in range(n_win)]
wins = [w for w in wins if len(w) == WIN]
ns = score(wins)
hours = (len(noise) / SR) / 3600
for th in (0.5, 0.8, 0.9, 0.95):
    fa = int((ns >= th).sum())
    print(f"room noise: th {th:.2f} -> {fa} windows over {len(noise)/SR/60:.1f} min "
          f"= {fa/max(hours,1e-9):6.1f} false accepts/hour")

# ---- owner's ordinary sentences (same speaker, wrong words)
sent = sorted((ROOT / "neg_speech").glob("s_*.wav"))
ss = score([place(load16(p)) for p in sent])
print(f"owner's 10 ordinary sentences: max score {ss.max():.3f}, "
      f"{int((ss>=0.5).sum())} above 0.5")
