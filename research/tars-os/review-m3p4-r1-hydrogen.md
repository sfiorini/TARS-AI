# M3 P4 — round 1 review, antigravity/gemini-4-hydrogen (xhigh)

Scope `9e41993..6467e60`. **SIGN-OFF: REJECTED** — 1 P0, 1 P1, 3 P2, 2 P3 (all verified).

## P0
- **[P0] Same-origin browser GET /api/memory/* omits Origin → 403; breaks /memory + 429 lockout.**
  WHATWG Fetch: browsers attach Origin only when tainting cors, mode websocket, or method not GET/HEAD
  (and Origin is a forbidden header). Same-origin fetch("GET") from http://localhost:8000/memory has
  basic tainting + GET → no Origin → require_auth rejects (origin None != allowed) 403; after 10
  attempts 429 rate limiter locks out /api/mode and /api/tap too. Tests inject Origin on GET (AUTH).
  Fix: reads require Authorization: Bearer always; on GET allow absent Origin unless Sec-Fetch-Site
  present and not same-origin; keep strict Origin 403 on mutations (POST/PATCH/DELETE); reject GET
  with mismatched Origin. Update docs + tests + real-browser verify.

## P1
- **[P1] Unbounded 64-bit ints in path/query/due_at → SQLite OverflowError → HTTP 500.**
  ReminderPatch.due_at Field(ge=0), entity_id Query(ge=1), Path ids(ge=1) no le=2**63-1; `_call`
  doesn't catch OverflowError. Verified 6 endpoints return 500 with 2**63. Fix: le=(1<<63)-1 on all;
  map OverflowError cleanly.

## P2
- **[P2] UI reminder Save truncates seconds on text-only edits + ignores cleared text.**
  toLocalInput formats YYYY-MM-DDTHH:MM (drops seconds); save-reminder always sends due_at_iso when
  .r-due non-empty → "in 30 seconds" reminder rescheduled up to 59 s earlier on text edit. Clearing
  .r-text while due populated skips text, sends due only, 200 OK "saved", old text reloads.
  Fix: track original strings; reject empty text; send only changed fields; preserve seconds (step=1).
- **[P2] TOCTOU poller vs PATCH reminder:** due_reminders() checks under lock then releases and runs
  clock_synced outside; mark_reminder_fired filters only id+status pending; PATCH reschedule during
  window still marked fired and speaks stale text. Fix: atomic claim (due_at <= now inside one txn)
  returning claimed row, use claimed text.
- **[P2] Reminder search only oldest 500 (ORDER BY due_at,id across all statuses; old fired rows hide
  active) + unanchored substring matching (q=cat matches "plan vacation").** Verified: 500 fired
  reminders hide active "buy milk for cat". Fix: word-token match; pending-first/newest search.

## P3
- **[P3] N+1 loops + cross-lock snapshot skew** in _entities_payload / _facts_payload: index_row per
  fact (up to 500 locks) instead of index_rows_for_refs; aliases_for_entity/facts_for_entity per
  entity (up to 1002 locks) hydrating full facts for len; active_fact_count > fact_count possible under
  concurrent writes. Fix: batch/single-lock snapshot.
- **[P3] Test gaps + stale web.py docstring:** no cancelled status list/PATCH 409 test; page escaping
  test doesn't verify <script>/attribute payloads; GET Origin injected; web.py:1 "Reads are open"
  stale. Add tests + docstring.
