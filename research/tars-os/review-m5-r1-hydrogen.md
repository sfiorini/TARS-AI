# M5 Accepted-limitations — round 1, antigravity/gemini-4-hydrogen (xhigh)

Scope `c2858e2..16b4b82` + archive M5-evidence `4076b28e`. **SIGN-OFF: REJECTED** — 1 P1, 3 P2, 1 P3.

## P1 — material documented MVP limitations omitted from register
L1–L13 present as "every MVP limitation accepted on record" but missing:
1. No camera/vision in MVP (presence=UNKNOWN, D6; design §4/gate line 249: short <1.2 s bystander
   follow-ups admitted via rule (c) without camera is "a real limitation"; vision/face gating and
   security mode excluded from MVP).
2. English-only MVP (D8; languages={'en'} enforced stt/tts/llm; Italian Parakeet Phase 2 RAM trade;
   owner is Italian speaker — S1).
3. No local LLM in MVP / remote brain dependency (D17; only stub/openai-compatible/anthropic;
   Qwen3-0.6B unimplemented → real conversation fails offline).
4. Turn latency ~3.0 s median (~0.8–1.0 s over §5.5 budget), batch-only STT (no partials), Smart
   Turn reserved/startup-refused (M2-P6/P4 evidence).
5. tars-audio MemoryMax=1G tight headroom (M2-P45 736 MB VmHWM, ~26% spare "thin for additions");
   S4 original thermal 77.4 °C FAIL + continuous-synthesis rerun owed (M2 clip-paced 70.3 °C).
6. memory.py PRAGMA synchronous=NORMAL durability trade-off (M3 P1 accepted; recent explicit
   facts/reminders may be lost).
Also fold tars-audio 736 MB into L6; note/link D7 GPL-3.0 tts isolation and D1 deferred servo
kill-path caveat.

## P2
- **L5/L6 cite swapped/wrong test paths:** L5 skip test is in test_memory_api.py:
  test_page_helpers_skip_reason_names_node_absent (not test_m5_limitations_guards.py); exact
  MemoryMax=1G test is test_m5_limitations_guards.py::test_memory_max_is_exactly_1g
  (test_deploy_units.py only checks presence). STATE §6/§7 and design §18 risk list only one file.
- **L2 guard only store primitives:** test_reminder_claim_rollback_fired_once_sequence exercises
  MemoryStore only; no CoreLoop test asserting status=='fired' at TTS dispatch entry / second poll
  sees no due reminder / pre-first-frame failure rolls back. Speak-then-mark regression would pass.
- **Inaccuracies L7/L3/L11/STATE:** L7 "short <1.2s → UNKNOWN → rule (c) only" — without an anchor
  (ever_enrolled False) short turns pass rule (b) (≥2 tokens) (live M2-P6 24 admissions); rule (c)
  only when ever_enrolled. L3: wake bypasses the ENTIRE addressee gate (not only rule (a)); TV /
  other-human risk, while TARS Piper voice scored 0/100 and 0/2 robot speaker playback (S1/M2-P4).
  L11 should note classic pairs with TARS_TTS_SPEAKER=0. STATE line 91 omits L11/L12 pending list;
  line 65 stale "M6 L6 + M10 soak" → M5/M9.

## P3
- Guard hardening: barge-in AST guard scans only audio.py/tts.py for direct calls; scan all
  src/tarsos/*.py + assert UserBargeIn imported only in domain/reducer; MemoryMax guard misses
  *.service.d/*.conf drop-ins and whitespace around '='; test_v5 pin mislabeled "# L11 parity guard"
  (L11 is classic; v5 parity note); M5-evidence commit list missing 16b4b82.
