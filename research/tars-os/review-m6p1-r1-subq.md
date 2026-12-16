# M6 P1 — round 1, pi/opencode-go/subq-savant-1.4-free (thinking max)

Scope M6 P1 @ `f8ddccd`. **SIGN-OFF: REJECTED** — 1 P1, 3 P2, 6 P3.
- **[P1] CC-BY-NC fork clips still tip of origin/main (704063d)** — removal commit fc1f35d was
  unpushed; origin HEAD had 35 files under models/motions including bow.motion.json. Review brief's
  "7 unpushed commits" wrong (3). Recommendation: rewrite remote range (drop 439450c) ONLY with
  owner explicit approval, or amend docs to record history exception. (Orchestrator pushed removal
  fast-forward: origin HEAD now f8ddccd → 6 originals; history scrub pending owner approval before
  M11 public flip.)
- **[P2] tracked-dir refusal bypassable 3 ways:** --report writes report into models/motions rc 0;
  case-insensitive APFS `MODELS/MOTIONS` not recognized (normcase/samefile compare); default --out is
  CWD-relative so running from scripts/ writes scripts/models/motions-local (ignore rule anchored
  /models/motions-local/ doesn't cover) and from outside repo writes elsewhere. Fix: resolve default
  against repo root; apply guard to --report + migration-report.json; case-insensitive samefile
  compare; tests per bypass.
- **[P2] migration silently drops steps_arms:** fork entries have both steps (legs-only) and
  steps_arms (arm variant); 18/33 entries have non-null steps_arms; script reads only steps, and
  live robot arms_present=True doesn't get fork arm choreography. Fix: --variant steps|steps_arms
  (default steps_arms when present) or disclose limitation in docstring/report/THIRD-PARTY + test.
- **[P2] fixture mirrors fork bow values** (same as luna P1) — re-author unrelated numbers/names.
- **[P3] v_max/a_max unmeasured provenance**; **[P3] arms_ready duplicated TOML + every motion JSON
  no consistency check** (validate equality at load or single source; test); **[P3] migration ms
  bounds** (hold_time <0.5 ms → 0 ms rejected; >60 s / slow speed exceed MAX_SEGMENT_MS abort;
  skip/merge sub-ms holds, clear clip/step error; tests); **[P3] coverage gaps** (repeat round-trip
  serialization, MAX_REPEAT/MAX_REPEAT_DEPTH boundaries, --report/default-guard tests, cubic/linear
  effective_duration factor tests, time_scale<=0 raises); **[P3] sample_linear v=0 at t=duration**
  (wrong for linear endpoint convention — special-case or document); **[P3] M6 plan P1 row/exit
  criterion still instructs committing fork clips**.
