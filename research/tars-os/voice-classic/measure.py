#!/usr/bin/env python3
"""Classic DSP profile vs real SoX oracle (Pi, bounded).

Same raw Piper TARS outputs (p3c speaker-0 raws, the old fork's
speaker) through:
  (a) real SoX chain: sox in.wav out.wav pitch -50
      flanger 5 3 0 70 0.4 triangle 25 quad gain -n -3
  (b) ffmpeg offline with build_filtergraph(classic cfg) at several
      limiter ceilings (tuning sweep, dataclasses.replace)
  (c) production persistent pipe FfmpegDspChain at the shipped cfg
Per clip: duration, sample peak, RMS, LUFS/TP (loudnorm), and
waveform similarity vs (a) after 48 kHz alignment (FFT xcorr lag):
Pearson r and mean-abs-difference on the overlap.
Output: ~/tars-spike/voice-classic/results.json (+ stdout tables).
WAVs stay in /tmp (only the JSON is kept in ~/tars-spike).
"""
import json
import re
import subprocess
import sys
import wave
from dataclasses import replace
from pathlib import Path

import numpy as np

BASE = Path.home() / "tars-spike" / "p3c" / "out"
OUT = Path.home() / "tars-spike" / "voice-classic"
TMP = Path("/tmp/voice_classic_measure")
OUT.mkdir(parents=True, exist_ok=True)
TMP.mkdir(parents=True, exist_ok=True)
LIMITERS = [0.708, 0.78]


def loudnorm(path: Path) -> dict:
    t = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path),
                        "-af", "loudnorm=I=-16:TP=-1.5:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True,
                       timeout=120).stderr
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", t, re.S)
    d = json.loads(m.group(0))
    return {"lufs": float(d["input_i"]), "tp": float(d["input_tp"])}


def read_wav(path: Path):
    with wave.open(str(path), "rb") as wf:
        assert wf.getnchannels() == 1 and wf.getsampwidth() == 2, path
        rate = wf.getframerate()
        n = wf.getnframes()
        pcm = wf.readframes(n)
    return np.frombuffer(pcm, dtype="<i2").astype(np.float64) / 32768.0, rate


def stats_of(path: Path) -> dict:
    x, rate = read_wav(path)
    ln = loudnorm(path)
    return {"dur_s": round(len(x) / rate, 3),
            "peak": round(float(np.max(np.abs(x))), 4) if len(x) else 0.0,
            "rms": round(float(np.sqrt(np.mean(x ** 2))), 5) if len(x) else 0.0,
            "lufs": ln["lufs"], "tp": ln["tp"]}


def median_stats(rows: list[dict]) -> dict:
    finite = [r["lufs"] for r in rows if np.isfinite(r["lufs"])]
    return {"n": len(rows), "finite_lufs": len(finite),
            "median_lufs": round(float(np.median(finite)), 2) if finite else None,
            "median_peak": round(float(np.median([r["peak"] for r in rows])), 4),
            "max_peak": round(max(r["peak"] for r in rows), 4),
            "median_rms": round(float(np.median([r["rms"] for r in rows])), 5),
            "median_dur_s": round(float(np.median([r["dur_s"] for r in rows])), 3),
            "tp_max": round(max(r["tp"] for r in rows), 2)}


def align_similarity(a: np.ndarray, b: np.ndarray) -> dict:
    """Pearson + MAD of b vs a at the FFT-xcorr best lag (overlap)."""
    if len(a) < 100 or len(b) < 100:
        return {"r": None, "mad": None, "lag_ms": None}
    n = int(len(a) + len(b))
    fa = np.fft.rfft(a, n)
    fb = np.fft.rfft(b, n)
    xcorr = np.fft.irfft(fb * np.conj(fa), n)  # xcorr[k] = sum_t a[t]*b[t+k]
    lags_all = np.arange(n)
    lags_all[lags_all >= n // 2] -= n  # circular index -> signed lag
    limit = 24000  # +/-0.5 s at 48 kHz (inputs are 48k)
    mask = np.abs(lags_all) <= limit
    lag = int(lags_all[mask][int(np.argmax(xcorr[mask]))])
    if lag >= 0:
        aa, bb = a[:len(b) - lag] if lag < len(b) else a[:0], b[lag:]
    else:
        aa, bb = a[-lag:], b[:len(a) + lag]
    m = min(len(aa), len(bb))
    aa, bb = aa[:m], bb[:m]
    if m < 100 or np.std(aa) == 0 or np.std(bb) == 0:
        return {"r": None, "mad": None, "lag_ms": round(lag / 48.0, 2)}
    r = float(np.corrcoef(aa, bb)[0, 1])
    mad = float(np.mean(np.abs(aa - bb)))
    return {"r": round(r, 4), "mad": round(mad, 5),
            "lag_ms": round(lag / 48.0, 2)}


def to48(src: Path, dst: Path) -> None:
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                    "-i", str(src), "-ar", "48000", "-ac", "1", str(dst)],
                   check=True, timeout=120)


