# M6 P3 — Layer mixer L0–L3 + co-speech gesture engine (CLOSED 2/2, deployed)

Commits: `60619d8` (motion ResolvedSegment.from_targets), `513635f` (mixer.py L0–L3 chain,
ClipScheduler, MotionLibrary, soft_clamp; GestureSource), `3cc62c9` (gesture.py CoSpeechEngine +
GestureTrigger clause/RMS/beat/precedence/ring), `74388ef` (GestureCue/PlayGesture event chain +
core clause-onset seam), `b4ab979` (P4 trigger-map/timing note). Design §8.2 chain
`q=q_L0+w1Δq_L1+a2Δq_L2+w3Δq_L3` → soft clamp (C1 margin .05) → limit_step per 20 ms; bands;
ducking; legs excluded from L2 while walking; precedence skill>co-speech>idle; requires posture+
pose proximity vs L0; REPLAY_VERSION stays 3; core hook optional/None inert; 105 tests +14
mutation kills R1 +13 R2.

R1 reviews: qwen4-max APPROVED (4 P3s); deepseek-1017 REJECTED (P2 breath legs + 5 P3s). Fix
commits `766df41` (breath legs rejection + narrow-span construct validation), `314b484`
(per-joint L0 fade), `ccac8b8` (fail-soft unknown names + bounded marks deque 256), `7c20d2b`
(turn-active maybe_idle gate, onset refractory enforced + anchor rule, ordered non-str pools),
`f433373` (GestureCue only in THINKING/SPEAKING + late-cue test; core cue dispatch type guard +
containment), `770512c` (P4 trigger-map note). R2 both APPROVED (13/13 mutation kills, no new
defects; accepted trade-offs: state fence drops idle emotion-only cues; dropped onset doesn't
move refractory anchor).

Verified: laptop 1985 passed / 7 skipped, Pi 1989 passed / 3 skipped, mypy strict 33 files,
ruff clean. Deployed 2026-12-17 at `6e6d3c3` (with voice-03 already deployed): all units active
NRestarts=0, state IDLE normal boot_generation 41-…, tts ready mike/pitch50, audio capture open,
pw-record child alive, doctor 8/9 (only PCA9685 reset FAIL expected until M6 P4 tars-servo).
