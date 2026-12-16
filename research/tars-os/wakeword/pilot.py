#!/usr/bin/env python3
"""Bounded pilot for the "Hey TARS" wake word, per Astra's pre-flight review.

Fixes the four defects that invalidated attempt 1:
  1. matched window construction (same offset/gain/background distribution for both classes)
  2. source-disjoint splits (held-out *recordings*, not held-out augmentations)
  3. anti-aliased 48->16 kHz resampling (scipy resample_poly, not np.interp)
  4. evaluation by continuous runtime replay with warm-up, counting distinct events

Usage:  python pilot.py prepare | train --window {orig,matched} --neg {local,acav} | eval --model PATH
"""
from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

SR = 16000
WIN = int(2.0 * SR)
ROOT = Path(__file__).parent / "data"
PILOT = ROOT / "pilot"
FEAT = PILOT / "feat"
HOLDOUT_REAL = set(range(24, 30))
HOLDOUT_GEN = set(range(500, 600))


def load16(p) -> np.ndarray:
    x, sr = sf.read(str(p), dtype="float32", always_2d=False)
    if x.ndim > 1:
        x = x.mean(axis=1)
    if sr != SR:
        x = resample_poly(x, SR, sr).astype(np.float32)   # anti-aliased
    return x


def trim(x, pad=0.10):
    env = np.convolve(np.abs(x), np.ones(320) / 320, mode="same")
    idx = np.where(env > 0.01)[0]
    if idx.size == 0:
        return x
    return x[max(0, idx[0] - int(pad * SR)):min(len(x), idx[-1] + int(pad * SR))]


def window(x, rng, matched=True, noise=None):
    """Place a clip in a 2 s window. With matched=True both classes draw offsets from the
    SAME distribution; with matched=False positives are right-aligned and negatives
    left-aligned (reproducing attempt 1's shortcut)."""
    if len(x) > WIN:
        a = rng.randrange(0, len(x) - WIN)
        x = x[a:a + WIN]
    pad = WIN - len(x)
    if matched:
        off = rng.randrange(0, pad + 1) if pad else 0
    else:
        off = pad if pad else 0        # right-align (what positives did in attempt 1)
    out = np.zeros(WIN, dtype=np.float32)
    out[off:off + len(x)] = x
    if noise is not None and rng.random() < 0.5:
        snr = rng.uniform(15, 25)
        n = np.resize(noise, WIN)
        sp = np.sqrt(np.mean(out ** 2) + 1e-12)
        npow = np.sqrt(np.mean(n ** 2) + 1e-12)
        out = np.clip(out + n * ((sp / (10 ** (snr / 20))) / npow), -1, 1)
    g = rng.uniform(-6, 3)
    return np.clip(out * (10 ** (g / 20)), -1, 1)


def featurise(clips, tag):
    from openwakeword.utils import AudioFeatures
    af = AudioFeatures(inference_framework="onnx")
    arr = np.stack([(c * 32767).astype(np.int16) for c in clips])
    emb = af.embed_clips(arr, batch_size=32, ncpu=2).astype(np.float32)
    print(f"  {tag}: {emb.shape}", flush=True)
    return emb


def sources():
    real = sorted((ROOT / "pos_real").glob("w_*.wav"))
    train_real = [p for p in real if int(p.stem.split("_")[1]) not in HOLDOUT_REAL]
    gen = sorted((PILOT / "pos_exact").glob("pos_*.wav"))
    train_gen = [p for p in gen if int(p.stem.split("_")[1]) not in HOLDOUT_GEN]
    negs = {
        "speech": sorted((ROOT / "neg_speech").glob("s_*.wav")),
        "tars": sorted((PILOT / "neg_tars").glob("nt_*.wav"))[:15],
        "tts": sorted((ROOT / "neg_tts_other").glob("*.aiff")),
        "libri": sorted((ROOT / "neg_libri").glob("*.flac"))[:200],
    }
    return train_real, train_gen, negs


def prepare(args):
    FEAT.mkdir(parents=True, exist_ok=True)
    rng = random.Random(11)
    noise = load16(ROOT / "neg_noise/p3_noise_full.wav")
    train_real, train_gen, negs = sources()

    for mode in ("matched", "orig"):
        pos_clips, pos_groups = [], []
        for p in train_real + train_gen:
            x = trim(load16(p))
            if len(x) < 2000:
                continue
            for _ in range(6):
                pos_clips.append(window(x, rng, matched=(mode == "matched"), noise=noise))
                pos_groups.append(p.name)
        neg_clips, neg_groups = [], []
        for kind, files in negs.items():
            for p in files:
                x = trim(load16(p))
                if len(x) < 1000:
                    continue
                for _ in range(4):
                    # negatives always left-aligned in "orig" mode, matching mode draws like positives
                    neg_clips.append(window(x, rng, matched=(mode == "matched"), noise=noise))
                    neg_groups.append(f"{kind}:{p.name}")
        # pure noise windows
        for _ in range(150):
            a = rng.randrange(0, max(1, len(noise) - WIN))
            neg_clips.append(noise[a:a + WIN])
            neg_groups.append("noise")
        print(f"{mode}: pos {len(pos_clips)} neg {len(neg_clips)}", flush=True)
        np.savez(FEAT / f"{mode}.npz",
                 pos=featurise(pos_clips, f"{mode} pos"),
                 neg=featurise(neg_clips, f"{mode} neg"),
                 pos_groups=np.array(pos_groups), neg_groups=np.array(neg_groups))


