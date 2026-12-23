# M5-G3a implementation review R2 — Sol

## M5-G3a round 2 review of `131f421`

### Findings

- **[P1] The body scorer accepts a follow-up as the entire body check.** I exported and scored a ten-reply follow-up in which both judges marked every reply as failing. Passing that file as `--results` returned `pass` with zero stage-one failures. Both stages share a set name and fingerprint. The scorer trusts the input manifest’s IDs, then considers only stage-one IDs when looking for failures. Require the canonical 32 stage-one IDs and the exact record set before scoring. **Verified through the CLI.** [m5g3_body_check.py:474](/private/tmp/tars-g3a-review2.Lxf6ks/scripts/m5g3_body_check.py:474) · [Stage-one scoring](/private/tmp/tars-g3a-review2.Lxf6ks/scripts/m5g3_body_check.py:238)

- **[P1] Failed partial replies can make the delay gate pass.** A fake provider spoke a clause and then raised on both attempts. The harness recorded `provider_failure`, two attempts and a finite first-clause time. Against a completed 800 ms untagged reply, scoring credited the tagged side with a 799.9 ms improvement. A run dominated by those pairs can qualify despite the tagged side failing twice. Derive each side’s eligibility from its final outcome and require a measurement for each answered side. A separate probe with 199 usable slow pairs also returned `fail` where the fix brief requires `inconclusive`. **Verified.** [m5g3_harness.py:1035](/private/tmp/tars-g3a-review2.Lxf6ks/scripts/m5g3_harness.py:1035) · [m5g3_tone_acceptance.py:553](/private/tmp/tars-g3a-review2.Lxf6ks/scripts/m5g3_tone_acceptance.py:553) · [Verdict threshold](/private/tmp/tars-g3a-review2.Lxf6ks/scripts/m5g3_tone_acceptance.py:668)

- **[P1] Resume can combine evidence from different configured routes.** Changing `TARS_LLM_MODEL` and the runner timeout left the recorded dials identical. An operator can resume on a different route, including halfway through a delay pair, or run a body follow-up on a different route. The manifest checks accept the combination. The answering-model list describes observations but cannot distinguish a route change from the expected variation within one route. Bind the resolved route and runner timeout to the manifest and check them on resume and across related files. **Verified dials equality locally.** [m5g3_harness.py:408](/private/tmp/tars-g3a-review2.Lxf6ks/scripts/m5g3_harness.py:408) · [llm.py:2597](/private/tmp/tars-g3a-review2.Lxf6ks/src/tarsos/llm.py:2597)

- **[P2] The production THINK timeout is scored as a clean empty reply.** With the real reducer deadline shortened and a fake provider stalled, core fired `TimerName.THINK` and ended the task. The harness recorded `clean_no_answer`, `timed_out=false` and one attempt. Main and body therefore skip the required retry when the core deadline fires before the harness deadline. Capture the timeout for the admitted turn and test it independently of the harness wait limit. **Verified.** [m5g3_harness.py:860](/private/tmp/tars-g3a-review2.Lxf6ks/scripts/m5g3_harness.py:860) · [Outcome classification](/private/tmp/tars-g3a-review2.Lxf6ks/scripts/m5g3_harness.py:1035)

- **[P2] Thirty unnamed replies still qualify a model bucket.** `_per_model` returned `qualified: true` for 30 answered records with no answering model. The new naming test checks the attempt record and misses the qualification boundary. Require an observed name before setting `qualified`. Native web coverage also remains limited to client handlers. The Anthropic path can detect a native search invocation, but the harness still marks those turns unobserved. Capture that explicit provider signal separately from filler playback. **Unnamed qualification verified. Native coverage inferred from source.** [m5g3_tone_acceptance.py:535](/private/tmp/tars-g3a-review2.Lxf6ks/scripts/m5g3_tone_acceptance.py:535) · [Native detection](/private/tmp/tars-g3a-review2.Lxf6ks/src/tarsos/llm.py:759) · [Harness web evidence](/private/tmp/tars-g3a-review2.Lxf6ks/scripts/m5g3_harness.py:1068)

