# M5-G5 C1 code review R6 (Sonnet)

I finished the test runs and the old-versus-new comparison, and this is the report.

# M5-G5 C1 code review R6 (fixes only, `db105d6..1ad0903`)

I found no P0, P1 or P2 problems.

**Round 5 findings**
- **Sol P2, compound delay after a hyphenated unit:** fixed. "30-minute 15 seconds", "30-minute and 15 seconds" and "30-minute fifteen seconds" are now refused. All three new table rows fail against the `db105d6` source. "2-minute noodles" still stores as a task.
- **Sol P2, quadratic matching on white-space runs:** fixed. All three functions now collapse white space first. The new timing test fails against `db105d6`; one case there took 15 s.
- **Sonnet:** approved, with nothing to resolve.

**New faults from the fixes**
- **Old against new:** I compared `parse_remind`, `reminder_attempt` and `reminder_question` on 2,436 generated sentences. There were two kinds of difference.
  - A count, or "and", after a hyphenated unit is now refused.
  - Sentences containing a newline are now parsed like ones with a space. A speech recogniser would not return a newline for one short request.
- **Newly refused tasks:** tasks such as "30-minute one-pan meal", "30-minute 3D print check" and "30-minute nine-to-five" are now refused too. This fits the settled rule on counts after a delay: the refusal is spoken and nothing is stored.
- **Ordinary words:** words that only start like a number or "and" ("android", "tennis", "onesie") showed no change.
- **Stored text:** it already had collapsed spaces in the old code, so what gets stored does not change.
- **Long input:** on roughly 20,000-character runs of spaces, commas, hyphens, newlines and repeated words, the slowest call took 7.5 ms.

**What I ran**
- `tests/test_m5g5c1_reminders.py` passes at `1ad0903`.
- For the red check, I ran the new tests against the `db105d6` source in a temporary copy outside the checkout.
- I did not run the full suite, mypy, ruff or anything on the Pi.
- The checkout is unchanged.

SIGN-OFF: APPROVED — both round 5 P2 findings are fixed with tests that fail without the fix, and I found no new blocking fault.
