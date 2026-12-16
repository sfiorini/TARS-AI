# M3 P4 — round 2 delta, antigravity/gemini-4-hydrogen (xhigh)

Scope `6467e60..1c35e58`. **SIGN-OFF: APPROVED** — all round-1 findings FIXED except one new P3
(unchanged `:00`-second reminder still sends due_at_iso on Save because browser datetime-local drops
":00"; reproduced on extracted helpers with origDue.slice(0,16)). Fixed orchestrator `6e28e28`
(epoch-seconds comparison + `:00` cases in test).
