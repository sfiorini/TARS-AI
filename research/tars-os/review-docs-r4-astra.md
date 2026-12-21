# M6 P8 closure docs — review R4 delta, gpt-6.3-astra (medium): APPROVED

Scope: `git diff b66308f..f721de1` (one sentence in the `TARS_SERVO_CONTROL_SOCKET` row). The
`status` exemption list now matches `maintenance_control._serve_client`: peer uid always enforced;
session/boot/request-id/nonce, replay-table bookkeeping and reserved `_owner_` field rejection
skipped for `status` only, with no owner fields injected. No new inaccuracy.

SIGN-OFF: APPROVED
