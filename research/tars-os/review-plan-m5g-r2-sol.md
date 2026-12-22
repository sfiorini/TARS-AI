# M5-G gap plan — review R2 delta, gpt-6.2-sol (medium): REJECTED

Scope: `9bc8e10..e1924b8`. R1 findings resolved except consent, cue fence and interruption endings.

1. **[P1] Session-scoped arming consent needs affirmative owner approval**, not notice and veto.
2. **[P1] First-output hook cannot give a worker-only playback fence:** it runs on the servo thread, takes a
   blocking store lock, and enters before driver init (`servo.py:1134`, `maintenance_owner.py:1097`).
3. **[P1] Abort can stop an action phase without returning to standing** (`maintenance_owner.py:1589`).
4. **[P1] A third store source inherits ordinary CLI test and voice dispatch** (`movement_store.py:471,2238`).
5. **[P2] An expired prepare can strand the shared reservation** (`maintenance_owner.py:996`).
6. **[P2] Live provider swap leaves consolidation on the old provider** (`core.py:3785`).

SIGN-OFF: REJECTED — Lock the session-consent exception with affirmative owner approval and correct
the first-output, interruption and expressive-dispatch contracts before implementation.
