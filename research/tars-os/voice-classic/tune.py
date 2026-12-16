#!/usr/bin/env python3
"""Gain x limiter tuning sweep for classic vs the SoX oracle (Pi)."""
import json
import subprocess
import sys
import wave
from dataclasses import replace
from pathlib import Path

import numpy as np

sys.path.insert(0, "/tmp")
from voice_classic_measure import (  # noqa: E402
    BASE, TMP, loudnorm, median_stats, read_wav,
)

def stats_of(path):
    x, rate = read_wav(path)
    ln = loudnorm(path)
    return {"dur_s": round(len(x) / rate, 3),
            "peak": round(float(np.max(np.abs(x))), 4) if len(x) else 0.0,
            "rms": round(float(np.sqrt(np.mean(x ** 2))), 5) if len(x) else 0.0,
            "lufs": ln["lufs"], "tp": ln["tp"]}

def main():
    sys.path.insert(0, str(Path.home() / "tars-os-test" / "src"))
    from tarsos.tts import build_filtergraph, load_dsp_config
    classic = load_dsp_config(Path.home() / "tars-os-test" / "models"
                              / "tars_dsp_classic.toml")
    corpora = {"s1b30": sorted(BASE.glob("sp0_s1b30_raw_*.wav")),
               "natural6": sorted(BASE.glob("sp0_natural6_raw_*.wav"))}
    out = {"sox_oracle": {}, "sweep": {}}
    # oracle medians from results.json if present
    prev = json.loads((Path.home() / "tars-spike/voice-classic/results.json")
                      .read_text())
    out["sox_oracle"] = prev["sox_oracle"]
    for gain in (0.0, -0.5, -1.0, -1.5, -2.0):
        for lim in (0.708, 0.75, 0.78):
            cfg = replace(classic, gain_db=gain, limiter_limit=lim)
            graph = build_filtergraph(cfg)
            label = f"gain{gain}_lim{lim}"
            entry = {}
            for cname, files in corpora.items():
                rows = []
                for i, raw in enumerate(files):
                    proc = TMP / f"tune_{label}_{cname}_{i:02d}.wav"
                    subprocess.run(
                        ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                         "-i", str(raw), "-af", graph, "-ar", "48000",
                         "-ac", "1", str(proc)], check=True, timeout=120)
                    rows.append(stats_of(proc))
                entry[cname] = median_stats(rows)
            # score vs oracle: median LUFS/RMS/peak deltas (s1b30+natural6)
            dl = dr = dp = 0.0
            for c in corpora:
                o = out["sox_oracle"][c]
                dl += abs(entry[c]["median_lufs"] - o["median_lufs"])
                dr += abs(entry[c]["median_rms"] - o["median_rms"]) / o["median_rms"]
                dp += abs(entry[c]["median_peak"] - o["median_peak"])
            entry["score"] = {"sum_abs_d_lufs": round(dl, 2),
                              "sum_rel_d_rms": round(dr, 3),
                              "sum_abs_d_peak": round(dp, 3)}
            out["sweep"][label] = entry
            print(label, json.dumps(entry), flush=True)
    (Path.home() / "tars-spike/voice-classic/tune.json").write_text(
        json.dumps(out, indent=1))
    print("wrote tune.json")

if __name__ == "__main__":
    main()
