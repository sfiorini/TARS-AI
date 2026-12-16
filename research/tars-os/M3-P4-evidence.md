# M3 P4 — memory API + /memory page: evidence

**Closed:** approved 2/2 after R2 (Hydrogen APPROVED with 1 new P3 — `:00`-seconds compare — fixed in
`6e28e28`; subq APPROVED). R1: both REJECTED (P0/P1 browser omits Origin on same-origin GET → 403 /
429 lockout; int64 overflow → 500; poller/PATCH race; UI Save seconds/empty text; reminder search
substring/cap; delete_fact ghost outbox; N+1; framing/test gaps). R1 fixes `e073aef..6d6130e` +
`3c7c9d1`/`1c35e58`; final `6e28e28`. **Deployed `6e28e28`**, doctor 9/9.

## Auth model (final)
- Every `/api/memory/*` route: `Authorization: Bearer` token required (401 without/bad).
- GET/HEAD reads: absent `Origin` allowed (browsers omit it on same-origin GET); 403 only if `Origin`
  present and wrong or `Sec-Fetch-Site` present and not `same-origin`.
- Mutations (POST/PATCH/DELETE): strict `Origin` required and `== allowed_origin`.
- `GET /memory` static page: unauthenticated, no data/token, `X-Frame-Options: DENY` +
  `Content-Security-Policy: frame-ancestors 'none'`; token only in tab `sessionStorage`.

## Live operator walkthrough (Pi, real browser over SSH tunnel, deployed stack)
- `/memory` loaded over `ssh -fN -L 8000:127.0.0.1:8000`: status "Loaded."; entity Owner with the
  seeded fact listed; pending reminder listed (same-origin GETs with no Origin succeeded — the P0
  bug would have blocked this).
- Search `cat` returned the seeded fact and reminder.
- Reminder text edited via UI → "Reminder saved." (PATCH with Origin).
- Fact deleted via UI → "No facts for this entity." / entity "0 active / 0 facts".
- Reminder deleted via UI → "No reminders."
- Robot DB after: 0 facts, 0 reminders, 0 index rows, Owner entity only; tunnel closed.
- Unauthenticated `GET /api/memory/facts` without token → 401.
- Pending reminder survived a real `systemctl --user restart tars-core` (still `pending`), then
  deleted. Doctor 9/9 after deploy.

## Suites
Laptop 1553 passed / 4 skipped; Pi 1555 passed / 2 skipped (node-executed page-helper tests skip on
Pi — laptop-only execution); mypy strict 27 files; ruff clean; no default-path DB.
