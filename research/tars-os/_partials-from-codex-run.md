# Partial findings salvaged from the failed Codex research run (2026 run 1)

These were verified by the researchers in their last working step before the ChatGPT
usage cap killed all seven streams. Treat as GIVEN, do not re-verify.

## R2 audio front-end
- Predecessor logs show speaker bleed reaching 0.65-0.80 of full scale.
- The app opened the raw ALSA device, bypassing the echo canceller that was installed.
- No dependable public Pi 5 comparison for mono AEC at 16k vs 48k exists; a reproducible
  benchmark is needed and CPU figures must be labelled as estimates.

## R4 memory
- ARM64 package checks PASSED for: SQLite, ONNX Runtime, and the embedded Graphiti backend.
- Schema still to be tested against: a job change (temporal invalidation), two people
  sharing a name (entity resolution), a reminder surviving restart, and deletion from
  both search indexes (FTS5 + vec0 consistency).

## R5 / R7 motion+performance
- Anki Vector uses AUDIO SAMPLES as its animation clock.
- Piper can expose phoneme durations with a patched voice.
- Pairing these gives reliable word-level gesture timing; need a fallback for voices
  that expose no timestamps.

## R6 vision
- YOLOv8s on Hailo-8L: 19-27 ms processing per frame (live-camera study).
- EfficientDet-Lite0 on CPU: 45 ms on ONE core.

## R7 motion
- Reachy Mini's open model picks a gesture or silence per sentence; authors report
  <100 ms on a Raspberry Pi CM4. Candidate reuse for expression selection.

## R8 language/architecture
- Streaming STT produced the same transcript via the Python binding and the native API.
- Need the official Rust wrapper added to that comparison.
- ARM64 build check hit a RustPotter dependency failure, cleared by pinning `half` 2.4.1
  -> flag as an integration risk.

## R1 conversation frameworks (added late: from the dead Codex run's final step)
- TEN framework's license restricts deployment on end-user devices -> unsuitable
  for a robot shipped/installed in a home.
- LiveKit restricts its turn-detection models to its own framework -> you cannot
  lift the turn model out.
- Direction the researcher had converged on: a SMALL LOCAL STATE MACHINE with
  reusable speech components, borrowing specific parts from Pipecat and LiveKit
  rather than adopting either framework wholesale.
