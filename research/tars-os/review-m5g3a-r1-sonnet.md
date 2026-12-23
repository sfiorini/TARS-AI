# M5-G3a implementation review R1 (Sonnet)

**Review of M5-G3a, commit 8420c19 (Reviewer 1)**

I found no defect in the live turn path. The blocking problems are in the acceptance and body-check scripts: two can turn a bad run into a pass, or stop a required check from being scored.

The four directly relevant test files pass (`test_m5g3a_tone_wiring`, `test_m5g3_live_scripts`, `test_persona`, `test_emotion`). I did not run the full suite, mypy or ruff, and made no network calls. Findings marked "probe" were reproduced with fake providers or synthetic files in my own scratch folder.

## Findings

**[P1] Empty and tag-only replies are retried as provider failures**
- **Where:** `scripts/m5g3_harness.py:550` and `:509`.
- **Claim:** a failing run can pass both the tone acceptance and the body check.
- **Analysis:** an empty or tag-only reply makes core raise `TurnFailed("llm produced no reply")`. The harness sets `provider_failed = … or (failed and not filtered.strip())` and asks again, so only the second reply is scored. The plan retries only provider failures. It says an empty reply "has an invalid tag", and in the body check an empty reply fails.
- **Evidence (probe):** the first reply was `[tone:happy]` and the second `[tone:happy] Fine.`. The record shows `attempts 2, well_formed True, provider_failed False`, so the empty reply is gone.
- **Recommendation:** retry only on a provider exception, a timeout or a non-"no reply" turn failure. Keep an empty reply as the scored result, and test both scripts for this.
- **Confidence:** high.

**[P1] The character check cannot be scored from the command line**
- **Where:** `scripts/m5g3_tone_acceptance.py:621`, `:137` and `:469`.
- **Claim:** `score --kind character` rejects every correct label file.
- **Analysis:** character labels are `first` or `second`, matching `tagged_position`. `_score` loads them with `read_label_file`, which accepts only the tone labels.
- **Evidence (probe):** `ValueError: a.jsonl: unknown labels ['first']`. No test runs this command; the tests call `score_character` directly.
- **Related fail-open:** `score_character` counts a missing or unrecognised mark as "not less in character". With two empty label maps it returns `pass`.
- **Recommendation:** add a separate loader that accepts only `first`, `second` and, if wanted, `same`. Require a mark from both labellers for every key item, otherwise return inconclusive. Test through `main([...])`.
- **Confidence:** high.

**[P2] The delay verdict passes on an unfinished or half-run file**
- **Where:** `scripts/m5g3_tone_acceptance.py:375`, `:339` and `:409`.
- **Analysis:** `score --kind delay` does not require all 240 pairs. A side that has not run yet looks like "no answer", so a missing untagged side gives a difference of −∞, in the tag's favour.
- **Evidence (probe):** the tag was 1.1 s slower, with 140 untagged sides not yet run. The verdict was `pass`, median `-inf`, 240 usable. 201 finished pairs also pass.
- **Also:** `score --kind tone` does not check that every main prompt ran, so a run stopped after 240 of 260 can be scored.
- **Recommendation:** require 240 pairs with both sides recorded, otherwise return inconclusive. Give the tone scorer the prompts file, or a completion record.
- **Confidence:** high.

**[P2] A delay side gets up to four attempts instead of two**
- **Where:** `scripts/m5g3_tone_acceptance.py:583`.
- **Analysis:** `run_prompt` already retries a provider failure once. `_pairs` then calls it again when `first_clause_ms` is None. The plan allows one retry, then counts an infinite difference. The extra retries remove infinities against the failing side.
- **Evidence (probe):** 4 provider opens for one dead side.
- **Recommendation:** have one retry layer only.
- **Confidence:** high.

**[P2] A torn line swallows the next finished result on resume**
- **Where:** `scripts/m5g3_harness.py:137`.
- **Analysis:** after an interrupted write, the next record is appended to the same line, so both are unreadable. That prompt then drops out of every denominator unless the run is resumed again, which calls the model a second time for it.
- **Evidence (probe):** writing p1, a torn p2, then p2 and p3 reads back as `['p1', 'p3']`. The existing test stops before appending.
- **Recommendation:** before appending, write a newline if the file does not end with one.
- **Confidence:** high.

**[P2] The rule-3 output check cannot fail on a live run**
- **Where:** `scripts/m5g3_harness.py:528` and `scripts/m5g3_tone_acceptance.py:170`.
- **Analysis:** `filtered` is not what core produced. The harness runs a second `ToneTagFilter` over the raw text, and the scorer compares that with the same filter applied to the raw text minus the leading word. If core's wiring failed to strip `[Sarcasm]`, TTS would say it and the check would still pass. The labellers' sheets and `has_reply` use the same recomputed text.
- **Recommendation:** compare the recorded spoken text (whitespace-normalised) with the expected output, and build the sheets from it.
- **Confidence:** high, from reading the code.

**[P2] The harness uses the default persona, not the production one**
- **Where:** `scripts/m5g3_harness.py:460`.
- **Analysis:** `CoreLoop` gets no `persona_store`, so the prompt is built from `Persona()`. The plan asks for the "production provider, model, persona and web mode". If the owner's stored dials differ from the defaults, both scripts measure a different prompt. `llm_language` and `web_think_timeout_s` are not taken from the environment either.
- **Recommendation:** read the stored persona read-only and record its dials in the results, or get the owner's or orchestrator's explicit agreement to use the defaults.
- **Confidence:** high on the behaviour. I don't know whether the robot's dials differ.

**[P3] The body check's follow-up file cannot be scored as documented**
- `followup --out R2` writes a second file, but `score` takes one `--results`. It keeps returning `followup_required` unless the files are concatenated, or `--out` is the stage-one file.
- The marks files must also cover both sets.

**[P3] Smaller points**
- Blind sheets carry the prompt `id` as written. If the prompt author encodes the target tone in ids (`sad-03`), labellers see it; export opaque ids.
- The character draw does not exclude `provider_failed` partial replies.
- The brief asked for a recorded comparison with `main` for switch-off. The test checks only the request, against the new `build_system_prompt`. From reading the code, the only off-path differences are the ones the plan requires.

## The points to look hardest at
- **`_run_turn` (1):** nothing blocking. The filter sits inside the web first-token deadline, the reminder goes once on a copy for all three open paths, and `TurnFailed` reasons and search queries are scrubbed.
- **Switch off (2):** I found no unplanned difference.
- **Clause hook (3):** one selection per reply, the age re-check and stale-turn drops behave correctly.
- **Scorer and body check (4):** see the findings. The named thresholds match the plan, and the tone sheets carry no tag, label or model field.
- **Harness (5):** it runs the real turn path, apart from the persona point. I saw no key, URL or headers being stored. None of the 16 body questions matches a voice movement.
- **The two test fixes (6):** both keep their assertions. The `voice_accept` margin applies only to that call in that test.

## Implementer's readings
- **a:** no objection to the predicted label. Recomputing the text is the rule-3 finding.
- **b, c, d, f, g, h:** no objection.
- **e:** no objection. A retried side times only the retry, which is acceptable with a single retry.
- **i:** no objection, provided the orchestrator records the top-up and the attempt count. Nothing in code stops a second top-up.

SIGN-OFF: REJECTED — the live scripts retry empty replies away, which can turn a failing run into a pass, and the character check cannot be scored from the command line.
