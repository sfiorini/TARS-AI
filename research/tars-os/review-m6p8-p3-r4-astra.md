# M6 P8 P3 R4 delta — gpt-6.3-astra (medium): REJECTED (1 P2)
Both R3 P0s and the P3 disarm diagnosis are resolved. One new defect remains.

[P2] Mid-frame review expiry publishes false active health: src/tarsos/servo.py:1345 disarms successfully, but src/tarsos/servo.py:1049-1053 immediately republishes `active` when the expiry callback preserves completed review state. Verified with a virtual clock at 231 ms, which recorded `disarmed` followed by `active` while `loop.disarmed` remained true. Guard active health publication with `not self._is_disarmed` and add a regression test.

SIGN-OFF: REJECTED — Mid-frame review expiry can report active servo health after verified disarm.
