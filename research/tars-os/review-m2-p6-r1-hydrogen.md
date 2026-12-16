# M2 P6 — round 1 review, antigravity/gemini-4-hydrogen (xhigh)

Scope `943ea49..be3f580`. Local: pytest/mypy 19 files/ruff passed (one flaky-looking failure of
test_core_and_audio_bus_integration in an extra verbose run, 4/4 on rerun).
**SIGN-OFF: REJECTED** — 1 P1, 2 P2, 2 P3.

## Findings
- **[P1] Follow-up tail guard arms on `StartCapture(FOLLOW_UP)` instead of `EnterFollowUp`.**
  `TtsDone` emits `EnterFollowUp`, NOT `StartCapture`; `StartCapture(source=FOLLOW_UP)` comes only
  after `SpeechStart` already moved the FSM to LISTENING. So (1) during FOLLOW_UP the guard is 0 →
  TTS tail still feeds detector → bogus SpeechStart; and `EnterFollowUp` never resets the detector
  (a false SpeechStart during SPEAKING keeps `_completed` False → suppresses real onset). (2) After
  SpeechStart, StartCapture arms the 250 ms guard INSIDE LISTENING → a short follow-up ("Yes"/"No")
  with <~314 ms remaining has all voice skipped → `_seen_speech` False → no VadSilence → turn hangs
  to 15 s EOT_CAP (NO_SPEECH suppressed by speech_onset_seen). Both reproduced against
  AudioController+reducer.step. Fix: arm the guard + reset detector (if capturing) in the
  `EnterFollowUp` handler; remove the guard assignment from `_on_start_capture`; replace tests with
  EnterFollowUp + reducer-coupled tests (tail rejected right after TtsDone; short ~0.2 s follow-up
  completes to VadSilence).
- **[P2] Synchronous pacing in `PwPlayBackend.write()` serializes clause N+1 synthesis behind clause
  N playback** — one worker; `say(clause)` only returns 10 ms before clause audio ends → Piper +
  ffmpeg per clause (FfmpegDspChain.flush closes ffmpeg per say) → audible inter-clause gap on
  multi-clause / >12-word replies. Fix: bounded frame queue between synthesis worker and dedicated
  pacing writer thread (same epoch/abort fences + audible_end timeline).
- **[P2] Soak evidence gaps + 6.3 s GATING→THINKING outlier contradicts TRANSCRIBE_MS=4000** —
  p6_soak.py queried `journalctl --user` (no user journal on this image), so rule-(a) vs (b)/(c)
  unverified in the run's artifacts (AnchorSet / verdict logs not captured); and a >4 s single-pass
  STT decode cannot reach THINKING (TRANSCRIBE_MS=4000, F2, job.deadline_s) → either turn 11 resumed
  GATING→LISTENING→GATING or the observer loop stalled >2.3 s (sampler() blocks the event loop with 4
  synchronous subprocess.run per 5 s). Fix: StandardOutput=file:/StandardError=file: on transient
  units (or journalctl _UID), non-blocking sampler, inspect turn-11 raw effects, capture live
  AnchorSet + speaker_verdict match at deploy.
- **[P3] check_systemd_units verifies directives (Type/WatchdogUSec) not ActiveState/UnitFileState** —
  would PASS with audio/tts inactive/failed or disabled. Fix: include ActiveState=active and
  UnitFileState=enabled.
- **[P3] Empty-string finish_reason / stop_reason treated as termination** — `is not None` is True on
  "" from non-standard proxies → reply truncated as complete. Fix: require non-empty string.

## Adjudications
doctor.py scope ACCEPTED (plan requires tars-doctor covers units; see P3). No-user-journal/missing
verdict proof NOT ACCEPTED as rule-(a) proof for this run. 6.3 s outlier NOT ACCEPTED as written.
Thermal clip-paced shape ACCEPTED (S4 original FAIL stands). Notify transient-unit ACCEPTED WITH P3
caveat.