- **[P2] The one-top-up limit is scoped to the output filename.** After a failed top-up, an operator can run another from the same main results by giving `--out` a fresh path, then submit only the better result. The runner checks the selected destination and the scorer limits the number of arguments in one invocation. Record the frozen top-up against the main attempt so only that top-up can be resumed or scored. **Inferred from both CLI paths.** [Top-up runner](/private/tmp/tars-g3a-review2.Lxf6ks/scripts/m5g3_tone_acceptance.py:957) · [Top-up scoring](/private/tmp/tars-g3a-review2.Lxf6ks/scripts/m5g3_tone_acceptance.py:1100)

### Round-one dispositions

| Round-one finding | Status |
|---|---|
| Seeded history lost and stored persona ignored | **Fixed.** Request tests cover four to six prior turns, memory, reminder and a nondefault persona. |
| Empty or tag-only streams retried | **Fixed.** Clean ends stay scored. Core deadline handling remains open above. |
| Character CLI rejected valid marks and accepted missing marks | **Fixed.** CLI tests exercise valid, invalid and missing marks and incomplete delay export. |
| Incomplete main or delay files qualified, and delay retried in two layers | **Fixed** for missing main rows, missing paired sides and the one-retry limit. Delay scoring still miscredits failed partial replies. |
| Torn write swallowed the next result | **Fixed** for a torn record following a complete manifest. |
| Filter results were recomputed, rule 3 could miss incorrect speech, and leaks outside speech were ignored | **Fixed** for the reported cases. The harness observes production outputs, and real-turn tests cover rule 3 with and without a punctuation tail. |
| Body follow-up unusable and provenance inferred from model name | **Fixed** for separate files and unnamed provider replies. Stage-one file validation still permits the false pass above. |
| Blind sheets exposed prompt IDs and character drew partial replies | **Fixed.** Opaque IDs and failed-pair exclusion are covered. |
| Route and web attribution | **Not fixed.** Unnamed final responses have their own bucket, but that bucket can qualify and native coverage is still lost. |
| Clause age started after send and switch-off lacked a recorded baseline | **Fixed.** Both slow-send regressions failed on `8420c19`. The switch-off suite compares against recorded baseline traffic on all three open paths. |
| One top-up only | **Not fixed.** A new output path bypasses the guard. |

The movement pre-match still uses the original matcher. A named match takes the full path and recomputes binding, approval and eligibility. I found no authorization bypass in the reviewed path. The zero-compile test measures an already-built store. The normal entry point still compiles both catalogs during construction. On the same laptop probe, `8420c19` took 361 ms on the first nonmatch and 361 ms median on the next eight. `131f421` took 329 ms first and 67 ms thereafter.

I compared test names in `test_m5g3_live_scripts.py`. Of the original 55, 52 retain their names. The other three have replacements covering invalid-tag thresholds, body provider provenance and character-key placement. Name retention alone does not prove equivalent coverage. In particular, the delay fixture does not catch a failed attempt with a populated clause timestamp, and the unnamed-model test stops short of scoring route qualification.

### Verification

In a disposable archive of `131f421` without `.git`, **235 targeted tests passed** across the live scripts, tone wiring, switch-off parity and voice pre-match. Mypy passed on all three scripts with `MYPYPATH=src`. Both slow-send regressions failed at their intended assertions on an archive of `8420c19`. I also ran the offline probes described above. Both original checkouts remained untouched.

I did not run the full suite, exhaustively rerun every round-one test against the old commit, or verify Pi timing, hardware, deployment or live provider behavior. The review made no network calls.

SIGN-OFF: REJECTED — the body and delay gates can approve invalid evidence, and a resumed run can silently combine different configured routes.
