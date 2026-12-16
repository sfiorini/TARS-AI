# D18 entry points — round 1 review, pi/opencode-go/subq-savant-1.4-free (thinking max)

Scope D18 commits only. Reproduced 1216/3 skipped, Pi 1219, mypy 21, ruff clean.
**SIGN-OFF: APPROVED** — no P0/P1; 9 P3s.

## P3s
- v1 replay migration says "pre-D18 behaviour = both entry points on" but pre-D18 C4 dropped unarmed
  wakes → always_on_wake was effectively False. Use always_on_wake=False (tap True); and a pre-D18
  v2 file (45 keys) is rejected — migrate v2 too (missing → False/True) or bump version.
- "Never both off" not enforced by World model (both-false constructs; edited replay header can load
  it) — add model_validator or weaken comment.
- Read-only entry view defaults pre-D18 state to always_on True and accepts both-off — default False
  (faithful) / refuse both-off file like mode view does.
- Persistent spotter failure logs a full traceback ~1/s forever in always-on mode — consecutive-
  failure latch → disable always-on spotting with one error log until restart/epoch.
- Non-default entry env writes state.json before boot world and before secrets refusal (overwrites
  published state on a failed start).
- Boot-world replacement preserving entry flags untested — add start() regression test.
- Unwired dev /api/tap reports injected:true without injecting — 503 when tap_sink is None.
- Core and audio parse env independently; per-unit mismatch silent — keep logs, consider doctor check.
- D18 wake gates unmet while always-on default-on — owner-accepted risk; do not record D18 validated.
Adjudicated no-change: 409/422; EntryPointsSet boot-fenced; WakeDetected/Tap unfenced; runtime-toggle
limitation documented; hardware caveats acceptable for CPU/RSS delta only; exit codes cosmetic.
