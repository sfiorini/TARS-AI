# M7 P6 wake-only fix R1 — deepseek-v4.1-flash-1017: REJECTED (1 P1, 1 P2, 3 P3)
P1: wake-tail guard covers [hit, hit+300ms) but the same transition starts the ack playback
(PlayAck → StartCapture; TTS plays cached ack) whose AEC residual is still live after guard end;
can still open a spurious WAKE turn. Recommendation: key guard to ack audible end
(max(WAKE_TAIL_GUARD_MS, ack_duration+decay)); add ack-shaped live-audio test. Inferred.
P2: epoch accounting unpinned — deleting armed/always-on _wake_fed_16k increment passes 13/13
(clamp masks it); realistic e<fed shifts trim by up to a block. Need mid-block armed/always-on
tests asserting _wake_hit_end_16k, buffer length, guard remaining.
P3: guard absolute-vs-StartCapture window semantics unpinned (mutation guard_from_now survives).
P3: dead defensive clamp + stale comments ("Wake/tap captures unguarded" line 119; anchor test
"~192 ms" should be ~96 ms).
P3: `effect.source is Source.WAKE` identity check on str-Enum; value semantics (`==`) used
elsewhere; string payload silently bypasses trim.
Orchestrator probe after R1: ack residual measured tiny (Silero max prob 0.002, peak −48 dBFS)
on the real path, but code gap remains for louder/longer acks → fix proceeds.
