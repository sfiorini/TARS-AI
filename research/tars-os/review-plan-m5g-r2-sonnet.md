# M5-G gap plan — review R2 delta, claude-sonnet-5-6 (medium): REJECTED

Scope: `9bc8e10..e1924b8`. All R1 findings resolved except lease end (partly).

1. **[P1] "Existing graceful abort" does not recover to standing, and tap/wake cannot reach it.**
   `_abort` completes recovery only if the authored tail already started; otherwise arms off, legs held.
   Suspended runtime drops tap/wake (`maintenance_owner.py:1589-1628`, `servo_main.py:394`).
2. **[P2] No sequence gets a lease from its compiled worst case.** 30 s cap; voice renews from the
   frame observer (`maintenance_owner.py:189,479,1264-1292`).
3. **[P2] Physical approvals expire 24 h after qualification** (`movement_store.py:58,1976-1983`);
   applies to voice movement too. Owner decision needed.
4. **[P3] Amendment must also name P8 §7 and the L41 arms-only wording.**

Live provider swap: safe; consolidation proposer keeps its startup provider and must be rebuilt.

SIGN-OFF: REJECTED — G3's interruption endings rely on a graceful recovery that does not exist and on
a tap/wake path that never reaches the owner.
