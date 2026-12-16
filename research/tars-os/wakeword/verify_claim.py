"""Independently verify Astra's P0-3: does the model fire on silence/tail alone?"""
import numpy as np, soundfile as sf
from openwakeword.model import Model

m = Model(wakeword_models=["data/hey_tars_v0.1.onnx"], inference_framework="onnx")

def load(p):
    x, sr = sf.read(str(p), dtype="float32", always_2d=False)
    if x.ndim > 1: x = x.mean(axis=1)
    return x, sr

def continuous_peak(x, sr, warm=2.0):
    """Continuous replay: prepend warm-up context, never reset mid-stream, keep max after warm-up."""
    m.reset()
    if sr != 16000:
        idx = np.linspace(0, len(x)-1, int(len(x)*16000/sr))
        x = np.interp(idx, np.arange(len(x)), x).astype(np.float32)
        sr = 16000
    best, t_best = 0.0, -1
    n_warm = int(warm * sr)
    for i in range(0, max(1, len(x)-1280), 1280):
        s = m.predict((x[i:i+1280]*32767).astype(np.int16))
        v = float(list(s.values())[0])
        if i >= n_warm and v > best:
            best, t_best = v, i/sr
    return best, t_best

noise, nsr = load("data/neg_noise/p3_noise_full.wav")
print("clip                         peak score (after 2 s warm-up)")
for name in ("w_00", "w_24", "w_25", "w_26"):
    x, sr = load(f"data/pos_real/{name}.wav")
    full, _ = continuous_peak(x, sr)
    # replace the first 2.05 s with room tone: keep only the tail
    n = int(2.05*sr)
    tail_x = np.concatenate([np.resize(noise, n).astype(np.float32), x[n:]]) if len(x) > n else np.resize(noise, len(x))
    tail, _ = continuous_peak(tail_x, sr)
    print(f"  {name}  full={full:.4f}   first-2.05s-replaced-by-noise={tail:.4f}")
