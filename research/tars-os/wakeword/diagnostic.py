"""Tail/silence test on the honest pilot model + speaker-dependence probe."""
import numpy as np, soundfile as sf
from openwakeword.model import Model
from scipy.signal import resample_poly
import subprocess, sys

M = sys.argv[1]
m = Model(wakeword_models=[M], inference_framework="onnx")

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
print("REAL held-out clips — is it the phrase or the tail?")
for name in ("w_24", "w_25", "w_26", "w_27", "w_28", "w_29"):
    x = load(f"data/pos_real/{name}.wav")
    full = peak(x)
    n = int(2.05*16000)
    tail = peak(np.concatenate([np.resize(noise, n), x[n:]])) if len(x) > n else -1
    head = peak(np.concatenate([x[:n], np.resize(noise, max(0, len(x)-n))]))
    print(f"  {name}: full={full:.3f}  first-2.05s=noise -> {tail:.3f}  last-2.05s=noise -> {head:.3f}")

print("\nSPEAKER probe: same phrase, other voices (should ideally still fire)")
for phrase, tag in (("Hey TARS", "tars"), ):
    for ls in (0.92, 1.0):
        p = f"/tmp/probe_{tag}_{ls}.wav"
        subprocess.run([sys.executable, "-m", "piper", "-m", "voices/TARS.onnx", "-f", p,
                        "--length-scale", str(ls)], input=phrase.encode(), capture_output=True)
        try: print(f"  TARS piper ls={ls}: {peak(load(p)):.3f}")
        except Exception as e: print("  probe failed", e)
