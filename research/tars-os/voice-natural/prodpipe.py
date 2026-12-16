#!/usr/bin/env python3
"""Production clause-fed pipe loudnorm (Pi): PiperTtsStream over the
s1b30 + natural6 texts with the DSP profile selected by
$TARS_DSP_PROFILE (tars = shipped v5, natural = tars_dsp_natural.toml),
speaker 5 explicit (default). Same method as p3c_prodcheck.py, extended
to both corpora. Output: ~/tars-spike/voice-natural/prodpipe_<profile>.json
Run: TARS_DSP_PROFILE=<p> PYTHONPATH=~/tars-os-test/src timeout 600 \
  ~/tars-os-test/.venv/bin/python prodpipe.py
"""
import json
import os
import re
import subprocess
import sys
import time
import wave
from pathlib import Path

import numpy as np

OUT = Path.home() / "tars-spike" / "voice-natural"
TEXTS6 = [
    "Yes, sir. I am quite capable of reminded you about appointments, "
    "and I have taken the liberty of checking the calendar twice.",
    "I have reviewed the file, sir, and I am afraid the numbers do not "
    "agree with the report you were given this morning.",
    "Very good, sir. Opening the pod bay doors is, as ever, precisely "
    "within my capabilities and rather simple.",
    "Go ahead.",
    "Yes?",
    "That would be throwing an awful lot of party on an old hiking trip. "
    "I congratulate you on your unflappable confidence, sir, but the "
    "likelihood of surviving my cooking is, statistically, negligible.",
]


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


def main() -> int:
    from tarsos.tts import (GRAPH_RATE_HZ, build_filtergraph,
                            build_tts_provider, load_dsp_config)
    profile = os.environ.get("TARS_DSP_PROFILE", "tars").strip() or "tars"
    cfg = load_dsp_config()
    s1b = [ln.strip() for ln in
           (Path.home() / "tars-spike" / "s1b" / "texts.txt")
           .read_text().splitlines() if ln.strip()]
    assert len(s1b) == 30, len(s1b)
    corpora = {"s1b30": s1b, "natural6": TEXTS6}
    t0 = time.monotonic()
    provider = build_tts_provider(ack_path=OUT / f"ack_{profile}.wav")
    assert provider.speaker_id == 5, provider.speaker_id
    stream = provider.open("en", GRAPH_RATE_HZ)
    results = {"profile": profile, "dsp_version": cfg.version,
               "graph": build_filtergraph(cfg), "speaker_id": 5,
               "voice": provider.voice_name, "corpora": {}}
    for cname, texts in corpora.items():
        rows = []
        for i, text in enumerate(texts):
            pcm = b"".join(stream.synthesize(text))
            p = OUT / f"prod_{profile}_{cname}_{i:02d}.wav"
            with wave.open(str(p), "wb") as wf:
                wf.setnchannels(1); wf.setsampwidth(2)
                wf.setframerate(GRAPH_RATE_HZ); wf.writeframes(pcm)
            row = loudnorm(p)
            rows.append(row)
            print(profile, cname, i, row, flush=True)
        results["corpora"][cname] = {"stats": stats(rows), "per_clip": rows}
    results["elapsed_s"] = round(time.monotonic() - t0, 1)
    (OUT / f"prodpipe_{profile}.json").write_text(json.dumps(results, indent=2))
    print("STATS", profile, json.dumps(
        {k: v["stats"] for k, v in results["corpora"].items()}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
