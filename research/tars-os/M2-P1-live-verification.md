# M2 P1 (tars-audio) — live verification on the robot (2026-12-14)

Approved 2/2 (Hydrogen + deepseek-free) after 4 rounds; pushed `main` @ `daa7ba2`.
Suite on the Pi: 672 passed; laptop 670 passed / 2 skipped; mypy strict 13 files; ruff clean.

## Deployed
- rsync to `~/TARS-OS`; `.venv` pip install -e ".[dev]" (numpy, scipy, sounddevice, onnxruntime).
- `tars-audio.service` copied to `~/.config/systemd/user/`, enabled, started; `tars-core` restarted.

## Observed live
| check | result |
|---|---|
| `tars-audio.service` | active (running), NRestarts=0 |
| core startup record | **"epoch_source wired (sample-clock shared memory)"**, `epoch_source_present: true` |
| audio startup record | "capture open at startup (pre-roll running)" … `backend=PwRecordBackend epoch=1` |
| Tap over the bus | IDLE(2) → ATTENDING (invisible at 20 ms sampling) → **LISTENING(3)** |
| acoustic turn (u_00 played to raw alsa_output, speaker→mic→AEC→VAD) | LISTENING → **GATING(3)** at +5.47 s → **IDLE(4)**, `last_error: "transcription timed out"` (correct: no TranscriptReady until P2) |
| restart tars-audio | epoch **1 → 2** in state file; one transient WARNING "epoch source stale: observed 1; evidence fails closed" then recovered; NRestarts=0 |

Two probes of my own were wrong before the right run: waiting 3 s before playing u_00 (2.75 s
leading silence) let NO_SPEECH (4 s) fire first — the second run played at LISTENING onset.
