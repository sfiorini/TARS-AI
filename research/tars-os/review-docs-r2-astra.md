# M6 P8 closure docs — review R2 delta, gpt-6.3-astra (medium): REJECTED

Scope: `git diff 241df8b..e32588f`. R1 findings 3, 4, 5 and 6 verified resolved; two residuals:

- **[P2] `status` still requires peer-UID verification.** The new row exempted `status` from every
  listed check, but `_serve_client` rejects non-owning peers before dispatch; only session, boot,
  request id and nonce are skipped. `tests/test_maintenance.py` pins cross-uid `status` rejection.
- **[P2] Hyphenated voice variants overstated.** The edit implied `happy-dance` matches. In fact
  `_generated_phrases` generates only the canonical ID and the space-normalized name; transcript
  normalization preserves hyphens and matching is exact membership, so a hyphenated form requires
  separate registration.
