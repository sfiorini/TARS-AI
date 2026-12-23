# M5-G1 Personality — evidence

**Status (2026-12-22):** merged to `main` at `9256875` (branch `claude/m5-g1-persona`, `44b9acf`..`2ab26d5`), pushed.
**Not deployed.** Owner character check: **passed, 5 of 6** (2026-12-22).

## Reviews
- R1 at `4df49a9`: Sonnet and Sol both REJECTED (failed directory fsync called "not changed"; cancelled turn could write).
- R2 at `ab6bd96`: both APPROVED, with P2/P3 leftovers. R3 at `59974d7`: both APPROVED.
- `2ab26d5` (malformed numbers, docs wording) answers both R3 number findings; read by the orchestrator, not re-reviewed.
- Accepted residual: revision reuse after two corruptions and a restart within about a microsecond (Sol R3 P2).
- Ledgers: `review-m5g1-r{1,2,3}-{sonnet,sol}.md`. Implementer: claude-haiku-5-5 (high).

## Verification by the orchestrator (merged `9256875`)
- Laptop: 3,744 passed, 7 skipped. mypy 52 files, ruff, diff check clean.
- Pi scratch: 3,738 passed, 12 skipped, **1 failed** (below). `59974d7` earlier: 3,730 passed, 12 skipped, 0 failed.
- Services stayed up, 0 restarts; `tars-servo` inactive; no hardware output.

## Pi tests that fail under load (not caused by G1; fix in M5-G3)
1. `test_motion_p4_e2e.py::test_reply_clauses_gesture_the_servo_end_to_end` (`gesture_peak` never seen). Failed once at `ab6bd96`.
   Side by side under equal load: `b9c0209` 8 of 16 failed, `ab6bd96` 8 of 12 failed. Alone: 10 of 10 pass.
2. `test_voice_movement_core.py::test_every_hardware_catalog_branch_...[neutral_legs]`. Failed once at `9256875`: owner accepted
   about 1 s after the request, core refused and aborted, nothing moved. Most likely cause (inferred, not reproduced):
   the fixed 0.4 s `voice_accept` RPC timeout in `_execute_voice_movement`, code G1 does not touch. Alone 5 of 5
   pass; whole file 57 of 57 pass. G3 should also consider whether a loaded robot could refuse a real voice move this way.
- The first comparison heated the Pi to 81.2 C and set the historical throttle bits (0xe0000); it cooled to ~69 C. The servo
  service ignores historical bits.

## Character check
- `scripts/m5g1_persona_samples.py` on the Pi scratch copy, production provider (`openai-compatible`, `auto-fast-free`), 6 pairs at humor and
  sarcasm 0 versus 90, shuffled; key not opened before the owner answered.
- **Result (2026-12-22): owner picked 1B 2B 3A 4B 5B 6B; key 1B 2B 3A 4B 5A 6B. 5 of 6, target at least 5: PASS.** The miss is the router
  instruction, where both replies are plain by design. The owner calls the amount of humor about right; dials stay at their defaults.
- Factual restraint: neither reply claims to have waved. One reply says TARS has no arms, which is false. The prompt gives the
  model no facts about its own body. The owner approved a body description: plan amendment A8, M5-G3.
