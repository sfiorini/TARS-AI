# M6 P5 R1 — gpt-6.3-astra (medium): REJECTED (3 P1, 8 P2)
P1 deploy `rsync --delete` lacks exclude for models/motions-user → erases authored clips (STATE/deployment).
P1 Studio save deletes/overwrites unrelated named poses via `studio_<clip>_` prefix collision.
P1 fresh Studio doc arms_ready all-zero conflicts with tars_servo.toml reference (-1 arms); passes Studio validation, fails config-aware parse.
P2 timeline grid wraps columns; preview ignores blend mode/mask/emotion ordering; preview diverges on blank holds/mask changes; switching clips discards edits; /studio/assets/index.html bypasses CSP/XFO; int overflow + lone surrogate → HTTP 500; saves can exceed catalog limits making library 413; dir separation/symlink TOCTOU pathname reopen.
