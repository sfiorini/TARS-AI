# 1C plan R4 Sol

[P2] [§1C.3, line 429](/Users/stefano/Projects/TARS-OS/docs/plans/2026-12-25-m5-g5-conversation.md:429) — A reading can reach the last word and still drop substantive text. At `53afec9`, “Remember that I have a diabetic cat named Milo” saves a note, but the statement parser reads it as `pet = Milo the cat`. With only that note saved, “Forget that I have a cat named Max” triggers the same-property fallback. An implementation that checks only for one reading that reaches the last word can ask about Milo and end the note on “yes” without ever naming the diabetes. The new nurse row catches a dropped tail and would pass with that implementation.

Proposed text — “A note qualifies only if the confirmation preserves all substantive information in it, including modifiers before the final word. A reading that drops any such information is ineligible.” Add the Milo case to the table and require the fixed no-match reply, with no question held and the note still active.

I checked the round-four diff against both round-three reports, the outcome table, and the approved parser and confirmation path. The new nurse row covers the reported dropped-clause case. The diff leaves reminder timing, task text, command openings, and answer matching untouched.

SIGN-OFF: REJECTED — The last-word check still allows a confirmation to omit substantive information from a note it would end.
