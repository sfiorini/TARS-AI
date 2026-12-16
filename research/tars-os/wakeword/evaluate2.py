#!/usr/bin/env python3
"""Evaluate through the REAL runtime (openWakeWord sliding-window inference)."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import soundfile as sf
from openwakeword.model import Model

SR = 16000
ROOT = Path(__file__).parent / "data"
m = Model(wakeword_models=[str(ROOT / "hey_tars_v0.1.onnx")], inference_framework="onnx")


def load16(p):
    x, sr = sf.read(str(p), dtype="float32", always_2d=False)
    if x.ndim > 1:
        x = x.mean(axis=1)
    if sr != SR:
        idx = np.linspace(0, len(x) - 1, int(len(x) * SR / sr))
        x = np.interp(idx, np.arange(len(x)), x).astype(np.float32)
    return x


def peak_score(x):
    m.reset()
    best = 0.0
    for i in range(0, max(1, len(x) - 1280), 1280):
        s = m.predict((x[i:i + 1280] * 32767).astype(np.int16))
        best = max(best, float(list(s.values())[0]))
    return best


def report(label, files, expect_hit):
    if not files:
        return None
    sc = [peak_score(load16(p)) for p in files]
    hit = sum(1 for s in sc if s >= 0.5)
    print(f"{label:42s} n={len(files):3d}  hits={hit:3d}  "
          f"rate={hit/len(files):5.1%}  max={max(sc):.3f} min={min(sc):.3f}")
    return hit / len(files)


print("=== d'prime table (threshold 0.5) ===")
report("real owner clips (TRAINED)", sorted(ROOT.glob("pos_real/w_0*.wav")) +
       sorted(ROOT.glob("pos_real/w_1*.wav")), True)
report("real owner clips (HELD OUT w24-w29)", sorted(ROOT.glob("pos_real/w_2[4-9].wav")), True)
report("TARS Piper voice saying the phrase", sorted(ROOT.glob("pos_tars/p_*.wav"))[:40], True)
print()
report("NEG: TARS voice saying other text", sorted(ROOT.glob("neg_tars/n_*.wav")), False)
report("NEG: owner's other sentences", sorted(ROOT.glob("neg_speech/s_*.wav")), False)
report("NEG: other synthetic voices", sorted(ROOT.glob("neg_tts_other/*.aiff")), False)
libri = sorted(ROOT.glob("neg_libri/*.flac"))[:120]
report("NEG: LibriSpeech human speech", libri, False)

noise = load16(ROOT / "neg_noise/p3_noise_full.wav")
sc = [peak_score(noise[i:i + SR * 2]) for i in range(0, len(noise) - SR * 2, SR)]
fa = sum(1 for s in sc if s >= 0.5)
hours = (len(noise) / SR) / 3600
print(f"{'NEG: room noise (2 s hops)':42s} n={len(sc):3d}  hits={fa:3d}  "
      f"= {fa/max(hours,1e-9):.1f} false accepts/hour")
