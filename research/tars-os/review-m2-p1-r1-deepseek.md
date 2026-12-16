# M2 P1 (tars-audio) — round 1 review, opencode/deepseek-v4.1-flash-free (variant high)

Verified: 616 passed/2 skipped, mypy strict 13 files, ruff clean.
Verdict: **SIGN-OFF: REJECTED**.

## Adjudications
- ADJ-1 (`pw-record` instead of sounddevice): **ACCEPTED as documented deviation** — measured
  constraint (no pulse hostapi; hw fallback forbidden). Condition: record in design §5.1/DECISIONS.
- ADJ-2 (EpochSource per-call attach): **ACCEPTED**, regression genuinely fails pre-fix.
- ADJ-3 thin spots folded into findings below.

## Findings
- **[P1] Capture failure is silent deafness.** `capture_loop` has no try/except: any exception
  (e.g. open/close race during PlayAck retry) kills the thread; a dead `pw-record` child makes
  `read_block` return `None` and the loop spins at 50 Hz forever. No AudioStall, no AudioNotReady,
  no exit — systemd sees a healthy process. P6 watchdog on the asyncio loop wouldn't catch it.
  Fix: bounded fault → AudioStall or exit non-zero.
- **[P2] 30 s link-retry budget vs 1500 ms ATTENDING.** `_on_play_ack` runs the full 30 s
  `ensure_capture_linked` before AudioReady/AudioNotReady; core abandons turn at 1.5 s and drops
  the late AudioNotReady on the (turn_id, ack_id) guard. Design §5.1 scopes the retry to **startup**.
  Fix: open+assert at startup under the 30 s budget; PlayAck instant.
- **[P2] Writer heartbeat written but never consumed.** `EpochSource` returns epoch only;
  core treats observed == world.epoch as fresh. Dead/stalled publisher reads as fresh —
  design §3.3 requires "heartbeat stale ⇒ clock invalid".
- **[P3] Link assertion runs once, not per PlayAck** (docs/unit say "on each PlayAck");
  matches any `pw-record*` stream not this process's.
- **[P3] Pre-roll ring empty until first PlayAck** — first turn after boot has no pre-roll.
- **[P3] AEC-chain assertion existence-only** (not `capture ← mic_raw` / `sink ← playback`).
- **[P3] Decimation per 100 ms block** leaves filter transients; P2 ASR input will carry them.
- **[P3] `sample_idx` not since epoch began** after restart (cumulative index not reset; ring stale).
- **[P3] Core log spam** (traceback per event/0.25 s) when no audio segment exists; `_epoch_fresh`
  assigned never read.
- **[P3] `StartCapture` doesn't fail closed on missing boot generation** (silent drop, edge).
- **[P3] Doc nits** (THIRD-PARTY heading, "Erasures/overrides", "on each PlayAck" claim).
- **[P3] `sender` drops events on transient send failure** (no requeue).

Not findings: barge-in never emitted; 600 ms endpoint and 64 ms onset honour gates; epoch
persistence monotonic; unit omits WatchdogSec/RT limits; defaults match core.
