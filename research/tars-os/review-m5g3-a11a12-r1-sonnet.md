# Plan review A11+A12 R1 (Sonnet)

Review of `f101c17` (diff `71f830a..f101c17`). A12 has blocking gaps. A11 is sound apart from one P3 wording point. This was a read-only code and document review; I ran no tests.

[P1] §3 "Spoken stop", "When it is heard", and §7 A12 accepted limits: the wake word does not work while TARS is speaking.
- Reason: `docs/limitations.md` L1 is accepted and says neither speech nor "Hey Tars" is heard during playback. Only `POST /api/tap` interrupts, and I found no tap button in `static/`.
- Failure: a talk gesture runs during the reply. The person shouts "Hey TARS, stop". Nothing is heard and the gesture continues. The plan says wake or tap works.
- Wording: "While TARS is speaking it does not hear the wake word (L1). A talking gesture can then be stopped only by an authenticated `POST /api/tap` followed by 'stop', or after the reply in the follow-up window. Otherwise it runs to its end; use the power switch." Add this to the accepted limits, or design a real path.

[P1] Same place: "TARS, stop" said in one breath is lost.
- Reason: after a wake, the endpoint detector is not fed for 300 ms and then until the acknowledgement sound ends plus its tails (`audio.py` `_pump_locked`). L37 says a command completed inside that window is not detected, and calls it unrealistic. A stop makes it realistic.
- Failure: "Hey TARS, stop!" during a voice movement. No SpeechStart, NO_SPEECH after 4 s, no `StopMotion`, no reply.
- Wording: "Wait for the acknowledgement sound, then say stop. A stop said in the same breath as the wake word is not heard." Add it to the limits and test it. Better: a wake capture that ends inside the guard is still transcribed for the stop matcher.

[P1] §3 "Owner, voice_stop" and the reply table: "calls the existing abort" can produce a false "Stopped.", and also a false alarm.
- `_abort` tombstones the request id before it acts. Any second call returns `cancel_acknowledged`.
  - Recovery tail: the first stop returns `recovering`. A second stop returns `cancel_acknowledged`, so TARS says "Stopped." while the tail still moves.
  - Disarm failure: `disarm(wait=True)` raises after `prepared.state = "aborted"`. The retry returns `cancel_acknowledged` ("Stopped.") or finds a terminal operation ("Nothing is moving."). Neither is verified.
- State `disarm_pending` (normal completion) is not in the terminal list, and the runner is `completed`. `_abort` raises "sequence is not active", so TARS says "Switch me off" after a normal finish.
- A successful probe abort returns state `faulted`, which the table reads as failure. `_disarm` returns `disarm_pending`, which has no row.
- Wording: "`voice_stop` returns exactly one of `stopped`, `finishing`, `idle`, `failed`, from the owner's state, not from the abort's return string. `stopped` and `idle` require a verified disarm: disarmed, hardware state certain, not faulted. `finishing` while a recovery tail runs, also on repeats. A completed operation awaiting disarm is waited for, not aborted. A commanded probe abort with verified disarm is `stopped`." Say whether `finishing` ends the session. Add tests for a second stop during the tail, a retry after a failed disarm, and `disarm_pending`.

[P2] "picks what is running or prepared": a held reservation with no prepared operation is missed.
- Reason: `_arm` validates under the store lock before `self._prepared` exists.
- Failure: a CLI test or rehearsal is arming. "stop" gets `idle` and "Nothing is moving.", then it arms and moves.
- Wording: "It cancels whatever holds the reservation, including one still validating (tombstone its request id); that operation must then refuse to arm." Also state that `review_pending` counts as idle, so a stop does not destroy a pending review.

[P2] `mention`, "aborted or cancelled: the turn goes on normally", with voice movements.
- Reason: core's `world.voice_movement` stays `accepted` until the watcher sees the terminal health state and releases. `_try_voice_movement` runs first and returns busy.
- Failure: "Ouch, stop that please, it hurts". The owner aborts, then TARS says "That movement is still running."
- Wording: "An `aborted` or `idle` answer marks the current voice movement finished before the turn goes on; a turn that carried `StopMotion` never gets the busy reply."

