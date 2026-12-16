# M2 P5a — live verification on the robot (2026-12-15)

Approved 2/2 (after 3 rounds); pushed `main` @ `e1387b9`. Pi: 967 passed; laptop 965 / 2 skipped.
Deployed `~/TARS-OS` (whisper model preserved by rsync exclusion), all three services restarted:
core boot `19-ec156d7e…`, tts ready (voice=tars speaker=5), audio STT ready + wake spotter ready,
epoch 7.

## Live loop (real Tap over bus; u_00.wav played to the raw output at LISTENING onset — speaker →
## air → mic → AEC → VAD → Whisper → stub brain → Piper(TARS voice) → echo_cancel_sink)
| t (s) | state | turn |
|---|---|---|
| 0.00 | IDLE | 0 |
| 0.01 | ATTENDING | 0 |
| 0.02 | LISTENING | 1 |
| 5.51 | GATING | 1 |
| 6.40 | THINKING | 1 (real whisper transcript) |
| 6.74 | **SPEAKING** | 1 (TtsFirstFrame ≈ 340 ms after THINKING) |
| 6.78 | FOLLOW_UP | 1 (TtsDone — see caveat) |
| 10.78 | IDLE | 2 (4 s FOLLOW_UP window expiry) |

**Caveat visible in the run:** SPEAKING lasted 40 ms in the state machine because `TtsDone` gates on
last frame *written* to pw-play (bulk writes unpaced) — the already-recorded P5b/P6 hazard: for a
multi-second reply the FOLLOW_UP window can start/expire while audio is still audibly playing.

## Live human-voice session (2026-12-15, owner at the robot) — closes the P4 live-wake gate

Two wake probes (TTS instruction → beep → 4.5 s capture of `echo_cancel_source` → score with the
committed `models/wake-tars.npz`):
- **Loud voice**: rms 0.067, peak hit the ±0.5 AEC-path ceiling (clip_frac 0.0063) → max template
  similarity **0.742** < cutoff 0.75 → peak_score −inf, **no hit**. Whisper transcribed it as
  "Hey Tars" (a human heard it right; the template is level-sensitive because clipping distorts the
  log-mel). S5 clips score 0.81–0.90 (rms 0.016–0.031).
- **Normal voice**: rms 0.012, peak 0.18, no clipping → **peak_score 2.176, event at 2.52 s → HIT.**

Combined Tap→wake→conversation run (real mic/Whisper/Piper/stub brain):
`LISTENING 7 (tap)` → `GATING 7` → `THINKING 7` (tap turn captured the spoken "Hey TARS" and the stub
echoed it) → `FOLLOW_UP 7` → **`ATTENDING 7` at 2.39 s** (WakeDetected accepted inside the 3 s arm
window) → `LISTENING 8` → GATING/THINKING/FOLLOW_UP 8 (the question + stub reply) →
`LISTENING 9` (follow-up window) → GATING 9 → IDLE 10.

**P4 live human-voice armed wake gate: CLOSED** — the owner-enrolled spotter fires on the live
AEC'd chain and the reducer accepts `WakeDetected`; it is level-sensitive: normal speaking voice
hits, shouting/clipping does not (documented for the UI hint: "say it normally").
