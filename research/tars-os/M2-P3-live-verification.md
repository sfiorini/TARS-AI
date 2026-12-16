# M2 P3 (+P3b +speaker addendum) — live verification on the robot (2026-12-15)

Approved 2/2 after 3 rounds; pushed `main` @ `d4f09d6` (includes the 77 MB TARS.onnx commit).
Pi: 817 passed; laptop 815 / 2 skipped.

## Deployed
- rsync `~/TARS-OS` (excluding `models/sherpa-onnx-whisper-base.en`; the repo-committed
  `models/voices/tars/TARS.onnx` + json synced), `pip install -e ".[dev,tts]"` (`piper-tts==1.9.1`
  — import warns `piper` renamed to `piper_tts`, works), `tars-tts.service` installed, enabled,
  started.
- Service log: **"tars-tts ready provider=piper voice=tars speaker_id=5 sink=echo_cancel_sink"**,
  active (running), NRestarts=0.

## Live check
- `python -m tarsos.tts --say "TARS online. All systems nominal." --out /tmp/tts_check.wav`:
  1.985 s of audio written; whole process (warm Piper load + synthesis + DSP) 1.70 s;
  ffmpeg ebur128 integrated **−16.4 LUFS** (within the restated median ±0.5 of −16).
- Deployed `~/TARS-OS` keeps its legacy unkeyed `ack.wav` — ignored (cache is keyed by
  voice+speaker: `models/ack-tars-5.wav`, gitignored).
