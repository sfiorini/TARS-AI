# M7 P3b R1 — deepseek-v4.1-flash-1017: REJECTED (2 P2 + 4 P3)
P2: auto mixed round discards native search results it just obtained; L28/L29 register gates flipped accepted by editing rows without verification/owner decision.
P3: chat tool-call parser hard-fails split id/name deltas + name concat duplicate; client-function schema 400 misclassified as native refusal disabling native; red-baseline record 7 vs 19/22; deploy prerequisite [web].api_key for default auto not called out.
Verified 197 focused/527 selection/full suite/mypy/ruff, 2 mutations killed.
