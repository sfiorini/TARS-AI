#!/usr/bin/env python3
"""Build openWakeWord feature tensors for a custom "Hey TARS" model.

Every example is a 2.0 s window -> (16, 96) frames, the shape the runtime expects.

Positives:
  data/pos_real   the owner's 30 real recordings (the voice the robot must actually hear)
  data/pos_tars   the REAL TARS Piper voice (TARS.onnx) saying the phrase
  data/pos_synth  macOS voices (extra spectral diversity only)

Negatives:
  data/neg_tars    the REAL TARS voice saying ordinary sentences  <- prevents self-trigger
  data/neg_speech  the owner's other sentences                    <- same speaker, wrong words
  data/neg_tts_other  unrelated synthetic voices
  data/neg_libri   real human speech (LibriSpeech dev-clean subset)
  data/neg_noise   the robot's own room noise
"""
from __future__ import annotations

import argparse
import random
from pathlib import Path

import numpy as np
import soundfile as sf
from openwakeword.utils import AudioFeatures

SR = 16000
WIN = int(2.0 * SR)
ROOT = Path(__file__).parent / "data"
HOLDOUT_REAL = set(range(24, 30))          # w_24..w_29 never used in training


def load_16k(path: Path) -> np.ndarray:
    x, sr = sf.read(str(path), dtype="float32", always_2d=False)
    if x.ndim > 1:
        x = x.mean(axis=1)
    if sr != SR:
        idx = np.linspace(0, len(x) - 1, int(len(x) * SR / sr))
        x = np.interp(idx, np.arange(len(x)), x).astype(np.float32)
    return x


def trim(x, pad=0.12):
    env = np.convolve(np.abs(x), np.ones(320) / 320, mode="same")
    idx = np.where(env > 0.01)[0]
    if idx.size == 0:
        return x
    return x[max(0, idx[0] - int(pad * SR)):min(len(x), idx[-1] + int(pad * SR))]


def place(x, offset):
    out = np.zeros(WIN, dtype=np.float32)
    x = x[:WIN]
    if offset + len(x) > WIN:
        offset = WIN - len(x)
    out[offset:offset + len(x)] = x
    return out


def aug_gain(x, db):
    return np.clip(x * (10 ** (db / 20)), -1, 1)


def aug_noise(x, noise, snr_db):
    n = np.resize(noise, len(x))
    sp = np.sqrt(np.mean(x ** 2) + 1e-12)
    npow = np.sqrt(np.mean(n ** 2) + 1e-12)
    return np.clip(x + n * ((sp / (10 ** (snr_db / 20))) / npow), -1, 1)


def aug_tempo(x, f):
    idx = np.linspace(0, len(x) - 1, int(len(x) / f))
    return np.interp(idx, np.arange(len(x)), x).astype(np.float32)


def files(d, pats):
    out = []
    for p in pats:
        out += sorted(d.glob(p))
    return out


def build_positives(rng, noise, include_holdout):
    clips = []
    real = files(ROOT / "pos_real", ["w_*.wav"])
    if not include_holdout:
        real = [p for p in real if int(p.stem.split("_")[1]) not in HOLDOUT_REAL]
    sources = [(p, True) for p in real]
    sources += [(p, False) for p in files(ROOT / "pos_tars", ["*.wav"])]
    sources += [(p, False) for p in files(ROOT / "pos_synth", ["*.aiff"])]
    for path, _ in sources:
        x = trim(load_16k(path))
        if len(x) < 2000:
            continue
        for off in (WIN - len(x) if len(x) < WIN else 0,
                    max(0, WIN - len(x) - int(0.25 * SR)),
                    max(0, WIN - len(x) - int(0.5 * SR))):
            base = place(x, off)
            clips += [base,
                      aug_gain(base, rng.uniform(-6, 3)),
                      place(aug_tempo(x, rng.uniform(0.9, 1.1)), off),
                      aug_noise(base, noise, rng.uniform(8, 25))]
    return clips


def build_negatives(rng, noise):
    clips = []
    for p in files(ROOT / "neg_tars", ["*.wav"]):          # robot's own voice: highest priority
        x = trim(load_16k(p))
        for off in (0, WIN // 3, WIN // 2):
            if len(x) > 800:
                clips.append(place(x[off:], 0))
                clips.append(aug_noise(place(x[off:], 0), noise, rng.uniform(12, 25)))
    for p in files(ROOT / "neg_speech", ["s_*.wav"]):      # owner, wrong words
        x = trim(load_16k(p))
        for off in (0, WIN // 4, WIN // 2):
            if len(x) > WIN // 2:
                clips.append(place(x[off:], 0))
    for p in files(ROOT / "neg_tts_other", ["*.aiff", "*.wav"]):
        x = trim(load_16k(p))
        if len(x) > 1000:
            clips.append(place(x, 0))
    for p in files(ROOT / "neg_libri", ["*.flac"])[:400]:
        x = trim(load_16k(p))
        if len(x) > WIN // 2:
            clips.append(place(x, rng.choice([0, WIN // 4])))
    for _ in range(120):                                   # pure room noise
        a = rng.randrange(0, max(1, len(noise) - WIN))
        clips.append(np.clip(aug_gain(noise[a:a + WIN], rng.uniform(-10, 0)), -1, 1))
    return clips


def featurise(clips, tag):
    af = AudioFeatures(inference_framework="onnx")
    arr = np.stack([(c * 32767).astype(np.int16) for c in clips])
    emb = af.embed_clips(arr, batch_size=32, ncpu=2)
    print(f"{tag}: {emb.shape}")
    return emb.astype(np.float32)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--holdout-only", action="store_true",
                    help="featurise the held-out real clips for evaluation")
    a = ap.parse_args()
    rng = random.Random(a.seed)
    np.random.seed(a.seed)
    noise = load_16k(next((ROOT / "neg_noise").glob("*.wav")))
    out = ROOT / "features"
    out.mkdir(exist_ok=True)

    if a.holdout_only:
        hold = [p for p in files(ROOT / "pos_real", ["w_*.wav"])
                if int(p.stem.split("_")[1]) in HOLDOUT_REAL]
        clips = [place(trim(load_16k(p)), 0) for p in hold]
        np.save(out / "holdout_pos.npy", featurise(clips, "holdout_pos"))
        return

    pos = build_positives(rng, noise, include_holdout=False)
    neg = build_negatives(rng, noise)
    print(f"positives {len(pos)}  negatives {len(neg)}")
    np.save(out / "pos.npy", featurise(pos, "pos"))
    np.save(out / "neg.npy", featurise(neg, "neg"))
    print("saved", out)


if __name__ == "__main__":
    main()