def main() -> int:
    sys.path.insert(0, str(Path.home() / "tars-os-test" / "src"))
    from tarsos.tts import FfmpegDspChain, build_filtergraph, load_dsp_config

    classic = load_dsp_config(Path.home() / "tars-os-test" / "models"
                              / "tars_dsp_classic.toml")
    corpora = {"s1b30": sorted(BASE.glob("sp0_s1b30_raw_*.wav")),
               "natural6": sorted(BASE.glob("sp0_natural6_raw_*.wav"))}
    for name, files in corpora.items():
        assert files, name
    print("graph classic:", build_filtergraph(classic), flush=True)
    print("corpus:", {k: len(v) for k, v in corpora.items()}, flush=True)
    results: dict = {"host": __import__("os").uname().nodename,
                     "corpus": {k: len(v) for k, v in corpora.items()},
                     "sox_oracle": {}, "ffmpeg_offline": {}, "prodpipe": {}}

    # (a) SoX oracle (per clip), resampled to 48k for similarity.
    sox48: dict[str, Path] = {}
    for cname, files in corpora.items():
        rows = []
        for i, raw in enumerate(files):
            out = TMP / f"sox_{cname}_{i:02d}.wav"
            subprocess.run(["sox", str(raw), str(out), "pitch", "-50",
                            "flanger", "5", "3", "0", "70", "0.4",
                            "triangle", "25", "quad", "gain", "-n", "-3"],
                           check=True, timeout=120)
            rows.append(stats_of(out))
            dst = TMP / f"sox48_{cname}_{i:02d}.wav"
            to48(out, dst)
            sox48[f"{cname}_{i:02d}"] = dst
        results["sox_oracle"][cname] = median_stats(rows)
        print("SOX", cname, json.dumps(results["sox_oracle"][cname]), flush=True)

    # raw speaker-0 baselines (context for the -16 LUFS gate)
    results["raw"] = {c: median_stats([stats_of(p) for p in files])
                      for c, files in corpora.items()}
    print("RAW", json.dumps(results["raw"]), flush=True)

    def similarity_vs_sox(tag: str, proc: Path, key: str) -> dict:
        a, _ = read_wav(sox48[key])
        b, _ = read_wav(proc)
        return align_similarity(a, b)

    # (b) ffmpeg offline, limiter sweep.
    for lim in LIMITERS:
        cfg = replace(classic, limiter_limit=lim)
        graph = build_filtergraph(cfg)
        label = f"limiter_{lim}"
        results["ffmpeg_offline"][label] = {}
        sims: list[dict] = []
        for cname, files in corpora.items():
            rows = []
            for i, raw in enumerate(files):
                proc = TMP / f"ff_{label}_{cname}_{i:02d}.wav"
                subprocess.run(["ffmpeg", "-y", "-hide_banner",
                                "-loglevel", "error", "-i", str(raw),
                                "-af", graph, "-ar", "48000", "-ac", "1",
                                str(proc)], check=True, timeout=120)
                rows.append(stats_of(proc))
                sims.append(similarity_vs_sox(label, proc, f"{cname}_{i:02d}"))
            results["ffmpeg_offline"][label][cname] = median_stats(rows)
        rs = [s["r"] for s in sims if s["r"] is not None]
        mads = [s["mad"] for s in sims if s["mad"] is not None]
        results["ffmpeg_offline"][label]["similarity_vs_sox"] = {
            "n": len(rs),
            "median_r": round(float(np.median(rs)), 4) if rs else None,
            "min_r": round(min(rs), 4) if rs else None,
            "median_mad": round(float(np.median(mads)), 5) if mads else None}
        print("FF", label,
              json.dumps(results["ffmpeg_offline"][label]), flush=True)

    # (c) production persistent pipe at the shipped cfg.
    chain = FfmpegDspChain(classic)
    assert chain.available(), "classic filters unavailable on this host"
    for cname, files in corpora.items():
        rows = []
        sims = []
        for i, raw in enumerate(files):
            x, rate = read_wav(raw)
            assert rate == classic.input_rate_hz, (raw, rate)
            parts = [chain.process(x.astype(np.float32)), chain.flush()]
            y = np.concatenate([p for p in parts if len(p)])
            proc = TMP / f"prod_{cname}_{i:02d}.wav"
            pcm = np.rint(np.clip(y, -1, 1) * 32767).astype("<i2").tobytes()
            with wave.open(str(proc), "wb") as wf:
                wf.setnchannels(1); wf.setsampwidth(2)
                wf.setframerate(48000); wf.writeframes(pcm)
            rows.append(stats_of(proc))
            sims.append(similarity_vs_sox("prod", proc, f"{cname}_{i:02d}"))
        entry = median_stats(rows)
        rs = [s["r"] for s in sims if s["r"] is not None]
        mads = [s["mad"] for s in sims if s["mad"] is not None]
        entry["similarity_vs_sox"] = {
            "n": len(rs),
            "median_r": round(float(np.median(rs)), 4) if rs else None,
            "min_r": round(min(rs), 4) if rs else None,
            "median_mad": round(float(np.median(mads)), 5) if mads else None}
        results["prodpipe"][cname] = entry
        print("PRODPIPE", cname, json.dumps(entry), flush=True)
    chain.close()
    (OUT / "results.json").write_text(json.dumps(results, indent=1))
    print("wrote", OUT / "results.json", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
