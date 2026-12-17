# M3 P6 P5 R1 — deepseek-v4.1-flash-1017 (max): REJECTED (1 P2 + 7 P3)
P2: core-profile POST duplicate short-circuit returns same-value semantic Owner fact without creating/promoting core;
core profile stays empty. P3s: relationships endpoint limit filters entities not relationships (later-entity unreachable);
fact write 503 on reused id with synced fact-upsert outbox key; live recall checker passes if both names active; non-Owner
core PATCH unchanged value 200 before 409; UI PATCH no-op claims new history; page/checker Owner/predicate case-sensitive
vs NOCASE store; limitations lacks Owner-attribution row. Verified 2428/7, 2432/3 Pi, 728 focused, mypy 33, ruff.