def train(args):
    import torch
    import torch.nn as nn
    torch.manual_seed(5); np.random.seed(5)
    d = np.load(FEAT / f"{args.window}.npz", allow_pickle=True)
    pos, neg = d["pos"], d["neg"]
    if args.neg == "acav":
        a = np.load(ROOT / "negatives/acav.npy", mmap_mode="r")
        idx = np.random.choice(a.shape[0], 25000, replace=False)
        acav = np.stack([np.asarray(a[i], dtype=np.float32) for i in idx])
        neg = np.concatenate([neg, acav])
        print(f"acav added: {acav.shape}")
    print(f"train: pos {pos.shape} neg {neg.shape}")

    class Net(nn.Module):
        def __init__(s, h=64):
            super().__init__()
            s.net = nn.Sequential(
                nn.Flatten(), nn.Linear(16 * 96, h), nn.LayerNorm(h), nn.ReLU(), nn.Dropout(0.2),
                nn.Linear(h, h // 2), nn.LayerNorm(h // 2), nn.ReLU(),
                nn.Linear(h // 2, 1))
        def forward(s, x): return s.net(x)
        # sigmoid applied at export only

    m = Net()
    opt = torch.optim.Adam(m.parameters(), lr=1e-4, weight_decay=1e-4)
    lossf = nn.BCEWithLogitsLoss()
    P, N = torch.from_numpy(pos), torch.from_numpy(neg)
    BS_P, BS_N = 32, 128
    steps = 600
    for step in range(steps):
        pi = torch.randint(0, len(P), (BS_P,))
        ni = torch.randint(0, len(N), (BS_N,))
        xb = torch.cat([P[pi], N[ni]])
        yb = torch.cat([torch.ones(BS_P, 1), torch.zeros(BS_N, 1)])
        opt.zero_grad()
        loss = lossf(m(xb), yb)
        loss.backward(); opt.step()
        if step % 150 == 0:
            print(f"  step {step:4d} loss {loss.item():.4f}", flush=True)

    out = FEAT / f"hey_tars_{args.window}_{args.neg}.onnx"

    class Export(nn.Module):
        def __init__(s, mm): super().__init__(); s.m = mm; s.sig = nn.Sigmoid()
        def forward(s, x): return s.sig(s.m(x))

    torch.onnx.export(Export(m).eval(), torch.zeros(1, 16, 96), str(out),
                      input_names=["input"], output_names=["output"], opset_version=13, dynamo=False)
    print("exported", out)


def eval_model(args):
    from openwakeword.model import Model
    m = Model(wakeword_models=[args.model], inference_framework="onnx")

    def peak(x):
        m.reset()
        best = 0.0
        n_warm = int(2.0 * SR)
        for i in range(0, max(1, len(x) - 1280), 1280):
            v = float(list(m.predict((x[i:i + 1280] * 32767).astype(np.int16)).values())[0])
            if i >= n_warm:
                best = max(best, v)
        return best

    def rate(label, files):
        if not files:
            return
        sc = [peak(load16(p)) for p in files]
        print(f"  {label:34s} n={len(sc):3d} fire@0.5={np.mean([s >= 0.5 for s in sc]):6.1%} "
              f"mean={np.mean(sc):.3f}")

    # confusers built with the SAME voice/prosody as positives (Astra's requirement)
    conf = sorted((PILOT / "confusers").glob("conf_*.wav"))
    gen_hold = [p for p in sorted((PILOT / "pos_exact").glob("pos_*.wav"))
                if int(p.stem.split("_")[1]) in HOLDOUT_GEN]
    real_hold = sorted((ROOT / "pos_real").glob("w_2[4-9].wav"))

    print("RECALL (must be high)")
    rate("held-out REAL owner clips", real_hold)
    rate("held-out generated 'Hey TARS'", gen_hold[:100])
    print("REJECTION (must be low)")
    rate("confusers (Hey/TARS/Hey Tom/...)", conf)
    rate("TARS voice, ordinary sentences", sorted((PILOT / "neg_tars").glob("nt_*.wav"))[15:])
    rate("owner's other sentences", sorted((ROOT / "neg_speech").glob("s_*.wav")))
    rate("LibriSpeech (unseen sources)", sorted((ROOT / "neg_libri").glob("*.flac"))[200:320])

    noise = load16(ROOT / "neg_noise/p3_noise_full.wav")
    events, prev = 0, False
    m.reset()
    for i in range(0, len(noise) - 1280, 1280):
        v = float(list(m.predict((noise[i:i + 1280] * 32767).astype(np.int16)).values())[0])
        on = v >= 0.5
        if on and not prev:
            events += 1
        prev = on
    hours = len(noise) / SR / 3600
    print(f"  room noise (continuous): {events} events in {len(noise)/SR/60:.1f} min "
          f"= {events/max(hours,1e-9):.0f}/hour")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("prepare")
    t = sub.add_parser("train")
    t.add_argument("--window", choices=["orig", "matched"], required=True)
    t.add_argument("--neg", choices=["local", "acav"], required=True)
    e = sub.add_parser("eval")
    e.add_argument("--model", required=True)
    a = ap.parse_args()
    {"prepare": prepare, "train": train, "eval": eval_model}[a.cmd](a)
