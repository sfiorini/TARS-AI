# M5-G5 C3a code review R4 (Sol)

[P3] [memory.py:2123](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c2a/src/tarsos/memory.py:2123) The lighter source-turn query still missed the laptop timing target in both run orders. With 30 matching risotto episodes of 30 turns each, p50 was 1.379 vs 0.836 ms and 1.448 vs 0.919 ms against `9725bdf`, exceeding the +0.5 ms target by 0.043 and 0.029 ms. Profile the join and row construction while preserving the single ordered read. The Pi latency gate remains unverified.

The abbreviation and sentence-boundary fixes passed. I verified source-turn ordering and attribution for the owner, another speaker, a blocked turn, an unknown speaker, and TARS. Ordinary questions and the new separator cases kept TARS’s words out of recall, while explicit requests returned them with the label. Five focused test files passed. The new cases reproduced all four findings on the parent commit. `tests/test_recall.py` had no round-four edits, and the checkout stayed clean.

SIGN-OFF: APPROVED — the round-three correctness findings are closed, with a nonblocking laptop timing shortfall.
