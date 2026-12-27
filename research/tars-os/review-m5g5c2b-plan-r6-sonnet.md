# M5-G5 C2b plan review R6 (Sonnet)

**Round 5 findings: all closed**
- **Sol P2, parse-date reminder named by time alone across midnight:** closed. Line 330 now requires weekday, date and time for every reminder named in a cancel question, its outcome or the "I have 2 like that" list, with no exceptions. The one-match example (line 329), the success reply (line 337), the recording example (line 355) and the new 11:58 PM table row all agree.
- **Sonnet P3, the "I have 2 like that" list:** closed by the same sentence, and its table row says so too.
- **Sonnet P3, unbounded "in …" delay:** closed by line 348, apart from the wording point below.

No P0, P1 or P2 found.

**[P3] Line 348: "half an hour" is not literally covered by the delay definition**
- **Reason:** the text reads "in", then one of a number, "a", "an", "half", "a few" or "a couple of", then a time unit. In "in half an hour", "half" is followed by "an", not by a unit.
- **Case:** "Remind me about the oven in half an hour" already parses under §1.5, so nothing changes there. Only an unparsed sentence containing that phrase could get the fixed reply from one builder and go to the model from another. Nothing is stored either way.
- **Proposed text:** replace `"half", "a few"` with `"half a" or "half an", "a few"`.

**What I checked**
- The diff `6152ddb..dc83922` and both round 5 reports.
- Section 1B with its table, against §1.5, §1A.4 and `reminder_reply` in the C2a checkout.
- **The new clock baseline:** 26 December 2026 is a Saturday and the 27th a Sunday. The table rows I read stay consistent with a 3:00 PM start.
- **The new midnight row:** "next" picks the 11:59 PM reminder of the 26th. The question names that date and the second reminder stays.
- **Contradictions:** the general "tomorrow" wording on line 313 is overridden only within 1B.2. It does not clash with the 00:00 to 03:59 rule or the reading replies.
- **Safety:** the changes add no way to lose a reminder without a yes, cancel the wrong one or store a wrong time.

This was a read-only review and I ran no tests.

SIGN-OFF: APPROVED — the round 5 P2 and both P3s are closed, and the one remaining P3 is a wording point that cannot lose, wrongly cancel or mistime a reminder.
