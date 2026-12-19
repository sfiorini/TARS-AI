# M6 P6 hardware-failure fix evidence (arms-only standing gestures + diagnostics)

Status: **review-closed 2/2 at `db72092`, deployed 2026-12-19 (code/clips only; tars-servo
remains stopped+disabled — supervised retest pending).**

Commits: `740e662` (arms-only 6 clips, standing guard, INA260 fault reason logging, applied/
refused gesture logs) + R1 fixes `db72092` (co-speech emotion leg/height guard preserving bias+
expiry; true idle_look alternation; last_gesture_refusal reset pins). Base `eaa6bb4`.
Deployed `db72092` to robot `~/TARS-OS` via §5 excludes; `tars-core`/`tars-audio`/`tars-tts`
active, `tars-servo` inactive/disabled (servos de-energised); state IDLE normal. No hardware
motion during deploy.

## What the fix does
- All 6 shipped clean-room MIT clips (`greet`, `wave`, `shrug`, `nod`, `tilt`, `idle_look`) are
  arms-only (`requires: ["arms_ready"]`; masks/targets only left/right_main/forearm/hand; no
  height/leg motion) with slower/gentler pacing/intermediate poses/holds (max travel ~0.9
  normalized vs 1.8–2.0; per-segment speeds within provisional v_max/a_max). `nod` is an
  arms-only acknowledgment; `idle_look` truly alternates one arm at a time; `happy` bias arm-only.
- **Standing safety guard (co-speech):** `LayerMixer` refuses any COSPEECH gesture whose mask
  intersects `LEG_JOINTS` (left/right_height,left/right_leg) and any COSPEECH emotion bias whose
  deltas intersect them; fail-soft, existing bias + expiry preserved, reason logged
  (`last_gesture_refusal`/`last_emotion_refusal`) + runtime `refused_clips/refused_emotions`;
  leg/height motion reserved for future balanced/docked contexts. SKILL/IDLE sources unchanged.
- **Fault diagnostics:** INA260 `ServoFault` now logs class/reason/reading voltage/current in
  frame loop and startup safety checks; `tars-servo` logs applied/refused gesture clips with
  reasons; health remains schema 1.

## Reviews (2/2)
- R1: qwen4-max **APPROVED** (2 P3: idle_look misdescription; refusal reset unpinned);
  gpt-6.3-astra (medium) **REJECTED** P1 (co-speech emotion bias bypassed standing guard).
- Fix `db72092`. R2: gpt-6.3-astra **APPROVED**; qwen4-max provider quota exhausted mid-review
  (token-plan reset 01-12 16:00 UTC, no verdict) → D14 fallback reviewer
  `pi/opencode-go/subq-savant-1.4-free` (thinking max) **APPROVED**, 12-case guard tests,
  idle alternation, refusal lifecycle, docs; independent 3075/7, mypy 42, ruff. Ledgers
  `review-m6p6fix-r{1,2}-*`.

## Verification
- Laptop full **3,075 passed / 7 skipped**; Pi scratch **3,070 / 12 skipped**; focused 424;
  mypy strict 42; ruff clean both; mutations 3/3 (emotion guard removed, gesture-refusal reset
  removed, idle_look reverted) + R1 6/6 killed.
- Deploy verify: robot clips now arms-only masks (nod/wave/idle_look inspected); tars-servo
  inactive/disabled; servos de-energised.

## Residuals / next
- **Supervised P6 retest still required** with owner present/secure: enable tars-servo, verify
  doctor 10/10 + health, then trigger ONE arms-only gesture at a time (prefer robot supported/
  caught rather than free-standing for the first try) and check smoothness/current; fault reason
  now logged if INA260 trips. `v_max`/`a_max` remain provisional/unmeasured; real calibration
  (slow single-joint tests) + smoothness plateau/current measurements + reset injection /
  clean-stop recheck remain for P6 closure and `M6-evidence.md`.
- Warn: never poll INA260/PCA9685 concurrently with tars-servo (earlier false safety fault).
