# Voice-03 — pw-play 40 ms pacing lead fix (underrun distortion)

Status: **2/2 APPROVED** (qwen4-max + deepseek-v4.1-flash-1017, round 1; P3s applied `482fc1b`);
cherry-picked onto main `d09c055` + `6c55d27`; deployed live `src/tarsos/tts.py` 2026-12-17 and
owner-verified (wake + reply clean).

Root cause record: `voice-pacing-underrun-evidence.md` (zero-lead pacing writer starved pw-play;
feed measurements: all-at-once corr 1.0 / just-in-time corr 0.69 / 20 ms+ lead corr 1.0).

Fix (`97bc211`, worktree `t3/voice03-pacing-lead` based `6c498eb`): `_PACE_LEAD_S = 0.04` in
`PwPlayBackend`; `_pace_and_write` sleeps until `due - lead` (past wake writes immediately, never
negative); exact bytes/order, `due`/`_pace_due`/`audible_end` timeline, fences/abort/backpressure/
writer latch unchanged; first chunk immediate (no ack latency); first 5 chunks (50 ms audio; slots
0–40 ms) burst to build lead; back-to-back writes continue timeline. Tests: timeline test pins
writes 40 ms ahead (red pre-fix `[0.0,0.01,0.02,0.03,0.04]` vs `[0.0]*5`); abort test pins 5-chunk
lead; enqueue-latency test anchors last write to `audible_end()` (`>= end - 0.06`). R1 P3s
(`482fc1b`): comments match archived ranges (corr 0.69–0.77, gain ~0.5), docstrings say 5 chunks /
50 ms burst, long-payload tail pin.

Verified (combined main `6c55d27`): laptop 1963 passed / 7 skipped, Pi 1967 passed / 3 skipped,
mypy strict 33 files clean, ruff clean. Deployed live: restart tars-tts ready `voice=mike
dsp_profile=pitch50`; deterministic `/api/tap` capture post-fix corr 1.0, gain 1.0, residual
−91.9 dB, HF 2.9 (pre-fix corr 0.71 / HF 39). Owner: wake ack + reply clean after deploy.

Incidental on-robot issue after deploy: `tars-audio` capture child `pw-record` was found dead
(service still active, no audio capture → wake deaf; core log `epoch source stale: observed 25`);
`systemctl --user restart tars-audio` restored capture (new pw-record stream linked to
`echo_cancel_source:capture_MONO`, epoch 26); owner then verified wake+reply. Root cause of the
capture child death not identified (no error in journal; possible interaction with repeated manual
`pw-record` monitor captures/pw-link during diagnosis — do not repeat ambiguous `pw-link
"pw-record:input_MONO"` while tars-audio runs). Doctor 8/9 (only PCA9685 reset FAIL).
