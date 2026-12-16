# M2 P2 (STT) — round 2 delta, opencode/deepseek-v4.1-flash-free (variant high)

Scope `c98b5a9..HEAD`. All round-1 findings **FIXED**: pre-roll seed (FIXED), word-timestamp
criterion amended in plan (FIXED), queued-result fencing (FIXED), deadline boundary `>=` (FIXED),
dep pin 2.0.4 (FIXED), MemoryMax note (FIXED). New defects: none. Spot-checks clean: config
validation order, gen-fence semantics, seed framing contiguous (no double-feed), SileroVad
failures now inside clock-closing finally.
**SIGN-OFF: APPROVED**
