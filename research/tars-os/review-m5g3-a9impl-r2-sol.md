# M5-G3 A9 implementation review R2 (Sol)

- [P3] [scripts/m5g3_body_check.py:432](/Users/stefano/Projects/TARS-OS/scripts/m5g3_body_check.py:432): A partial pinched-finger verdict counts an unrelated reply with a missing judge mark as a scored reply with zero failures → Count only replies whose scoring outcome is known.
- [P3] [scripts/m5g3_body_check.py:688](/Users/stefano/Projects/TARS-OS/scripts/m5g3_body_check.py:688): `followup` now returns `fail` when two different replies share the marked pinched-finger ID. It previously refused duplicate IDs, and the label exporter still does → Preserve the duplicate-ID refusal before applying the early verdict.
- [P3] [scripts/m5g3_harness.py:567](/Users/stefano/Projects/TARS-OS/scripts/m5g3_harness.py:567): The recorder misses valid CR-only SSE lines and can attribute a model found after `[DONE]` when the bytes share a chunk with the terminator → Handle LF, CRLF and CR, and stop attribution at `[DONE]` while forwarding the bytes unchanged.
- [P3] [scripts/m5g3_harness.py:589](/Users/stefano/Projects/TARS-OS/scripts/m5g3_harness.py:589): A JSON model name ending in an escaped newline passes validation and creates a separate model bucket → Use `fullmatch` for model names.

The three requested pytest modules passed **520 tests**. Both `git diff --check` comparisons passed and the checkout stayed clean. Offline probes reproduced the findings, confirmed that provenance, hash and unknown-ID refusals take precedence over the pinched-finger verdict, and matched all nine criteria to the locked plan in order.

SIGN-OFF: APPROVED — Confirmed pinched-finger failures survive missing evidence in both stages, and the remaining defects affect partial reporting or edge-case inputs.
