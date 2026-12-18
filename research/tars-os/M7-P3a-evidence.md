# M7 Web access P3a — direct OmniRoute web clients + separate [web] key + discovery/priority + fetch URL policy (CLOSED 2/2, deployed 2026-12-17)

Plan `docs/plans/2026-12-17-m7-web-access.md` (P3 split P3a/P3b). Implementer `codex/gpt-6-luna`. Base `3b06288`.
Implementation `e5a7389`; R1 fixes `69e6287`; R2 P3 docstring/helper `a281611`.

Features: separate `[web]` credentials/env (`TARS_WEB_API_KEY`, `TARS_WEB_BASE_URL`, `TARS_WEB_SEARCH_PROVIDERS` default
firecrawl/brave-search/tavily-search, `TARS_WEB_FETCH_PROVIDERS` default firecrawl/tavily-search; explicit equal key allowed,
never implicitly inherited; present-but-empty/whitespace config errors; missing key clear refusal when direct needed; direct
mode constructs clients, no network at startup). Direct `WebToolsClient`: `POST /search` + `POST /web/fetch` Bearer web key,
provider order/fallback, unknown-id skip, empty list = OmniRoute auto; dynamic `GET /search` discovery with 2 s sub-budget,
asyncio lock, 10 min TTL/60 s failure backoff, stale catalog retained on refresh failure, skipped entirely when provider list
empty; `search_types` filter removed (fail-open; configured provider attempted in order, live vocabulary recorded);
bounded normalized search/fetch results (≤256KB/≤512KB, caps/control-char handling); timeouts connect 5s/search 8s/fetch 10s;
one retry 429/5xx; redacted errors/fields incl metadata keys; fetch URL SSRF guard (http/https, URL/credentials, localhost,
canonical dotted-quad/non-decimal IPv4 spellings, DNS-resolve reject loopback/private/link-local/metadata/IPv6 ranges,
DNS fail closed); documented L28/L29 deferrals (OmniRoute-side DNS/redirects, allow/deny domain lists); screenshot format
dropped; empty domain filters omitted; test pins for all.

Formal R1: qwen4-max APPROVED (6 P3); deepseek-1017 REJECTED (2 P2: unverified search_types filter; discovery budget/auto
mode; 8 P3). R2 both APPROVED (deepseek new P3 docstring fixed a281611). Verified merged: laptop 2621 passed / 7 skipped,
Pi 2624 passed / 4 skipped, test_web_tools 66, mypy strict 34 files, ruff clean; 8/8 mutations killed.

Deployed 2026-12-17 (`a281611`): tars-core active/NRestarts=0, default openai-compatible web mode auto native enabled,
state IDLE normal boot_generation 50-…, doctor 8/9 (PCA9685 until M6 P4). Live direct-client probe on robot (env web key
not persisted): search firecrawl 3 results (NASA/Webb headline), fetch firecrawl example.com markdown 959 chars.
