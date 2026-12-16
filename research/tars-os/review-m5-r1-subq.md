# M5 Accepted-limitations — round 1, pi/opencode-go/subq-savant-1.4-free (thinking max)

Scope `6261da8..16b4b82` + archive M5-evidence. **SIGN-OFF: APPROVED** — P2 + P3s:
- [P2] L5/L6 point at wrong guard files (node-skip pin is test_memory_api.py:911; MemoryMax value
  pin test_m5_limitations_guards.py:64; test_deploy_units only presence); fix cells + header +
  STATE/design lists.
- [P3] barge-in absence guard covers only audio/tts exact call names (aliases/other modules pass);
  scan all src/tarsos, check imports.
- [P3] MemoryMax guard blind to *.service.d/*.conf drop-in overrides (read unit + drop-ins).
- [P3] node-skip guard only node-absent branch; add sibling node-present executes test.
- [P3] L7 live-sim numbers not traceable to cited evidence (they live M2-P6-evidence:313
  0.406/0.762/0.908; M2-P5b-live-verification:35 0.72/0.40 vs 0.79; M2-closure:31 0.40–0.72 vs
  0.79); 0.40–0.91 range mixes runs.
- [P3] Register header overclaims: English-only (D8) and S4 thermal rerun absent.
- [P3] STATE stale: :91 omits L11/L12; :65 "M6 L6 + M10 soak" should be M5 L6 + M9 soak.
- [P3] "Decision" column promises owner decisions but six rows cite milestone/design records —
  reword header to "(owner or milestone record)" or add refs.
