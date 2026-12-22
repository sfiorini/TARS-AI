# M5-G gap plan — review R1, gpt-6.2-sol (medium): REJECTED

Scope: `docs/plans/2026-12-22-m5-gaps.md` at TARS-OS `9bc8e10`, full and cold, read-only.

- **[P0] G3 arming energizes an unverified posture**; legs FULL_OFF during arm motion, no shaft feedback.
- **[P0] G3 reply activity replaces fresh arming consent**; env flag and approvals survive restart.
- **[P1] Existing gesture effects cannot prove live playback** (no boot, expiry; emitted in THINKING).
- **[P1] Single return-to-ready rule conflicts with expiry and fault handling.**
- **[P1] Exclusion needs one shared owner-side reservation before arming.**
- **[P1] Sequence approval path cannot qualify a conversation envelope.**
- **[P1] G1 voice and web mutations lack a common commit boundary** (inferred).
- **[P2] G1 grammar underspecified against live registry and ASR output.**
- **[P2] G1 persona behaviour has no pass criterion**; rule priority and dial-set amendment missing.
- **[P2] G2 assets, classifier and Studio integration**; neutral/reset semantics; near-total abstention passes.
- **[P1] G4 settings file can split core and TTS or prevent startup.**
- **[P1] G4 Live lacks an authoritative transcript projection and bounded delivery contract.**
- **[P2] G4 CSP and token precedents differ; D3/§11 amendment unrecorded.**
- **[P2] Baseline facts and qualification ordering need explicit contracts.**
- **[P3] Extra mechanisms (new clips, persona scaling, SSE, full doctor view) enlarge the MVP.**

SIGN-OFF: REJECTED — Define a physically supported startup, fresh operator consent, and an
owner-enforced authorization and disarm lifecycle before implementing co-speech arming, and resolve
the persona and web state contracts before locking the plan.
