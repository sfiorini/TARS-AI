# 1C plan R3 Sol

[P2] [§1C.3, line 429](/Users/stefano/Projects/TARS-OS/docs/plans/2026-12-25-m5-g5-conversation.md:429) still leaves a gap for a single sentence with two facts. Editing a note on the memory page preserves its `note` predicate. If the owner changes the note to “I work as a nurse, and the bike code is 4512,” the existing sentence splitter returns one sentence and `_statement_reading` returns one job fact, `nurse`, after dropping the second clause. An implementation that checks for one sentence and one returned fact would ask only about the job after “Forget that my job is teacher.” A yes would end the whole note. The two-sentence test at line 461 would pass even with that implementation.

Proposed text — “Use a note only if the reading accounts for all of its substantive text. If parsing discards a clause or other substantive text, exclude the note even when there is one sentence and the parser returns one fact.” Add the edited-note case to the table and require the note to stay active.

I checked both round-two reports against the diff and ran read-only parser probes at `53afec9`. The leading-zero cancellation rule and table now agree with §1B.2, and a bare `8` before “reminder” stays outside the grammar. The transcript gate can now express the cancellation question, the non-command result for “Cancelled …,” and the setting and refusal outcomes. The new test also closes the original two-sentence note case. I found no new issue in the changed reminder rules. No files changed.

SIGN-OFF: REJECTED — A one-sentence note can pass the stated parser checks while carrying a second fact the confirmation never names.
