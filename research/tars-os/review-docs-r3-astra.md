# M6 P8 closure docs — review R3 delta, gpt-6.3-astra (medium): REJECTED

Scope: `git diff e32588f..b66308f`. Voice-grammar correction and peer-UID documentation verified
accurate; one wording residual:

- **[P3] "skips only those four" overstated the `status` exemptions.** `_serve_client` also exempts
  `status` from replay-table capacity/duplicate checks and from the reserved `_owner_` payload-field
  rejection, and does not forward its payload with injected owner fields.
