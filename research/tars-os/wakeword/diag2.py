import numpy as np, soundfile as sf
from openwakeword.model import Model
from scipy.signal import resample_poly

m = Model(wakeword_models=["data/pilot/feat/hey_tars_matched_acav.onnx"], inference_framework="onnx")

def load(p):
    x, sr = sf.read(str(p), dtype="float32", always_2d=False)
    if x.ndim > 1: x = x.mean(axis=1)
    if sr != 16000: x = resample_poly(x, 16000, sr).astype(np.float32)
    return x

def peak(x):
    m.reset(); best = 0.0; nw = int(2.0*16000)
    for i in range(0, max(1, len(x)-1280), 1280):
        v = float(list(m.predict((x[i:i+1280]*32767).astype(np.int16)).values())[0])
        if i >= nw: best = max(best, v)
    return best

noise = load("data/neg_noise/p3_noise_full.wav")
for name in ("w_24", "w_25", "w_26"):
    x = load(f"data/pos_real/{name}.wav")
    # locate the loudest speech region
    env = np.convolve(np.abs(x), np.ones(480)/480, mode="same")
    thr = np.percentile(env, 92)
    idx = np.where(env > thr)[0]
    a, b = idx[0]/16000, idx[-1]/16000
    print(f"{name}: len {len(x)/16000:.2f}s  loud region {a:.2f}-{b:.2f}s")
    for cut in (2.6, 2.9, 3.2):
        n = int(cut*16000)
        if n >= len(x):
            continue
        only_silence = np.concatenate([np.resize(noise, n), x[n:]])
        print(f"   everything before {cut:.1f}s replaced by noise -> {peak(only_silence):.3f}")
    # pure silence of the same length as the clip
    print(f"   pure noise, same length                 -> {peak(np.resize(noise, len(x))):.3f}")
