# M5-G gap plan — review R3 delta, gpt-6.2-sol (medium): G1/G2/G4 APPROVED, G3 REJECTED

Scope: `e1924b8..478e87b`. R2 findings resolved except the first-burst fence and lease budget.

- **[P1] First-burst predicate runs before blocking register reads.** `send_burst` reads MODE1/MODE2 before
  writing; expiry or cancellation during those reads can still energize (`servo_hw.py:405`, `servo.py:1161`).
- **[P2] Nonblocking acquisition leaves the store lock hold unbounded** (`movement_store.py:634`).
- **[P2] The lease formula omits time outside runner phases** (`maintenance.py:109,391`, `servo.py:1190`).

G1: APPROVED · G2: APPROVED · G3: REJECTED · G4: APPROVED

SIGN-OFF: REJECTED — G3 can emit its first powered burst after the cue loses authorization and needs a
first-write fence.
