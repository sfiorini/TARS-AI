# M7 Web access P5 — configurable wake-ack phrases (CLOSED 2/2, deployed 2026-12-18)

Plan `docs/plans/2026-12-17-m7-web-access.md` (P5). Implementer `qwen_code_1/deepseek-v4.1-flash-1017(openai)`
(fallback; `pi/tokenrouter/z-ai/glm-5.3-flash-free` failed twice on stream timeout before edits).
Base `59bce6c`. Implementation `467c51f`; R1 fixes `03eabe9`; docs closure `36a3b21` (pushed to origin/main).

Features: wake-ack phrases configured by `TARS_TTS_ACK_PHRASES` (JSON array or comma-separated)
overriding `[tts].ack_phrases` in the secrets file; default stays `Yes?`; strict validation
(at most 8 phrases of at most 120 chars, whitespace collapse, case-insensitive dedupe, reject
non-strings/empty/control chars) with fail-soft `load_ack_phrases_or_default()` warning and
falling back to `Yes?` on empty/invalid/unreadable/malformed optional config; env is read before
the secrets file so valid env survives broken/unreadable/non-table secrets. Per-phrase cached WAV
`ack-<voice>-<speaker>-<dsp_hash8>-<phrase_hash12>.wav` (gitignored); missing cache regenerates
only that phrase; corrupt/wrong-format/empty cache fails closed; duplicate cache paths refused.
Startup warms every configured phrase once; consecutive acks rotate deterministic round-robin
without immediate repeat and zero re-synthesis (≤80 ms path). Explicit `TARS_TTS_ACK_FILE` or
`ack_path` wins as a single user-managed clip, disables rotation, logs warning when >1 phrase
configured. Docs deployment env table/description + limitation L36; P4 web filler loader
untouched.

Formal R1 (`467c51f`): qwen4-max REJECTED (F1 false-green provider phrase→path/warm wiring
mutation survived; F2 format-guard test, F3 isolation, F4 env-first observation, F5 docs nit);
deepseek-1017 APPROVED (6 P3 incl. same provider wiring, duplicate paths, ambient
`TARS_TTS_ACK_PHRASES` leak, env-vs-secrets precedence). Self-review conflict disclosed:
deepseek-1017 both implemented P5 and reviewed it (owner kept reviewer crew unchanged).
R2 delta (`467c51f..03eabe9`): both qwen4-max and deepseek-1017 APPROVED. All R1 items fixed
and independently mutation-pinned (collapsed provider paths, open-warm removal, duplicate-path
guard removal, secrets-first regression all killed); deepseek also killed empty-guard/format
flips and rotation/warm-only-first; non-blocking P3 residuals accepted: dedupe-then-cap order,
near-duplicate secrets reader, no retired cache pruning (documented), no random mode,
`..`-spelled duplicate path guard bypass (unreachable from `default_ack_path`), env-first
wrapper `load_ack_phrases_or_default` delegation not directly pinned beyond strict loader
(shipped behavior correct).

Verified at `03eabe9`: focused 5-file selection **396 passed / 2 skipped** (68.3–68.4 s;
baseline 370/2 before P5), `tests/test_tts.py` **209/2** (also 209/2 with ambient
`TARS_TTS_ACK_PHRASES='Yes?, Listening.'` exported), laptop full **2742 passed / 7 skipped**
(118.7–120.3 s; only Starlette TestClient deprecation), Pi scratch `~/tars-os-test`
**2745 passed / 4 skipped** (140.4 s), mypy strict **35 files** clean, ruff clean.
Orchestrator independently re-ran focused 396/2, mypy 35, ruff clean. Mutation checks:
implementer 4/4 claimed killed; qwen4-max reproduced 4/4 + own 3 killed (1 survive N1);
deepseek-1017 reproduced 4/4 + own 6 killed (1 inert redundancy). No live provider probe
in P5 (P6 owns live verification).

Deployed 2026-12-18 (`03eabe9`): code-only rsync to robot `~/TARS-OS` with documented model
excludes (no systemd unit changes), `src/tarsos/tts.py`
sha256 `6d534674e60ddd480fa37595dbc63f4cf7ff5f9f0a5bbdbe19134ce948feddf4`,
`tests/test_tts.py` sha256 `3572b2270ccb6cb2764a33686ec3d55f3ce517c0465125d6326aa4a29b7d3ed0`;
restarted `tars-tts tars-audio tars-core` all active; state IDLE normal, last_error null,
boot_generation `53-7deb75185f7c4a3baa96896783a44945`; doctor **8/9** (only PCA9685 reset until
M6 P4). P6 live Pi verification remains.

P6 preparation 2026-12-18 (owner chose rotation phrases `Yes?` / `Listening.`): appended
`[tts] ack_phrases = ["Yes?", "Listening."]` to `/etc/tars/secrets.toml` (0600; pre-change
backup `/tmp/tars-secrets-before-p5-ack.toml`), verified `load_ack_phrases()` returns both,
restarted `tars-tts`; both keyed caches present
(`ack-mike-none-cbf333f1-b8b7cfdf4758.wav` for `Yes?`,
`ack-mike-none-cbf333f1-35dbb3762cd5.wav` for `Listening.`), state still IDLE normal. Live audio/
web probes and the URL/news topic remain owner-pending; no live web request was made in this prep.
