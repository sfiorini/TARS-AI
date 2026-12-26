# M5-G5 plan review R5 (Sol)

[P3] §1.6 — Anchor the post-admission test to the snapshot read. The table still says “between guard and commit.” A test that replaces the turn after the guard returns could miss the interval immediately after the snapshot read. Pause after that read and before the insert, replace the turn, and assert that one row is stored and no confirmation is spoken for the old turn.

I checked `cd51b74..f97b295` against both round 4 reports, the Chat and Responses replay paths, the reminder transaction and live-turn snapshot, and the relevant tests. Both P2 findings are resolved. The plan replaces malformed arguments with `{}` in the outgoing copy and preserves the paired error result. The reminder guard checks the clock first and makes the snapshot read the admission point.

The plan preserves unchanged argument strings and rejects an ambiguous “at 8:00 in the evening.” The existing “call Bob for tomorrow at 9:00” ambiguity remains deferred at P3, as allowed in round 4. No tests ran and no files changed.

SIGN-OFF: APPROVED — both round 4 blockers are resolved and the delta introduces no blocking defect.
