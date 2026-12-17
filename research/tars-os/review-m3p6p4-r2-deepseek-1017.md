# M3 P6 P4 R2 delta — deepseek-v4.1-flash-1017 (max): REJECTED (new P3)
All R1 findings FIXED (delete ID scrub/reuse/joins/writes, unknown-speaker tests, turn salience tests, comments, wording).
New P3: _forget_entity_identity_locked nulls speaker_entity_id but leaves owner_attribution_blocked=0 -> deleted third
party's pending "I ..." turn consolidated into Owner relationship; set block in scrub + regression. Also plan latency
label ambiguity (middle triple is idle).
