# M5-G gap plan — review R1, claude-sonnet-5-6 (medium): REJECTED

Scope: `docs/plans/2026-12-22-m5-gaps.md` at TARS-OS `9bc8e10`, full and cold, read-only.

- **[P0] G3 legs unpowered while arms move.** Arms-only `arm()` leaves ch0-3 FULL_OFF on a standing
  robot; owner reported isolated arm moves tip TARS; the P6 retest had held legs (`servo.py:1150,1336`).
- **[P1] G3 tooling cannot approve co-speech clips.** Store knows only catalog/user movements; clips
  lack recovery phases; key namespace collision; constant `library_revision`.
- **[P1] G3 "conversation envelope" undefined/untestable.** No finite trajectory set to qualify or hash.
- **[P1] G3 owner-side arming has no thread/race design.** Approval needs disk/lock work off the 50 Hz
  thread; single `_pending_arm`; generation recheck needed in `first_output_guard`.
- **[P1] G3 lease end.** `return_to_neutral` leaves emotion/breath; unhandled expiry latches a fault
  and exits 4; expiry disarms at once.
- **[P1] Exclusion undecided and already broken.** Readiness requires no emotion deadline, which is set
  even while disarmed: one happy reply refuses voice movement/maintenance for 30 s.
- **[P1] Arming snaps arms to `arms_ready` on every reply, unattended.**
- **[P2] P8 §6.2 amendment not spelled out; no runtime off switch.**
- **[P1] G2 "sad lowers" impossible:** arm joints are at `norm_min` in `arms_ready`.
- **[P2] G2 selection underspecified** (clip mapping, neutral clear, handshake seam, no recall floor).
- **[P2] G2 shared emotions file breaks Studio preview** (per-document emotions).
- **[P2] G1 grammar lacks input normalization**; history/memory handling unspecified.
- **[P2] G1 persona writes lack a single-writer/revision contract.**
- **[P1] G4 settings precedence/startup failure unresolved** (secrets TOML, tts-side consumers, assets).
- **[P1] G4 open SSE can hang core shutdown** (inferred).
- **[P2] G4 Live data sources, cached health, auth-failure bucket, token key.**
- **[P2] Ordering:** G1/G2 overlap in core; freeze assets/bindings before P5. Cuts offered: persona
  scaling, blending/breath/envelope, handshake, SSE, voice/DSP editing.
- **[P3] Section 0:** `/memory` CSP overstated; mixer/emotion state advances while disarmed.

SIGN-OFF: REJECTED — G3 would move the arms with unpowered legs through an approval path that cannot
handle co-speech clips, and G2 and G4 contain unimplementable or unresolved requirements.
