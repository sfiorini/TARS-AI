# TARS-OS R5: Agent Runtime, Skills, Routing, and Expressive Performance

> **Evidence Key:** **[Verified]** = observed in repo files, official specs, or retrieved docs/benchmarks; **[Given]** = from [_partials-from-codex-run.md](/Users/stefano/Projects/TARS-AI/research/tars-os/_partials-from-codex-run.md); **[Inferred]** = architectural synthesis or unmeasured Pi 5 estimates.

---

## 1. MCP 2026, Gateway Selection, and Self-Install Governance

### Spec Baseline (`2026-07-28` vs. Predecessor `2025-06-18`)
The predecessor client ([module_mcp.py](/Users/stefano/Projects/TARS-AI/src/modules/module_mcp.py)) targets MCP `2025-06-18` with a stateful `initialize` handshake **[Verified]**. The current specification is **`2026-07-28`** ([modelcontextprotocol.io/specification/2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28)) **[Verified]**:
- **Stateless Core:** Drops `initialize` and `Mcp-Session-Id`; requests carry `io.modelcontextprotocol/protocolVersion` in `_meta` (plus `MCP-Protocol-Version`, `Mcp-Method`, `Mcp-Name` HTTP headers) and discover capabilities via `server/discover` **[Verified]**.
- **Transports:** `stdio` and **Streamable HTTP** (single `POST` endpoint returning JSON or request-scoped SSE). Legacy HTTP+SSE (`2024-11-05`) was deprecated starting `2025-03-26`, and `2026-07-28` removes protocol-level `GET` streams and resumption **[Verified]**.
- **OAuth 2.1 (Remote HTTP):** `401 WWW-Authenticate` → Protected Resource Metadata (`RFC 9728`), Resource Indicators (`RFC 8707`), issuer checks (`RFC 9207`), PKCE (`S256`), and Client ID Metadata Documents (CIMD) replacing Dynamic Client Registration (`RFC 7591`) **[Verified]**.

