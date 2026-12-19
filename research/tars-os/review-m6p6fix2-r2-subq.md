# M6 P6 fix #2 R2 delta — subq-savant-1.4-free (fallback): APPROVED (3 P3)
P3 runtime INA260 cadence now ~17Hz (anchored 60ms) vs documented 20Hz/test changed 8→7; restore phase-preserving single-slot advance without catch-up or update tests/comments.
P3 untested: hard ceiling/battery cutoff on non-counted reads (<50ms) survive mutations; add tests.
P3 probe-once delivery unpinned; mutate never-pop survives; assert second source() returns fresh values.
All R1 fixes verified; 6/6 claimed mutations independently killed.
