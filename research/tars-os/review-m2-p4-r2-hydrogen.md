# M2 P4 — round 2 delta (fixups), antigravity/gemini-4-hydrogen (xhigh)

Scope `17c7cc5..a9f9000` (7 fixups). Local: 888/2 skipped (+13), mypy 16 files, ruff clean.
All round-1 findings FIXED: wake override sha (builtin path pinned), missing tests added
(endpoint refusal, fail-soft wake, fault anchor order, bus wake→anchor→gate), RestartAudio resets
wake detector, read_state_turn_id dropped, dead AnchorCleared dropped (fault path kept),
wording, two-turn continuity test. New defects: none.
Deferred (stated): GateResult/Whisper decoupling (CAM++ milestone), live owner-present wake.
**SIGN-OFF: APPROVED**
