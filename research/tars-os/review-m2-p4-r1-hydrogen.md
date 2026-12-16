# M2 P4 (wake/gate/anchor) — round 1 review, antigravity/gemini-4-hydrogen (xhigh)

Scope `d4f09d6..17c7cc5`. Verified: 875/2 skipped, mypy 16 files, ruff clean, wake-tars.npz
sha256 5ddbe0cf…c104 matches S5 spot.npz.
**SIGN-OFF: APPROVED** — no P0/P1; 2 P2 (bug + coverage), 2 P3.

## P2
1. **`TARS_WAKE_MODEL` override without `TARS_WAKE_MODEL_SHA256` fails against the repo digest.**
   `OwnerSpotter` resolves path via default_wake_model_path() (which reads the env), then compares
   `path == default_wake_model_path()` → true for an override → pins override to WAKE_SHA256.
   Reproduced: re-enrolled custom-wake.npz + env → RuntimeError sha mismatch → main() disables
   armed wake. Fix: compare resolved path against the fixed built-in repo path, or require
   TARS_WAKE_MODEL_SHA256 when override is set; test OwnerSpotter() on differently-enrolled file.
2. **Missing tests**: main() endpoint refusal; main() fail-soft wake load; `_enter_fault_locked`
   AnchorCleared; SEQPACKET P4 bus flow (ArmTimer→WakeDetected→AnchorSet→GateResult) added to
   test_audio_bus_integration.py (was ad-hoc on Pi).

## P3
3. **GateResult bundled behind Whisper decode → always past 1200 ms GATE_DEADLINE** → once CAM++
   lands real speaker verdicts would be discarded (INAPPLICABLE_CLOSED). Decouple GateResult from
   Whisper in the CAM++ milestone.
4. RestartAudio doesn't reset `_wake_detector`; EndpointProvider claim overstates Smart Turn swap;
   deployment.md title still "M2 P1+P2+P3".

## Deviations
Injected-vs-live: CONDITIONAL ACCEPT — live owner-present armed wake must be verified before
closing P5's 10-turn exit criterion; always-on off. Streaming push 16× slower accepted (armed only,
marginal ~2.5 % core, +25.7 MB). Anchor marker, GateResult deadline path, enrolment disclosure
accepted. Pre-deploy before review = process violation, re-sync after P2 fixes.
