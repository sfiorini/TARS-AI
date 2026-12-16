# M2 P5a — round 3 delta, opencode/deepseek-v4.1-flash-free (variant high)

Scope `887e99e..e1387b9` (5 fixes). Local: 965/2 skipped, mypy 18 files, ruff clean.
All round-2 findings FIXED; no new defects (traced token-cancel ordering under _epoch_lock,
boot_init-vs-concurrent-new-reply, _fail_turn vs newer turn). Minor pre-existing narrow window
(boot-less PlayAck before boot_init processed) recorded as the legitimised window.
**SIGN-OFF: APPROVED**
