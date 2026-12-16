# M3 P1 — round 1 review, pi/opencode-go/subq-savant-1.4-free (thinking max)

Scope `8d9c576..fda282d`. Independently: laptop 1130/3 skipped (×2), Pi scratch 1133, test_memory
30/30 both, mypy 20 files, ruff clean. **SIGN-OFF: APPROVED** — no P0/P1/P2; 9 P3s.
All 5 spec corrections CONFIRMED.

## P3s
- Vec-maintenance tests masked by active-index join: swapping _TRIGGERS_VEC for _TRIGGERS_BASE still
  passed the delete test (raw memory_vec still had the row). Fix: assert raw memory_vec state.
- Orphan vec rows under vec-less open → delete → insert can ALIAS a reused memory_index rowid (wrong
  vec↔text pairing) and consume KNN slots. Fix: purge orphans on vec-enabled open (or P2 over-fetch).
- `synchronous=NORMAL` trades durability: explicit facts/reminders commits may not survive power loss;
  document choice (maybe FULL on explicit path).
- Entity identity edges: no UNIQUE speaker_id + fetchone no ORDER BY (duplicate silently shadows);
  NOCASE folds ASCII only (José); add_alias merges UNIQUE + FK IntegrityError into ValueError.
- delete_entity deletes relationships/reminders BEFORE checking entity exists → unknown id destroys
  them; outbox rows for facts remain; turns.speaker_entity_id dangles.
- due_reminders spawns timedatectl every call even with no pending time reminder.
- Fail-soft boundary narrower than docstring (only import/load/probe absorbed; other exceptions or
  vec0 DDL failure abort construction).
- `:memory:` documented but untested.
- Only idx_facts_active — turns/reminders/outbox full-scan (fine at MVP; schema v2 later).

## Adjudications
entity-delete cascades ACCEPT; due_reminders time-only ACCEPT (caller must filter pending_reminders
by trigger_type); ref_table turns ACCEPT; no indexes v1 ACCEPT; stale vec slot ACCEPT (P2 over-fetch);
clock_synced fail-closed ACCEPT; licence ACCEPT; transient laptop flake NOT REPRODUCED (keep flagged).