### Gateway / Aggregator Comparison (Pi 5 8 GB ARM64)
| Option | Lang / License | Pi 5 ARM64 Fit | Hot-Reload | Unified Namespace |
| :--- | :--- | :--- | :--- | :--- |
| **[`tbxark/mcp-proxy`](https://github.com/tbxark/mcp-proxy)** | Go / MIT **[Verified]** | **Best:** native ARM64 single binary, low RAM **[Inferred]** | Re-lists on `list_changed` **[Verified]** | Yes (stdio/SSE/Streamable HTTP → 1 endpoint) **[Verified]** |
| [`sparfenyuk/mcp-proxy`](https://github.com/sparfenyuk/mcp-proxy) | Python / MIT **[Verified]** | Good **[Inferred]** | None built-in **[Verified]** | 1:1 transport bridge only **[Verified]** |
| [`open-webui/mcpo`](https://github.com/open-webui/mcpo) | Python / MIT **[Verified]** | Good **[Inferred]** | `--hot-reload` **[Verified]** | No — outputs OpenAPI/REST, not MCP **[Verified]** |
| [`ravitemer/mcp-hub`](https://github.com/ravitemer/mcp-hub) | TS / MIT **[Verified]** | Fair (Node overhead) **[Inferred]** | Dev-mode watch **[Verified]** | Yes (`localhost:37373/mcp`) **[Verified]** |
| [`samanhappy/mcphub`](https://github.com/samanhappy/mcphub) | TS / Apache-2.0 **[Verified]** | Fair (Node/Docker) **[Inferred]** | Dynamic UI/API **[Verified]** | Yes **[Verified]** |
| [`metatool-ai/metamcp`](https://github.com/metatool-ai/metamcp) | TS / MIT **[Verified]** | **Poor:** Postgres + duplicate stdio/namespace OOMs **[Verified]** | Dynamic UI **[Verified]** | Yes (with RAM bloat) **[Verified]** |
| [`docker/mcp-gateway`](https://github.com/docker/mcp-gateway) | Go / MIT **[Verified]** | **Poor on 8 GB:** Docker daemon + containers **[Verified]** | Container spin-up **[Verified]** | Yes **[Verified]** |
| [`IBM/mcp-context-forge`](https://github.com/IBM/mcp-context-forge) | Python / Apache-2.0 **[Verified]** | **Heavy:** Redis/DB control plane **[Verified]** | Dynamic registry **[Verified]** | Yes (`CACHE_PREFIX`) **[Verified]** |
| [`supercorp-ai/supergateway`](https://github.com/supercorp-ai/supergateway) | TS / MIT **[Verified]** | Fair **[Inferred]** | Per-process **[Verified]** | No (1 process/server, `--toolPrefix`) **[Verified]** |
| Direct `stdio` subprocesses | App runtime | Low RAM **[Verified]** | Custom code needed | Custom prefixer needed |

**Recommendation:** Use **[`tbxark/mcp-proxy`](https://github.com/tbxark/mcp-proxy)** as TARS-OS's single `127.0.0.1` MCP endpoint, exposing `2026-07-28` Streamable HTTP while supervising `2025-11-25`/`2025-06-18` `stdio` children under `<server>__<tool>` prefixes **[Inferred]**.

### Safe LLM-Driven MCP Installation (RCE & Tool-Poisoning Model)
Because `stdio` servers run host code and `tools/list` metadata can embed **tool poisoning** or post-approval **rug pulls** **[Verified]**, voice requests (*"TARS, configure this MCP server"*) follow a four-layer permission model:
1. **Staged Approval (`pending` → Web UI / Physical Confirm):** LLM writes `mcp_servers.staged.json`; activation requires Web UI confirmation displaying `command`, `args`, `env` keys, mounts, and network scope **[Inferred]**.
2. **Command Allowlist:** Allow `https://` Streamable HTTP (OAuth 2.1/bearer) or pinned `stdio` launchers (`uvx`, `npx`, `python3`); reject shell strings (`sh -c`) **[Inferred]**.
3. **OS Sandboxing (`bwrap` / `systemd-run`):** Mount `/` read-only (`--ro-bind`), restrict writes to `/var/lib/tars/mcp/<server>`, `--clearenv`, and `--unshare-net` unless explicitly approved **[Verified pattern]** **[Inferred]**.
4. **Schema-Hash Pinning & Brokered Auth:** Store `sha256` of approved `tools/list` payloads; any schema/description drift blocks execution until re-approved **[Verified mitigation]**. Inject tokens inside the gateway via `$SECRET_REF`, never in LLM-readable files **[Verified mitigation]**.

---

## 2. Skills Standard & Web-UI Authoring Flow

### Format Comparison & Hosting
- **[Agent Skills (`agentskills.io`)](https://agentskills.io/specification) & [OpenAI Codex Skills](https://developers.openai.com/codex/skills):** Shared `SKILL.md` (YAML frontmatter + Markdown SOP) + optional `scripts/`, `references/`, `assets/`. Uses 3-tier **progressive disclosure**: startup name/description index (~30–50 tok/skill) → full `SKILL.md` → referenced scripts/docs **[Verified]**. Codex scans `.agents/skills` and `~/.agents/skills/` **[Verified]**.
- **Claude Code Plugins:** `.claude-plugin/plugin.json` + `marketplace.json` bundle skills, subagents, hooks, and MCP servers **[Verified]**.
- **OpenAI Functions / LangChain `@tool`:** Code-coupled JSON schemas injected eagerly per request **[Verified]**; best exposed via MCP or wrapped under `SKILL.md` `scripts/` **[Inferred]**.
- **MCP Prompts / Resources:** Can serve `SKILL.md` text remotely via `prompts/list` / `resources/list` **[Verified]**, though without native local-script execution semantics **[Inferred]**.
- **Marketplaces (`skills.sh`, `ClawHub`):** Index portable `SKILL.md` bundles for URL/CLI install **[Verified]**.

**Recommendation:** Adopt **[`agentskills.io` `SKILL.md`](https://agentskills.io/specification)** natively, evolving [module_agent_skills.py](/Users/stefano/Projects/TARS-AI/src/modules/module_agent_skills.py) (which already enforces the 6 spec keys `name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools` **[Verified]**). Replace restart-on-add Python imports with an `inotify` directory watcher that live-reloads the index while keeping `load_skill` / `run_skill_script` meta-tools fixed **[Inferred]**. Support `.tars-plugin/plugin.json` bundles to import combined skill + MCP packages from `skills.sh`/`ClawHub` **[Inferred]**.

### Web-UI Authoring, Validation & Install Flow
Synthesizing **claude.ai** (strict `.zip` root validation **[Verified]**), **[Open WebUI](https://github.com/open-webui/open-webui)** (Workspace Python Tools editor **[Verified]**), and **[LibreChat](https://github.com/danny-avila/LibreChat)** (`librechat.yaml` domain allowlists and SSRF guards **[Verified]**):
- **Form Fields:** `name` (`^[a-z0-9-]{1,64}\Z`, no leading/trailing/`--`, matching [module_agent_skills.py](/Users/stefano/Projects/TARS-AI/src/modules/module_agent_skills.py) **[Verified]**); `description` (1–1024 chars covering what + when to trigger **[Verified]**); `version` (SemVer); `allowed_tools` (multi-select); `execution_mode` (`prompt-only` | `sandboxed-script` | `mcp-backed`); `instructions_md` (live preview + token gauge); optional `scripts/entry.py` (code editor + sandboxed dry-run button); `secret_keys` (encrypted store).
- **Validation Rules (Save / `.zip` / URL):** Require `<slug>/SKILL.md` at archive depth 1 (avoiding claude.ai nested-zip errors **[Verified]**); reject unknown top-level frontmatter keys; block `..` traversal/symlinks; run `ast.parse` + import allowlist checks on Python scripts; apply SSRF IP blocking + domain allowlists on URL fetches **[Verified pattern]**; version every save (`v1`, `v2`, rollback) and execute scripts via `bwrap` **[Inferred]**.

---

## 3. Local/Cloud LLM Routing on Raspberry Pi 5 (8 GB, CPU-Only)

### Pi 5 CPU `llama.cpp` Benchmarks & Candidates
Memory bandwidth (~25 GB/s LPDDR4X) caps Pi 5 decode, making sub-1B models ideal for always-on work **[Verified]**:
- **Primary Local Model ([`Qwen3-0.6B`](https://huggingface.co/Arm/qwen3) `Q4_K_M`, `/no_think`):** **~20–25.3 tok/s** decode (~414–600 MB RAM; `Q8_0` ~17.8 tok/s decode, ~163 tok/s prefill) **[Verified]**. Must set `enable_thinking=False` / `/no_think` to prevent `<think>` latency spikes **[Verified]**.
- **Fast Alternatives:** `LFM2-700M` `Q4_K_M` (**~24.7 tok/s** decode, ~130.7 tok/s prefill, ~1,039 MiB); `LFM2-350M` (`INT8`/GGUF, **~30–48 tok/s** decode, ~200–222 tok/s prefill, ~300–355 MB); `Gemma-3-270m` `Q8_0` (**~39–49 tok/s** decode, ~430–462 tok/s prefill, ~680 MB — best fine-tuned) **[Verified]**.
- **Heavier / Unsuitable:** `Qwen3-1.7B` `Q4_K_M` drops to **~4.5–11 tok/s** (~1.1 GB); `Gemma-3-1B` **~10–12 tok/s**; `TinyLlama-1.1B` **~25–30 tok/s** reported **[Verified]** (weak instruction fidelity **[Inferred]**); `Phi-3.5-mini` (3.8B) **~3–6 tok/s** on `llama-bench` (~2.2–2.4 GB) **[Verified]**. **SmolLM3** is 3.08B (360M is **SmolLM2-360M**) **[Verified]**. Tool specialists `Hammer2.1-0.5B` and `xLAM-2-1B-r` fit Pi RAM, whereas `ToolACE-8B` and `watt-tool-8B` are 8B and too large **[Verified]**.

### Routing Table & Fallback Matrix
| Task | Target | Speed / Latency | Cost |
| :--- | :--- | :--- | :--- |
| **Addressed to Me?** | `Silero VAD` (<1 ms) + [`Smart Turn v3`](https://github.com/pipecat-ai/smart-turn) (~8 MB, 12–65 ms) **[Verified]** + `Qwen3-0.6B /no_think` gate | ~80–140 ms **[Inferred]** | $0 |
| **1x Entry Filler (Silence → Convo)** | `Qwen3-0.6B /no_think` (≤12 tok, never mid-thinking) or cached clip | ~450–600 ms / <20 ms **[Inferred]** | $0 |
| **Intent / Tool Route** | `Qwen3-0.6B /no_think` (GBNF) or `Hammer2.1-0.5B` | ~120–250 ms **[Inferred]** | $0 |
| **Emotion + Gesture** | [`reachy-gestures`](https://huggingface.co/HuggingFaceM4/reachy-gestures) (~118M ONNX) | **<100 ms** (CM4) **[Given]** | $0 |
| **Turn Summary** | `LFM2-700M` or `Qwen3-0.6B` (async post-turn) | ~2–4 s async **[Inferred]** | $0 |
| **Standard Chat / Tools** | Fast Cloud ([Gemini 2.5 Flash-Lite](https://ai.google.dev/gemini-api/docs/pricing) / GPT-5 Nano) | ~250–450 ms TTFT **[Inferred]** | $0.05–$0.10 / $0.40 MTok **[Verified]** |
| **Complex / Deep Persona** | Frontier Cloud (Claude Sonnet / Gemini Pro + cache) | ~500–900 ms TTFT **[Inferred]** | ~$2–$4 / $10–$20 MTok (~90% cache read off) **[Verified]** |

**Fallbacks:** Cloud >2.5 s or offline → `Qwen3-0.6B /no_think` (skip remote MCP); Cloud `429/5xx` → secondary cloud → local; Local JSON fail → single GBNF retry → rule fallback; Addressee confidence <0.6 → stay silent **[Inferred]**.

---

## 4. Emotion → Movement & Layered Motion Architecture

Social robotics relies on **additive multi-track animation clocked to audio** rather than blocking clips:
- **Anki Cozmo/Vector ([`pycozmo`](https://github.com/zayfod/pycozmo)):** FlatBuffers `.bin` multi-track keyframes (head, lift, treads, face, lights, audio) **[Verified]** clocked to **audio samples** **[Given]** over a persistent mood state **[Verified]**.
- **Pollen Reachy Mini ([`reachy_mini`](https://github.com/pollen-robotics/reachy_mini)):** JSON trajectories ([`reachy-mini-emotions-library`](https://huggingface.co/datasets/pollen-robotics/reachy-mini-emotions-library)) paired with [`reachy-gestures`](https://huggingface.co/HuggingFaceM4/reachy-gestures) (<100 ms per-sentence gesture/silence selector **[Given/Verified]**).
- **Furhat, Jibo, NAO/Pepper & Moxie:** Furhat decouples **eye saccades** and micro-expressions (`BasicParams`); Jibo layers procedural breathing under clips; SoftBank `ALAutonomousLife` runs continuous idle/awareness; Moxie synchronizes multimodal cues **[Verified]**.
- **Motion Qualities & OSS:** Knight & Simmons' **Laban Effort** (*Weight, Time, Space, Flow*) maps persona dials (sarcasm/humor/honesty/discretion) onto speed, amplitude, and sharpness **[Verified]** **[Inferred]**. Ribeiro & Paiva (*Nutty Tracks*/SERA) and Hoffman & Ju show **anticipation** (80–120 ms windup), idle breathing, gaze shifts, and **additive base-pose layering** create agency **[Verified]**. Reuse [`reachy_mini`](https://github.com/pollen-robotics/reachy_mini) trajectory playback, [`pycozmo`](https://github.com/zayfod/pycozmo)'s track schema, and `scipy` cubic/PCHIP splines **[Inferred]**.

```mermaid
flowchart LR
    P["Persona Dials (Sarcasm, Humor, Honesty)"] --> L["Laban Effort Scaler (Speed, Amp, Easing)"]
    E["Emotion State (Valence, Arousal)"] --> B["Base Posture Offset (Slump vs. Upright)"]
    I["Idle Generator (Breathing + Saccades)"] --> SUM["Additive Channel Mixer (50 Hz)"]
    B --> SUM
    C["Co-Speech Beat / Gesture Clips"] --> L
    L --> SUM
    CLK["Audio-Sample Clock + Phoneme Timestamps"] --> C
    SUM --> CLAMP["Safety Clamp + Slew Limiter"]
    CLAMP --> SERVO["Servo / LED Hardware Bus"]
```

---

## 5. Dialogue-Act Performance Protocol, Streaming & Cancellation

For **<300 ms** first-sentence speech, tool calls (`speak(...)`) add a round-trip stall, inline tags (`[happy]`) risk token-split TTS leaks **[Verified]**, and standard JSON envelopes delay `text` until preceding keys finish **[Inferred]**. **Recommended Hybrid:** Stream clause-level **prefix-ordered NDJSON** (metadata first, `text` last) through a stateful streaming parser; if an LLM drops metadata, fall back to the two-stage `reachy-gestures` ONNX classifier (**<100 ms** **[Given]**):

```json
{"epoch":14,"emotion":"dry_wit","intensity":0.65,"gestures":[{"clip":"shoulder_raise","anchor_word":"technically","lead_ms":90}],"text":"Technically, that plan survives reality for four seconds."}
```
*(Local `llama.cpp` GBNF enforces exact key order so characters inside `"text":"..."` stream straight to Piper **[Inferred]**.)*

**Word Alignment & Barge-In:** Stock Piper VITS drops intermediate durations **[Verified]**; using a **patched Piper voice** exposing phoneme durations **[Given]**, map `anchor_word` to `target_sample = word_start_sample - int(lead_ms * sample_rate / 1000)` on the audio-sample clock **[Given/Inferred]**. Unpatched voices fall back to proportional character-weight distribution across chunk samples **[Inferred]**. Every turn carries a monotonic `epoch` (extending [module_toolloop.py](/Users/stefano/Projects/TARS-AI/src/modules/module_toolloop.py) **[Verified]**); VAD barge-in increments `epoch`, cancels HTTP/LLM streams, flushes ALSA buffers, drops queued sample triggers, and slews servos smoothly to idle **[Inferred]**.

---

## 6. Prompt & Persona Composition Pipeline (Token Budgets)

Replacing the predecessor's monolithic [module_prompt.py](/Users/stefano/Projects/TARS-AI/src/modules/module_prompt.py) (881 lines), [TARS.json](/Users/stefano/Projects/TARS-AI/src/character/TARS/TARS.json), and 18-key [persona.ini](/Users/stefano/Projects/TARS-AI/src/character/TARS/persona.ini) **[Verified]**, combine **Anthropic/OpenAI KV-cache prefix ordering** (`Tools → System → Messages` **[Verified]**), **SillyTavern [`chara_card_v2`](https://github.com/malfoyslastname/character-card-spec-v2) + `character_book`** **[Verified]**, **[Letta](https://github.com/letta-ai/letta) memory blocks** **[Verified]**, and **[Priompt](https://github.com/anysphere/priompt) priority pruning** **[Verified]**:

| Order | Block | Cache Role | Cloud Budget | Pi Local Budget |
| :--- | :--- | :--- | :--- | :--- |
| 1 | **MCP Tools + `SKILL.md` Index** (`~30–50 tok/skill`) **[Verified]** | Immutable Prefix #1 | 700 tok | 250 tok (3 meta-tools) |
| 2 | **`chara_card_v2` + Bucketed Dial Rubric** (honesty/humor/sarcasm/discretion → rules) | Immutable Prefix #2 | 450 tok | 250 tok |
| 3 | **Letta Core Memory (`<human>`, `<directives>`)** (updated async post-turn) | Semi-static | 400 tok | 150 tok |
| 4 | **Triggered Lorebook (`character_book`) + World/Sensor State** (time, battery, speaker) | **Dynamic Suffix** (never in prefix!) | 450 tok | 150 tok |
| 5 | **Rolling Summary + Raw Turns** (Priompt priority-drop oldest first) | Dynamic Tail | 2,500 tok | 700 tok |
| **Total** | **Strict Working Ceiling** | **~90% Prefix Hit Rate** **[Verified]** | **4,500 tok** | **1,500 tok** |

---

## 7. Do-Not-Use List
- **Legacy MCP HTTP+SSE (`2024-11-05`):** Deprecated; use `2026-07-28` Streamable HTTP + `stdio` **[Verified]**.
- **MetaMCP / IBM ContextForge / Docker MCP Gateway on Pi 5 (8 GB):** Postgres/Redis/Docker containers or per-namespace stdio duplication cause severe RAM pressure/OOMs **[Verified]**.
- **`open-webui/mcpo` as MCP Gateway:** Outputs OpenAPI REST, not unified MCP **[Verified]**.
- **Voice Auto-Install of MCP Servers:** Direct RCE + tool-poisoning/rug-pull vector without staged UI confirmation, `bwrap`, and `tools/list` SHA-256 pinning **[Verified]**.
- **3B–8B Local Models (`Phi-3.5-mini`, `SmolLM3-3B`, `ToolACE-8B`, `watt-tool-8B`) on Pi 5 CPU:** Too slow (3–6 tok/s for 3.8B) and memory-starved beside STT/TTS/AEC **[Verified]**.
- **Qwen3 Thinking Mode on Router/Filler Calls:** `<think>` tokens destroy voice TTFT; force `/no_think` **[Verified]**.
- **Stock Unpatched Piper for Word-Aligned Gestures / Blocking Motion Clips:** Stock Piper drops phoneme timings **[Verified]**; blocking clips break audio-sample sync and barge-in **[Given/Inferred]**.
- **Timestamps/Volatile State in System Prompt Prefix:** Busts LLM KV prompt caches every turn **[Verified]**.
