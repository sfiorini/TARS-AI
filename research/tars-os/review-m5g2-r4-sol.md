# M5-G2 implementation review R4 (Sol)

M5-G2 implementation review, round 4 · `d43f48e`

**[P1] A stale INA260 monitor can allow an extra PWM burst.** With the virtual-clock `ServoLoop`, a 205 ms first write and two transient INA260 read errors, `03a274d` faulted at 376 ms after one burst. At `d43f48e`, the post-write check skipped the freshness check, the two read errors bypassed the frame freshness check, and the loop sent a second burst at 451 ms before faulting at 476 ms. The last counted sample was at 151 ms. Keep INA260 reads and debounce on the frame schedule, and check sample age without I/O at write completion and before authorizing another burst. Add this error-path regression alongside the over-current timing sweep. Confidence verified. [servo.py](/Users/stefano/Projects/TARS-OS/src/tarsos/servo.py:1396)

**[P2] Warning deduplication follows stray symlinks and can break movement listings.** On supported Python 3.12, a self-referencing `talk_self.motion.json` now raises `RuntimeError` from `Path.resolve()`. The same entry was skipped at `03a274d`. On Python 3.14, two stray entries that point to the same missing target produce only one warning between them. Key the warning by the directory entry path without resolving the final component. Confidence verified. [movement_store.py](/Users/stefano/Projects/TARS-OS/src/tarsos/movement_store.py:935)

**[P2] The stream wrapper leaves pending text in the filter after a source error.** A source that yields `Reply [to` and then raises emits `Reply ` and propagates the error, but `finish()` on the caller-owned filter still returns `[to`. A failing `aclose()` also replaces the original provider error. Clear pending text on abnormal exit and preserve the original exception when cleanup also fails. Test both with a retained filter. Confidence verified. [emotion.py](/Users/stefano/Projects/TARS-OS/src/tarsos/emotion.py:432)

**[P3] A numeric continuation can still select the goodbye gesture.** `Take care, 220.` returns `talk_goodbye` because the word extractor makes `220` look like an empty part. Require a genuinely empty part or a recognized tail. Confidence verified. [emotion.py](/Users/stefano/Projects/TARS-OS/src/tarsos/emotion.py:166)

**[P3] Deployment instructions describe the previous warning and sampling behavior.** They still say each listing logs a warning and that capped write completion runs the INA260 check. Bring both passages in line with L42 and the command’s stderr behavior. Confidence verified. [deployment.md](/Users/stefano/Projects/TARS-OS/docs/deployment.md:1826)

The focused motion and emotion suite passed 389 tests, and a second run passed 11 owner-prefix, CLI, warning and frame-freshness checks. I reproduced failures against `03a274d` for the original arm grammar, INA260 timing, warning-count and farewell cases. An additional run with a tighter 15-second per-test limit timed out in the exhaustive grammar test, which passed under the 30-second limit. The A5 implementation artifacts are absent, and the diffs for `core.py`, `llm.py` and `embedder.py` are empty. The checkout remained clean. Verification used local simulation and focused tests.

SIGN-OFF: REJECTED — The capped loop can issue another PWM burst after the INA260 sample has exceeded the 200 ms freshness limit.
