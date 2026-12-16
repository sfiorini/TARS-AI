# M2 P5a — round 2 delta, opencode/deepseek-v4.1-flash-free (variant high)

Scope `4c59090..887e99e` (7 fixes). Local: 954/2 skipped, mypy 18 files, ruff clean.
All round-1 findings FIXED. New P3s:
- **[P3] Boot-less bus CancelTTS/FlushStream/PlayAck active path can fence a colliding turn after
  a boot advance** (narrow: requires a bus effect to outlive a core restart — core owns BusServer,
  so normally impossible). Reproduced in-process: boot1 (5,3) live → boot2 (1,1) live →
  CancelTTS(turn_id=1) kills live boot2 reply. Fix: stamp bus effects with boot (or gate active
  path); until then record beside the "bus effects carry no boot token" caveat.
- Minor notes: retry sender HO-liner behind one failing event (bounded); race test uses patched delay.
**SIGN-OFF: APPROVED**
