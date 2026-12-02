# Configuration

All runtime settings live in two files at the repo root: **`src/config.ini`** (INI, one section per subsystem — seeded from `src/config.ini.template` by `Install.sh`) and **`.env`** (API secrets — seeded from `.env.template`, loaded via `python-dotenv` in `module_config.py`). The web UI config editor reads/writes `src/config.ini` (`GET /get_config`, `POST /save_config`; hover the (i) icon next to any key for its description). After editing, restart TARS (`POST /reboot_program` — see [Running TARS](running.md)).

!!! warning "Never commit secrets"
    `.env` and `src/config.ini` are gitignored. Keys stay on the robot only — never in git, issues, or chat.

## `.env` keys (`.env.template`)

| Key | Used by |
|---|---|
| `OPENAI_API_KEY` | `[LLM] llm_backend = openai`; OpenAI STT/TTS/vision |
| `GROK_API_KEY` | `llm_backend = grok` |
| `DEEPINFRA_API_KEY` | `llm_backend = deepinfra` |
| `OTHER_API_KEY` | `llm_backend = other` — e.g. **Mistral**: `base_url = https://api.mistral.ai`, `other_model = zai-glm-5-3-flash` |
| `ELEVENLABS_API_KEY` | Scribe STT (`module_stt.py`), ElevenLabs TTS (`module_elevenlabs.py`) |
| `FISH_AUDIO_API_KEY` | Fish.audio TTS — chain provider `fishaudio` (`module_fishaudio.py`) |
| `SPEECHIFY_API_KEY` | Speechify TTS — chain provider `speechify` (`module_speechify.py`) |
| `EXTERNAL_API_KEY` | Bearer key for the companion companion server — sent as `Authorization: Bearer …` by the STT (`/save_audio`), TTS (`/tts/generate`) and vision clients |
| `VISION_API_KEY` | dedicated vision API key (falls back to the LLM key) |
| `DISCORD_TOKEN` | `skill_discord` |
| `HA_TOKEN` | `home-assistant` Agent Skill |

`module_config.get_api_key()` maps the active `[LLM] llm_backend` to its env var and injects it as `CONFIG['LLM']['api_key']`, sent as `Authorization: Bearer <key>`.

## Reading model output (block-list content)

GLM-family models (e.g. `zai-glm-5-3-flash`) return `message.content` as a **list of blocks** — `[{"type": "thinking", ...}, {"type": "text", "text": ...}]` — rather than a string. Any code that reads a non-streaming response must go through `module_llm.content_text()`, which keeps only the `text` blocks (the private `_delta_text` alias still works for older callers). Calling `.strip()` on the raw value raises `AttributeError: 'list' object has no attribute 'strip'`; that silently broke the web-search summarizer, so every weather answer came back empty after ~12 s and the round fell through to listening.

Token budgets must also leave room for the reasoning blocks: this model spends anywhere from ~70 to ~400 tokens thinking before it writes a single word. The search summarizer uses `max_tokens = 800` and the radio intro `600` for that reason — a budget of 250 produced an empty `text` block.

## `src/config.ini` sections (`src/config.ini.template`)

