# M5-G5 C3b plan review R4 (Sol)

[P2] [Plan line 532](/Users/stefano/Projects/TARS-OS/docs/plans/2026-12-25-m5-g5-conversation.md:532). The new refusal makes a recallable copy of the saved dislike. Say “Remember that I don’t like tea,” then “Remember that my likes is tea.” The refusal repeats the dislike and is indexed under §3B.4. After “Forget that I don’t like tea” and “yes,” the refusal remains eligible for “What did you tell me about tea?” because it answered a different turn. The refusal also says “Tell me to forget that first,” but bare “Forget that” targets the blocked request, which saved nothing. Replace the refusal with “I didn’t save that. It conflicts with a saved dislike. You can review it on the memory page.” This removes the extra copy and the misleading instruction without adding a voice form.

[P3] [Plan line 591](/Users/stefano/Projects/TARS-OS/docs/plans/2026-12-25-m5-g5-conversation.md:591). The grouped-forget test can pass with both old summaries still stored because recall reads only the active session’s summary. It also omits TARS’s replies by default. Add “Assert that both source sessions’ stored summaries are gone and both source turns and their replies have inactive index rows.” Keep the recall check for the user-facing result.

The three round-3 blockers are closed in the plan text. The recorded “yes” is the last owner turn after a rename, an explicit remembered dislike replaces an equal automatic one, and grouped forget covers every matched source, reply, and session. I checked the delta against §§1B and 3A and the pinned code. No tests were run.

SIGN-OFF: REJECTED — The new blocked-like reply can repeat a dislike after the owner has confirmed forgetting it.
