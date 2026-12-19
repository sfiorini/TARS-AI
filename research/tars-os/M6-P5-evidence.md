# M6 Motion P5 — Studio v2 authoring UI + procedural twin (closure evidence)

Status: **CLOSED** — implemented, formally reviewed 2/2 after R1–R4, deployed `2026-12-18`.
Deployed commit: `a5008f1` on top of P5 implementation `2805465`, R1 fixes `0b12369`, R2 fixes
`03a8cd2`, R3 fix `6957355`, docs commits `a681e56` (STATE exclude), `841a1fd`, `a5008f1`.
Robot `tars`: `tars-core` active (boot_generation `56-a7788338…`), state IDLE normal;
`tars-servo` intentionally inactive/disabled (stopped earlier at owner request, de-energised);
doctor 8/10 with expected `pca9685` + `servo_unit` failures until M6 P6 hardware session.

## Delivered
- `GET /studio` static offline authoring page (vendored Three.js 0.187.0 MIT, exact upstream
  `three.core.js` sha256 `613e370f…` recorded in THIRD-PARTY.md + `.gitattributes`), procedural
  boxy segmented TARS twin (no fork STLs), per-joint sliders + numeric fields, named-pose
  palette, multi-track Motion v2 timeline (segments/ease/duration/marks/holds), client-side
  emotion-overlay preview matching mixer semantics (override/add blend, cumulative holds,
  mask-aware); never commands hardware/servo/bus (no PlayGesture/effects seam). Gamepad capture
  deferred (L39).
- Authenticated Studio API (`src/tarsos/studio_api.py`, same token/Origin/read-only/rate rules as
  `/memory` + 120 req/IP/min): `GET /api/studio/motions`, `GET /api/studio/motions/{name}`,
  `PUT /api/studio/motions/{name}`. Saves validated against Motion v2 schema before atomic write
  to gitignored `models/motions-user/` (shipped `models/motions/` read-only 409); collision-safe
  generated-pose allocation with content-hash + segment-index ownership proof before reuse/
  reclaim; preserves user/shared/ambiguous poses; canonical `arms_ready` reference matches
  `tars_servo.toml`; catalog quotas (200 files/8 MB, projected under lock), bounded 1 MB body,
  duplicate-key/non-finite/lone-surrogate rejection, FIFO-safe non-blocking descriptor-relative
  no-follow reads/writes, case-insensitive HTML asset block keeping CSP/XFO on `/studio` only,
  stale temp sweep, parent-dir fsync, prototype-safe clip drafts.
- Deploy excludes: `models/motions-user` added to mandatory rsync excludes in STATE + deployment
  docs/warning so `rsync --delete` cannot erase authored clips.
- Limitations L39/L40 added (simulated preview/uncalibrated twin/gamepad deferred; blend
  conversion bounded by [-1,1]; ambiguous legacy poses retained; repeat blocks flatten on
  edit+save; out-of-band local edits require reload).

## Review rounds
- R1 (qwen4-max + gpt-6.3-astra medium): both REJECTED — 3 P1 (deploy could erase authored clips,
  pose-prefix collision deleted user/shared poses, fresh doc arms_ready conflicted with
  tars_servo.toml), 8/6 P2/P3 (timeline grid wrap, additive preview/save divergence, preview vs
  serialization mask/holds, lost edits on clip switch, `/studio/assets/index.html` CSP bypass,
  overflow/lone-surrogate 500s, save quota overflow blocking library, pathname TOCTOU, vendored
  three.core.js one-byte deviation/hash, missing pins, corrupt-shipped list/GET mismatch,
  repeat/stale-timeline edges, atomic-save nuances). Fixes `0b12369`.
- R2 both REJECTED: fd leak `os.scandir(os.dup(fd))` (P1/P2), lone-surrogate keys 500,
  repeated-save pose accumulation (1001→4001 poses), Fresh→Add blend baked offsets, FIFO
  blocking named read, Object.prototype draft names, case-variant INDEX.HTML CSP bypass. Fixes
  `03a8cd2`.
- R3: qwen4 APPROVED (8/8 mutations); astra REJECTED — reclaim could delete user-authored pose
  matching full generated pattern (`studio_1_c_home_1`). Fix `6957355`: require recomputed
  content-hash + segment-index + unique prior reference proof; preserve ambiguous; regression.
- R4 both APPROVED at `a5008f1` (both mutations independently killed; idempotent 4-save stable
  size, overlap/shared/user posed preserved). Ledgers `review-m6p5-r{1,2,3,4}-*`.

## Verification
- Laptop full **3,023 passed / 7 skipped**; Pi scratch full **3,018 / 12 skipped** (Node helper
  tests skip honestly on Pi as L5); Studio focused 39; mypy strict **42 files**; ruff clean both.
- Mutations: 7 (initial) + 7 (R2) + 2 (R3) implementer + independent orchestrator/reviewer kills
  (fd leak restore, surrogate validation removed, pose reuse disabled, reclaim removed,
  blend conversion removed, O_NONBLOCK removed, Object.hasOwn removed, exact-case asset check
  restored, shipped-409, rate threshold, body cap, CDN needle, PlayGesture needle).
- Deploy verify: `/studio` 200, `/memory` 200, `/studio/assets/three.module.js` 200,
  `/studio/assets/INDEX.HTML` 404, `/api/studio/motions` 401 unauthenticated, authenticated list
  returns 6 shipped clips, `GET wave` 200; `tars-servo` inactive/disabled; doctor 8/10 (only
  expected pca9685/servo_unit failures while servo disabled). No hardware/motion commanded.

## Residuals
- L39: procedural twin is a visualization, not calibrated kinematics; gamepad capture deferred.
- L40: blend conversion bounded by Motion v2 [-1,1] (rejected with draft preserved); ambiguous/
  legacy generated-looking poses retained (may accumulate unused poses; bounded 413);
  repeat blocks flatten on edit+save; out-of-band local edits require reload.
- Local filesystem substitution TOCTOU mitigated with descriptor-relative/no-follow/bounded
  reads; same-user local attacker out of threat model.
- Next: M6 P6 supervised hardware verification (owner go; robot secured/legs free), plus queued
  M7 P7 web auto-mode tool availability fix (plan approved/locked, implementation next).