### `[CHAR]` — character & user
`character_card_path` (relative to `src/`, default `character/TARS/TARS.json`), `user_name`, `user_details`, `location_name`, `temperature_unit` (default `celsius`; `celsius | fahrenheit` — unit used in spoken weather answers; every temperature is spoken with its unit, for example "68 degrees Fahrenheit"; this is separate from the dashboard screensaver's `[Weather] temp_unit` in `dashboard.ini`), `latitude`/`longitude` (location-aware answers), `responses` (phrases said right after the wake word, JSON array), `enable_thinking_responses` + `thinking_responses` (filler phrases while the LLM thinks — your list IS the general pool: its phrases serve everyday questions and act as the fallback when a category pool is empty; a non-empty list replaces the built-in general phrases, `[]` means silence on everyday questions, and a missing key falls back to the built-in bank; TARS also keeps a built-in bank of phrases sorted by what you asked for — search, vision, movement, music, creative, smart home, system, compute, reminder, identity, skill, MCP — tried first when your request matches a category). `thinking_refresh_enabled` (default `false`) + `thinking_refresh_minutes` (default `120`, minimum 1) — an optional background refresh that asks the AI for new filler phrases per category, only while idle (standing by, not moving, not talking, CPU under 70 °C) and never overwriting your list; the web UI also has a manual "Thinking phrases" refresh button in the **System** panel. In that panel the two phrase boxes — the wake-word `responses` and the filler `thinking_responses` — sit side by side at 50/50; the three settings (`enable_thinking_responses`, `thinking_refresh_enabled`, `thinking_refresh_minutes`) stack under the wake-word box on the left, and the refresh card sits under the filler box on the right. Those settings cascade by **greying out, never by hiding**: with `enable_thinking_responses` off, `thinking_refresh_enabled` and `thinking_refresh_minutes` (and the refresh button) are disabled but stay on screen; with `thinking_refresh_enabled` off, `thinking_refresh_minutes` is disabled while the manual refresh button stays available (a manual refresh is always allowed). Disabled fields still save their values, so nothing is lost.

### `[LLM]` — the brain, called directly from the Pi
`llm_backend` (`openai | grok | deepinfra | other`), `base_url` (used by `other`; the Pi POSTs to `{base_url}/v1/chat/completions`), `openai_model` / `grok_model` / `other_model`, `systemprompt`, `contextsize` (history tokens; 2000 on Pi Zero 2 up to 16000 on Pi5, template default 16000), `max_tokens`, `seed` (-1 = random), `temperature`, `top_p`, `json_mode` (disable for backends without `response_format`), `override_encoding_model` (tokenizer, `cl100k_base` default).

Deferred reply loop keys (all optional — old config.ini files keep working):

- `tool_loop_max_hops` (default `2`) — max follow-up rounds after tool results.
- `tool_call_timeout` (default `60`) — per-tool-call timeout in seconds.
- `request_timeout` (default `120`) — LLM HTTP request timeout in seconds.
- `deferred_loop_enabled` (default `True`) — master switch; `false` = legacy blocking behavior for one release (see [Voice Pipeline](voice-pipeline.md)).

### `[STANDARD_SKILLS]` — the Agent Skills pool

`enabled` (default `True`, master switch), `body_char_limit` (default `4000`, how much of a skill body `load_skill` returns), `prompt_budget_chars` (default `3000`, the agent-skills prompt block budget — overflow drops entries alphabetically and logs each drop). Per-skill config values persist under `[SKILL_STD:<name>]` sections.

### `[SKILL_STD:home-assistant]` url

The `home-assistant` Agent Skill reads its URL from `[SKILL_STD:home-assistant] url` in `config.ini`
(fallback: `HA_URL` in `.env`). Hand-edit this value — there is no UI writer for standard-skill
config in v1. Live `[SKILL:home_assistant]` sections from the old built-in are preserved by
`app_cms` and harmless.

### `[MCP]` — the MCP client

`enabled` (default `True`), `prompt_budget_chars` (default `4000`, the MCP tools prompt block budget), `request_timeout` (default `30` s per JSON-RPC request), `health_interval_s` (default `60`, periodic ping; `0` disables), `restart_max_attempts` (default `3` consecutive failures before a server is degraded). See [MCP](mcp.md).

### `[STT]` — wake word + speech-to-text
`language`, `wake_word` (2–3 syllables works best), `wake_word_processor` (`sherpa-onnx | atomik | fastrtc` on Pi5), `atomik_mode` (`auto | model | template`), `sensitivity` (**1–10: 1 = strict, 10 = lenient** — corrected in this fork; see [Voice Pipeline](voice-pipeline.md)), wake gates (`vad_transcript_verify`, `vad_speaker_verify`, `vad_presence_gate`), `stt_processor` (`sherpa-onnx | fastrtc | silero | openai | external | elevenlabs`), `external_url`, `elevenlabs_stt_model` (`scribe_v2`), `vad_method` (`smart-turn | sherpa-onnx | silero | rms`), `use_indicators` (beeps), `enable_bargein` / `bargein_mode` (`fuzzy | voiceprint`) / `bargein_sensitivity`, `speechdelay` (tenths of a second), `speaker_id_enabled` / `speaker_id_threshold`, `mic_amp_gain`, `silence_margin`, `sherpa_onnx_denoise`, `sherpa_onnx_punctuation`.

### `[TTS]` — speech output (ordered provider chain)
`ttsoption` (`espeak | piper | silero | elevenlabs | openai | fishaudio | speechify | other | external`) is the **primary** provider; `tts_fallback_list` (comma-separated, or a JSON array like `["speechify","piper"]`) holds the rest. The effective chain is `dedup([ttsoption] + tts_fallback_list)` with **`espeak` always appended last**; on any provider failure (quota exhausted, rate limited, auth error, timeout, empty audio) the chain fails over to the next provider with a logged reason (template default: `ttsoption = piper`, `tts_fallback_list = external,piper,espeak` — fully offline). `other` falls through to the fallback list, whose `external` entry uses `ttsurl` + `tts_voice` (external server). Cloud providers (`fishaudio`, `speechify`, `elevenlabs`, `openai`) and `external` all use the per-request HTTP timeout `tts_timeout` (seconds, default **30**). Playback volume for every provider is `tts_volume` (**0.0–2.0**, default **1.0**; out-of-range values are clamped).

Per-provider keys: `toggle_charvoice` (use the character card's voice), `elevenlabs_voice_id`, `elevenlabs_model` (`eleven_multilingual_v2 | …`), `openai_voice`, `fishaudio_model` (**`s2.1-pro-free`** default — sent as the `model` HTTP header on *every* Fish request; omitting it silently bills the paid model. When the free tier starts returning 402, top up and set `fishaudio_model = s2.1-pro` — a config-only change, the chain's failover covers the gap), `fishaudio_stream` (**True** default — HTTP streaming with `format: pcm` + `sample_rate: 44100`, yielding ~1 s WAV slices for a low time-to-first-audio ≈ 0.4 s; `False` = whole-clip wav as before), `fishaudio_latency` (`low | balanced | normal` — the Fish request `latency` field; template default **`low`**), `fishaudio_reference_id` (Fish voice model id from `https://fish.audio/m/<id>`; empty = Fish's default voice), `speechify_voice_id` (`george` default — list the catalog with `GET https://api.speechify.ai/v1/voices` using `SPEECHIFY_API_KEY`), `speechify_model` (`simba-3.5`), `speechify_stream` (**True** default — one streamed `/v1/audio/stream` request per utterance; `False` = the legacy one-request-per-sentence wav path), `speechify_output_format` (**`pcm_24000`** default; any `pcm_<rate>` — non-pcm values fall back to the default with a warning), `piper_multispeaker` + `piper_speaker_<emotion>` (0–7) mapping emotion to speaker id, `piper_voice` (**empty** default = the character voice `character/<name>/voice/<name>.onnx` from the TARS-AI Hugging Face repo; a stock Piper voice id, e.g. `en_US-hfc_male-medium`, is stored as `character/<name>/voice/<id>.onnx` and downloaded from the upstream rhasspy/piper-voices repo so a voice swap survives a reinstall — malformed ids fall back to the character voice with a warning), and the local-Piper robot voice: `piper_robot_fx` (bool) + `piper_fx` (sox effect chain, default `pitch -150 flanger 5 3 0 70 0.4 triangle 25 quad gain -n -3`) applied post-synthesis — needs `sox` installed, otherwise the raw Piper audio plays. Cloud API keys live in `.env` (`FISH_AUDIO_API_KEY`, `SPEECHIFY_API_KEY`), never in `config.ini`. See [Voice Pipeline](voice-pipeline.md) for the full chain semantics and error classification.

### `[EMOTION]`, `[VISION]`, `[RAG]`
`[EMOTION]`: `enabled`, `emotion_method` (`llm` — zero extra RAM | `classifier` — local HF model ~500 MB), `emotion_model` (use the ONNX variant, e.g. `SamLowe/roberta-base-go_emotions-onnx`).
`[VISION]`: `enabled` (~1 GB RAM), `camera_rotation` (0/90/180/270), `vision_processor` (`blip | llm | openai | external`), `use_llm_backend`, `base_url`, `vision_model`, `vision_max_tokens`.
`[RAG]`: `enabled`, `enable_topic_tracking`, `strategy` (`hybrid` recommended | `naive`), `context_window`, `max_memories`, `top_k`, `recency_boost_days`, `embedding_source` (`local | openai | external`), `embedding_url`.

### `[ACCESS]`, `[UI]`, `[CONTROLS]`, `[BATTERY]`, `[SERVO]`
`[ACCESS]`: `webui_enabled`, `webui_port` (80 = no port in the URL), `webui_password`, `webui_theme` (auto-discovered from `css/themes/`).
`[UI]`: on-device display — `screen_width`/`screen_height`, `UI_enabled`, `use_camera_module`, `show_mouse`, `fullscreen`, `show_time`, `show_cpu_temp`, `ampm_format`, `app` (`terminal | dashboard | clock | eyes`), `target_fps`, `font_size`, `screensaver_timer`, `screensaver_cycle_interval`, `screensaver_list`.
`[CONTROLS]`: gamepad `enabled`, `ventilate`, `voicemovement` (**required** for voice-triggered movement), `swap_turn_directions`, `invert_y`, `controller_name`.
`[BATTERY]`: `battery_enabled`, `battery_auto_shutdown`, `battery_capacity_mAh`, `battery_initial_voltage`, `battery_cutoff_voltage` (INA260 @ 0x41 — see [Hardware](hardware.md)).
`[SERVO]`: `arms_present` (gates all `has_arms` movements), leg calibration (`leftUpHeight`, `leftDownHeight`, `rightUpHeight`, `rightDownHeight`, `forwardLeftLeg`, `backLeftLeg`, `forwardRightLeg`, `backRightLeg`, `perfect*Offset` trims) and arm ranges (`leftMainMin/Max`, `leftForarmMin/Max`, `leftHandMin/Max` + right equivalents + offsets).

### `[SKILL:<name>]`

!!! note "Built-in Commands vs skill identifiers"
    The web UI and docs call this pool **Built-in Commands**. The internal identifiers keep their historical names: `config.ini` sections stay `[SKILL:<name>]`, files stay `skill_*.py`, and the API routes stay `/get_skills`, `/toggle_skill`, `/save_skill_config`. These are stable identifiers, not labels — nothing needs migrating.

Per-command config and enable flag, e.g. `[SKILL:discord] disabled = true`. The template disables discord, generate_image, generate_music, network_camera, launch_retropie by default. Toggle via the web UI (`POST /toggle_skill`) or by editing the file.

## Pointing the robot at the server host server

`scripts/configure_tars_client.sh <EXTERNAL_API_KEY>` rewrites `src/config.ini` idempotently (section-scoped `sed`; **`[LLM]` is deliberately untouched**) and upserts `EXTERNAL_API_KEY` in `.env`:

```bash
./scripts/configure_tars_client.sh <EXTERNAL_API_KEY>
# [TTS]    ttsoption = piper,  tts_fallback_list = fishaudio,elevenlabs,speechify,external,espeak
#           ttsurl = http://<server-host>:5678,  fishaudio_reference_id = 6a57e35f…,
#           piper_voice = en_US-hfc_male-medium,  piper_multispeaker = False,  piper_robot_fx = True
# [STT]    stt_processor = elevenlabs, external_url = http://<server-host>:5678
# [VISION] vision_processor = external, use_llm_backend = False, base_url = http://<server-host>:5678
# [RAG]    embedding_source = external, embedding_url = http://<server-host>:5678
```

It prints a diff of exactly those changes. The Bearer key is then sent automatically on STT/TTS/vision calls. See [Server Mode](server-mode.md).

## Editing config from the web UI vs by hand

Both write the same file. The web UI config editor (`GET /get_config` / `POST /save_config`) exposes every key of `src/config.ini.template` with its description — hover the (i) icon. A key your `config.ini` **predates** still appears in the form, showing the template default (`module_config.resolve_ui_config_values()`), so upgrading to a release that adds a config key never hides that key; saving then writes it into `config.ini`. Hand-editing is fine too; `module_config.load_config()` re-reads the file (with a small cache), and `module_servoctl.refresh_config()` hot-reloads all `[SERVO]` offsets without touching the PCA9685. Either way, **restart the app** (`POST /reboot_program`) for most changes to take effect.

```bash
curl -b /tmp/tars.cookie http://<pi-ip>/get_config | python3 -m json.tool | head -20
```

## Related files

- `src/dashboard.template.ini` — dashboard layout template used by the web UI.
- `src/config.ini` — your live config (gitignored; seeded from the template by `Install.sh`).
- `.env` — secrets (gitignored; seeded from `.env.template`). `module_config.py` loads it with `python-dotenv` at import time, so a running app picks up `.env` changes only after restart.
- `[SKILL:<name>]` sections — created on demand when a built-in command defines a `config` schema or is toggled in the web UI; per-skill values are exposed to the skill as `context["skill_config"]`.

!!! note "Section-scoped edits"
    `configure_tars_client.sh` never touches `[LLM]` even though it also has a `base_url` — its `sed` replacements are scoped between the section header and the next `[` line, so `[LLM] base_url` (your direct LLM endpoint) is preserved verbatim.

## Editing config from the shell

`src/config.ini` is INI — edit it directly or with `sed` (section-scoped, like the script does):

```bash
# change wake word sensitivity
sed -i '/^\[STT\]/,/^\[/s/^sensitivity[[:space:]]*=.*/sensitivity = 8/' src/config.ini
# change web UI port (then restart the app)
sed -i '/^\[ACCESS\]/,/^\[/s/^webui_port[[:space:]]*=.*/webui_port = 8080/' src/config.ini
```

Then restart: web UI Config tab → reboot button (`POST /reboot_program`), or `python3 App-Stop.py && ./tars-launcher.sh`. Config is read once at startup — edits never apply live.

## Built-in command sections

Every `src/skills/skill_*.py` gets an optional `[SKILL:<name>]` section in `config.ini` for `disabled` and custom keys; the template ships with `discord`, `generate_image`, `generate_music`, `network_camera`, `launch_retropie` disabled by default. The web UI Config tab lists all discovered built-in commands with toggles (`GET /get_skills`, `POST /toggle_skill`, `POST /save_skill_config`). Authoring new built-in commands: [Development](development.md).

### Video playback (`video` command)

The `video` built-in command plays web videos in an internal mpv window on the
device display.  It replaces the external-browser built-in.

**Requirements:** mpv and yt-dlp.  The Install.sh media deltas install mpv on
Pi 4 and Pi 5, and yt-dlp on Pi 4 and Pi 5.  Run `pip install -U yt-dlp` in
the virtual environment if missing.

**Stop affordances:** **tap anywhere on the video surface** is the reliable
stop during playback (any mouse or touch input quits mpv).  Voice ("stop the
video") is understood, but while mpv holds the audio device TARS cannot hear
or speak (see below), so a voice stop is effectively answered once playback
ends — tap to stop immediately.

**During playback:** mpv owns the USB audio device, so TARS is effectively
deaf and mute until the video stops: voice commands are not actioned
mid-video, and spoken confirmations or error lines may not be audible.  This
is a known limitation; an audio handoff (TARS yields the device during video)
is a planned follow-up.

**Return behaviour:** when the video stops, the on-device display returns
automatically to the *previous app* — or to the base visualization if no app
was active.  ESC exits the current app.

**Per-site toggles** in `[SKILL:video]` (booleans):

| Key | Default | Sites |
|---|---|---|
| `site_youtube` | `true` | youtube.com, youtu.be |
| `site_vimeo` | `true` | vimeo.com |
| `site_dailymotion` | `true` | dailymotion.com |
| `site_twitch` | `true` | twitch.tv (clips and VODs only) |
| `site_us_news` | `false` | cnn.com, nbcnews.com, abcnews.go.com, cbsnews.com, foxnews.com |
| `site_tiktok` | `false` | tiktok.com |
| `site_bbc_iplayer` | `false` | bbc.co.uk, bbc.com (UK-only — needs a UK IP) |

**Extractor-rot caveat:** the site matrix is a 2026-11-15 snapshot.  If a site
fails after a yt-dlp update, it is a yt-dlp extractor issue, not a TARS bug.
**Live streams** are not supported.  YouTube bot-check troubleshooting (cookies)
is parked for a future release.

