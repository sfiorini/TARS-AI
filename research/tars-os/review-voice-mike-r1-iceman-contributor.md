# Voice default 02 (mike + pitch50) — R1 iceman-contributor-free (high)

Scope `dfeeae6..f70bd28`. **SIGN-OFF: REJECTED** — 2 P1, 3 P2, 5 P3 (overlapping subq).
P1: mike fetch URL uses v1.0.0 ref inconsistent with working joe main ref (404); deploy drop-in
lacks UnsetEnvironment=TARS_TTS_SPEAKER → stale robot speaker 0 fails single-speaker mike startup.
P2: rsync excludes omit models/voices/mike+joe; stale defaults docs (tars/neutral/tars; rubberband
"only tars+classic" omits pitch50; pitch50 missing from tables/examples); L23 cites level-matched r2
renders rather than unnormalized Pi pair.
P3: stale default docstrings in tts.py; .gitignore missing mike/joe; pitch50 advisory targets copied
from raw/TARS; pitch factor literal not derived; profile-guard doc set maybe missing pitch50.
