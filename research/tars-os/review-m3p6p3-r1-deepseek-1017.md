# M3 P6 P3 R1 — deepseek-v4.1-flash-1017 (max): REJECTED (1 P2 + 5 P3)
P2: working summary duplicates compacted turn (summary + turn line). P3: 600-char summary dropped under tier pressure;
ask_reminders matches remember/due to; reminder due rendered UTC vs local parse; plan claims all reminders + idle/CloseSession;
upsert_session_summary older updated_at raises RuntimeError.
