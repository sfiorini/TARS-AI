# M2 P2 (STT) — live verification on the robot (2026-12-14)

Approved 2/2 after 2 rounds; pushed `main` @ `398e801`. Pi: 728 passed; laptop 726 / 2 skipped.

## Deployed
- rsync to `~/TARS-OS` **excluding `models/sherpa-onnx-whisper-base.en`** (154 MB, not in git —
  a plain `--delete` rsync would have wiped it); `pip install -e ".[dev]"` (sherpa-onnx pinned
  2.0.4); `tars-audio` restarted: "STT provider ready: sherpa-onnx lang=en", epoch 4, NRestarts=0.

## Observed live (real whisper base.en int8, real Silero, real core + audio over SEQPACKET)
| t (s) | state | turn | note |
|---|---|---|---|
| 0.00 | IDLE | 4 | |
| 0.01 | **LISTENING** | 5 | Tap → AudioReady accepted |
| 5.52 | **GATING** | 5 | u_00 played to raw output at LISTENING onset → SpeechStart + VadSilence{complete} |
| 6.32 | **THINKING** | 5 | `TranscriptReady` accepted (~0.8 s decode) — bypassing source decides on transcript |
| 21.32 | **IDLE** | 6 | `thinking timed out` (no LLM until P5) |

This is the chain P1 could only reach as "transcription timed out". Next hole is THINKING: the
LLM/turn engine (P5) and TTS (P3).
