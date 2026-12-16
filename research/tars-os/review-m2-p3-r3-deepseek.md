# M2 P3 — round 3 delta, opencode/deepseek-v4.1-flash-free (variant high)

Scope `fb033a4..d4f09d6` (6 fixes). Local: 815/2 skipped, mypy 15 files, ruff clean.
All round-2 findings FIXED (ffmpeg stderr DEVNULL; loudness gate restated; ack env precedence;
ack fast-path + reset; open-epoch fence; non-vacuous DSP tests). No new code defects.
One new P3 doc-only: evidence hot-side bound named −14.70 while the same paragraph named prodpipe
−14.80 as the bounded extreme — fixed by the orchestrator (bound now the hottest observed,
per corpus: −14.80 prodpipe, −14.70 offline).
**SIGN-OFF: APPROVED**
