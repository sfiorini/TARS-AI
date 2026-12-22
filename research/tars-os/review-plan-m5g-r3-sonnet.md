# M5-G gap plan — review R3 delta, claude-sonnet-5-6 (medium): APPROVED

Scope: `e1924b8..478e87b`. All R2 findings (both reviewers) resolved. No deadlock found in the worker lock.

- **[P2] A fence refusal would latch a servo fault by default.** The fence sits after
  `output_started = True`; the failure branch sets `_faulted` unless the cancel generation changed
  (`servo.py:1143-1147`, ~`1215-1245`). State that refusal is a cancellation: verified disarm, no fault
  latch, session enable kept; test that the next cue is accepted. A failed disarm readback still faults.

G1: APPROVED · G2: APPROVED · G3: APPROVED (subject to D1/D2) · G4: APPROVED

SIGN-OFF: APPROVED