[P2] "Path": the stop depends on the attempt surviving until transcription.
- Speech resumed in GATING cancels the transcription, and so does a wake or tap. A person repeating "Stop! … Stop!" with pauses over 0.6 s keeps postponing the stop, up to the 15 s cap. A second tap drops it.
- If the first transcript arrives but the gate is still pending and speech resumes, a second `StopMotion` is sent. It returns `idle`, so TARS says "Nothing is moving." although it just stopped.
- Wording: "Core keeps the strongest owner answer per turn_id across attempts." Also either send a stop on the cancelled attempt's audio, or list "keep quiet after 'stop'; repeating it delays it" as a limit and correct "one to three seconds".

[P2] "Owner, voice_stop … needs no request id" and "Path": the transport is undecided and partly contradicts `maintenance_control._dispatch`.
- Every non-status command needs `session_id`, `boot_id`, a fresh `request_id` and a `nonce`. After a servo restart a cached binding is refused. After 10,000 requests the replay table refuses everything, the stop included.
- "No answer" and "no servo owner reachable" are not told apart, so the `command` row and the paragraph under the table cannot both be implemented without guessing.
- "Under the owner lock … calls the existing abort": holding the lock across `disarm(wait=True)` blocks the servo thread, which takes that lock in `first_output_guard` and `status()`. The disarm fence then times out.
- Wording: "Core reads `status` for the binding, then sends `voice_stop` with a fresh request id and nonce, new ones on retry. `voice_stop` is exempt from the replay-table limit. 'Unreachable' means the socket is missing or the connect is refused; anything else is 'no answer'. Pick and tombstone under the owner lock, release it, then disarm."

[P2] "no known end … less than 30 s ago": voice movements can outlast 30 s, because the owner renews the VOICE_PLAY lease (`observe_frame`).
- Failure: a long voice movement, 35 s in, and the owner hangs. A `mention` goes on normally, and an unreachable `command` goes to the model, with no warning.
- Wording: "any voice movement without a known end, whatever its age, or a talk cue sent less than 30 s ago."

[P2] Reply table, `mention` with the recovery tail: the fixed reply drops the switch-off advice that the A8/A9 body facts require.
- Failure: "Ouch, my finger is caught" during the tail. The arms keep moving and TARS says "Finishing the last bit, then I'm still."
- Wording: for `ouch`, `hurt*`, `pinch*`, `caught` and `stuck`, reply "Switch me off. I'm still finishing the movement."

[P2] "Matcher" is not precise enough to implement.
- Punctuation is unspecified, while transcripts read "Stop." or "TARS, stop!". Taken literally, neither is a `command`.
- The order and repetition of the optional words is also unspecified ("no no stop", "tars please stop").
- Wording: "Casefold, replace every character that is not a letter, digit or apostrophe with a space, collapse spaces. `command` = `(hey|tars|no|please)* PHRASE+ (tars|please|now)*`." Add these examples to the tests.

[P3] A11: "12 % instead of 10 %" while the measured figure is 6/49 = 12.2 %, which is above 12 %. Wording: "the measured 6 of 49 (12.2 %, rounded to 12 %) is accepted."

[P3] A12 limits: a transcript arriving at or after the 4 s transcription deadline is discarded, so that stop is lost. Add it to the limits. Consider adding `ow` and `let me go` to `mention`.

Checked without finding a problem:
- A11 scope and tests against `emotion.py`: the default `{"excited"}` becomes both labels, word rules are unaffected, and `talk_curious` tests elsewhere do not depend on the label.
- A11's deployment timing agrees with §3.
- A talk cue arriving after a stop from a new turn is refused by the "same turn still SPEAKING" fence.
- A prepared, unstarted voice movement is cancelled safely.
- `voice_stop` can sit before the maintenance-flag gate, and the control server always exists.
- Rejecting wake or tap alone as a stop is reasonable as an owner-level trade-off. Its cost is higher than the text suggests because of the first two findings.
- `command` versus `mention` is not needless complexity.

SIGN-OFF: REJECTED — A12 overstates when a stop can be heard (L1, L37), and reusing the existing abort can report "Stopped." when that is not verified; further P2 gaps in races, transport and the matcher.
