#!/usr/bin/env python3
"""Natural DSP profile loudness measurement (Pi, bounded).

Corpus: the p3c speaker-5 raws (~/tars-spike/p3c/out/sp5_s1b30_raw_*.wav
+ sp5_natural6_raw_*.wav) — the same stimulus as the v4/v5 sweep in
M2-P3-evidence.md (raw = PiperEngine neutral speaker 5, no DSP).
Paths per clip: (a) offline ffmpeg with build_filtergraph(cfg),
(b) production persistent pipe (FfmpegDspChain process+flush per
clip, one reused chain). Loudness/TP via ffmpeg loudnorm analysis.
Output: ~/tars-spike/voice-natural/results.json (+ stdout tables).
Run: ~/tars-os-test/.venv/bin/python measure.py [--makeups 0,0.5,...]
     [--prodpipe-makeups 1.5,2.0] with PYTHONPATH=~/tars-os-test/src.
"""
import argparse
import json
import re
import subprocess
import sys
import wave
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np

BASE = Path.home() / "tars-spike" / "p3c" / "out"
OUT = Path.home() / "tars-spike" / "voice-natural"
TMP = Path("/tmp/voice_natural_measure")
OUT.mkdir(parents=True, exist_ok=True)
TMP.mkdir(parents=True, exist_ok=True)


def loudnorm(path: Path) -> dict:
    t = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path),
                        "-af", "loudnorm=I=-16:TP=-1.5:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True,
                       timeout=120).stderr
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", t, re.S)
    d = json.loads(m.group(0))
    return {"lufs": float(d["input_i"]), "tp": float(d["input_tp"])}


def stats(rows):
    finite = [r["lufs"] for r in rows if np.isfinite(r["lufs"])]
    return {"n": len(rows), "finite": len(finite),
            "median": round(float(np.median(finite)), 2) if finite else None,
            "min": round(min(finite), 2) if finite else None,
            "max": round(max(finite), 2) if finite else None,
            "within_-16pm1": sum(1 for v in finite if -17.0 <= v <= -15.0),
            "tp_max": round(max(r["tp"] for r in rows), 2) if rows else None,
            "tp_ok": sum(1 for r in rows if r["tp"] <= -1.5)}


def read_wav(path: Path):
    with wave.open(str(path), "rb") as wf:
        assert wf.getnchannels() == 1 and wf.getsampwidth() == 2, path
        rate = wf.getframerate()
        pcm = wf.readframes(wf.getnframes())
    return np.frombuffer(pcm, dtype="<i2").astype(np.float32) / 32768.0, rate


def write_wav(path: Path, samples: np.ndarray, rate: int) -> None:
    clipped = np.clip(samples, -1.0, 1.0)
    pcm = np.rint(clipped * 32767.0).astype("<i2").tobytes()
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(rate)
        wf.writeframes(pcm)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--makeups", default="0,0.5,1.0,1.5,2.0,2.5")
    ap.add_argument("--prodpipe-makeups", default="1.5,2.0")
    args = ap.parse_args()
    from tarsos.tts import FfmpegDspChain, build_filtergraph, load_dsp_config

    natural = load_dsp_config(Path.home() / "tars-os-test" / "models"
                              / "tars_dsp_natural.toml")
    v5 = load_dsp_config(Path.home() / "tars-os-test" / "models"
                         / "tars_dsp.toml")
    corpora = {"s1b30": sorted(BASE.glob("sp5_s1b30_raw_*.wav")),
               "natural6": sorted(BASE.glob("sp5_natural6_raw_*.wav"))}
    for name, files in corpora.items():
        assert files, name
    print("graph natural:", build_filtergraph(natural), flush=True)
    print("graph v5:", build_filtergraph(v5), flush=True)
    results: dict = {"host": __import__("os").uname().nodename,
                     "corpus": {k: len(v) for k, v in corpora.items()},
                     "offline": {}, "prodpipe": {}}

    # raw baselines
    results["raw"] = {}
    for cname, files in corpora.items():
        results["raw"][cname] = stats([loudnorm(p) for p in files])
    print("RAW", json.dumps(results["raw"]), flush=True)

    def offline_one(job):
        graph, raw, tag = job
        proc = TMP / f"{tag}.wav"
        subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                        "-i", str(raw), "-af", graph,
                        "-ar", "48000", "-ac", "1", str(proc)],
                       check=True, timeout=120)
        return loudnorm(proc)

    def offline_all(label, cfg):
        graph = build_filtergraph(cfg)
        entry = {}
        for cname, files in corpora.items():
            jobs = [(graph, raw, f"{label}_{raw.stem}") for raw in files]
            with ThreadPoolExecutor(max_workers=3) as ex:
                rows = list(ex.map(offline_one, jobs))
            entry[cname] = stats(rows)
            entry[cname]["per_clip"] = rows
        results["offline"][label] = entry
        print("OFFLINE", label, json.dumps(
            {k: {kk: vv for kk, vv in v.items() if kk != "per_clip"}
             for k, v in entry.items()}), flush=True)

    offline_all("v5_shipped", v5)
    for m in [float(x) for x in args.makeups.split(",")]:
        offline_all(f"natural_m{m:g}",
                    replace(natural, compressor_makeup_db=m))

    # production persistent pipe (one reused FfmpegDspChain)
    def prodpipe(label, cfg):
        chain = FfmpegDspChain(cfg)
        try:
            entry = {}
            for cname, files in corpora.items():
                rows = []
                for raw in files:
                    samples, rate = read_wav(raw)
                    assert rate == cfg.input_rate_hz, (raw, rate)
                    out = np.concatenate(
                        [chain.process(samples), chain.flush()])
                    proc = TMP / f"pipe_{label}_{raw.stem}.wav"
                    write_wav(proc, out, cfg.output_rate_hz)
                    rows.append(loudnorm(proc))
                entry[cname] = stats(rows)
                entry[cname]["per_clip"] = rows
            results["prodpipe"][label] = entry
            print("PRODPIPE", label, json.dumps(
                {k: {kk: vv for kk, vv in v.items() if kk != "per_clip"}
                 for k, v in entry.items()}), flush=True)
        finally:
            chain.close()

    prodpipe("v5_shipped", v5)
    for m in [float(x) for x in args.prodpipe_makeups.split(",")]:
        # makeup 0 at ratio 1 must render with the compressor omitted
        prodpipe(f"natural_m{m:g}",
                 replace(natural, compressor_makeup_db=m))

    (OUT / "results.json").write_text(json.dumps(results, indent=2))
    print("wrote", OUT / "results.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
