# M5 P1 — round 2 delta, pi/opencode-go/subq-savant-1.4-free (thinking max)

Scope `cf8e1eb..b8c028d`, 91 m5 cases. **SIGN-OFF: APPROVED** — all R1 findings FIXED (several reds
verified in worktrees), new P3s: baseline_state unreadable for None; doc latency sign; voice live
example missing `--confirm-live-delete`. Applied `df6571f`/`17f3b49`. Non-blocking thin notes:
`snapshot_max_ids` uses list_reminders(limit=1000); IDLE-wait default not a CLI flag; dry-run counts
filenames only.
