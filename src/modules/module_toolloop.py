"""
Module : Tool Loop (deferred reply, D1)
Author: Charles-Olivier Dion (AtomikSpace)
Contact: atomikspace.labs@gmail.com
Copyright (c) 2026 Charles-Olivier Dion

This file is authored by Charles-Olivier Dion and is dual-licensed.

Non-Commercial License:
This file is licensed under Creative Commons Attribution-NonCommercial 4.0 International (CC-BY-NC 4.0).
You may use, modify, and redistribute this file for NON-COMMERCIAL purposes only, with attribution.

Commercial License:
Commercial use (including selling products, paid services, SaaS, subscriptions, Patreon rewards, or derivatives)
requires a separate written license from Charles-Olivier Dion (AtomikSpace).

This license applies only to this file and does not override licenses of other files in the repository.

The deferred reply loop (design §2): result-bearing tool calls trigger a
holding line, run, then a follow-up LLM completion composes the final
spoken reply from the results.  Fire-and-forget tools NEVER enter the
loop — the caller's existing side-effect thread stays the single
dispatcher for them (a loop-side dispatch would run every movement
twice).
"""
import concurrent.futures
import threading
import time
from dataclasses import dataclass
from typing import Callable, Optional

from modules.module_messageQue import queue_message
from modules.module_config import load_config
from modules.module_toolregistry import (get_registry, ToolContext,
                                          ToolResult)

FALLBACK_LINE = "I hit a snag finishing that — check the logs."
HOLDING_LINE = "On it — I'll report back."
LEGACY_UNAVAILABLE_LINE = "That tool isn't available in legacy mode."
TOOL_RESULT_CHAR_LIMIT = 10000  # result text truncated before the follow-up
REPLY0_GATE_TIMEOUT = 120  # bounded wait on the reply-0 gate (seconds)
SPEAKABLE_CHAR_LIMIT = 500  # spoken tool-data cap (house precedent: the
                             # web_search degraded path and _timeout's log)


def _trim_speakable(parts, speakable_parts):
    """Join the speakable parts entries (name prefix stripped) into one
    spoken string, capped at SPEAKABLE_CHAR_LIMIT and cut at the last
    sentence boundary. Returns None when nothing qualifies."""
    texts = []
    for entry, ok in zip(parts, speakable_parts):
        if not ok:
            continue
        _, _, text = entry.partition(": ")  # strip the toolloop's prefix
        text = text.strip()
        if text:
            texts.append(text)
    if not texts:
        return None
    joined = " ".join(texts)
    if len(joined) <= SPEAKABLE_CHAR_LIMIT:
        return joined
    head = joined[:SPEAKABLE_CHAR_LIMIT]
    cut = max(head.rfind(". "), head.rfind("! "), head.rfind("? "))
    if cut > 0:
        return head[:cut + 1]  # keep the terminator, drop the space
    return head.rstrip()  # no boundary within the cap — hard cut


@dataclass
class TurnCallbacks:
    """Per-turn delivery: speak is the harness's TTS/emit/send channel;
    on_state is a UI/log hook (default no-op); wait_for_reply0 is the
    voice harness's reply-0-drained gate — speak blocks on it (bounded)
    so the follow-up never talks over reply-0 TTS (None = no gate)."""
    speak: Callable[[str], None]
    on_state: Callable[[str], None] = lambda state: None
    wait_for_reply0: Optional[threading.Event] = None


def _short(text, limit=80):
    """Bounded log fragment — long names/reasons are truncated so every
    TOOLLOOP line stays single-line and non-spammy (never the full prompt
    or full tool output)."""
    text = str(text)
    return text if len(text) <= limit else text[:limit - 1] + "…"


def _wait_for_reply0(callbacks):
    """Block until the caller's reply-0 TTS has drained (bounded wait —
    a missing set can never hang the turn thread forever)."""
    gate = callbacks.wait_for_reply0
    if gate is None:
        return
    if not gate.wait(timeout=REPLY0_GATE_TIMEOUT):
        queue_message("TOOLLOOP: reply-0 gate never set — speaking anyway")


# ── epoch cancellation ──────────────────────────────────────────────
# A process-global counter per source; every utterance callback entry
# bumps it.  A turn thread that sees a stale epoch is CANCELLED — its
# results are logged and discarded, never injected into the new turn.

_epochs = {}
_epoch_lock = threading.Lock()


def fire_and_forget_calls(parsed):
    """The turn's NON-result-bearing function calls — the caller's
    side-effect thread must still dispatch these when the deferred loop
    owns the result-bearing ones (a mixed turn drops nothing; design §2
    fire-and-forget dispatch is immediate and unconditional)."""
    if not isinstance(parsed, dict):
        return []
    calls = parsed.get("function_calls") or []
    out = []
    for call in calls:
        if not isinstance(call, dict):
            continue
        descriptor = get_registry().get(call.get("function", ""))
        if descriptor is None or not descriptor.result_bearing:
            out.append(call)
    return out


def bump_epoch(source):
    """Invalidate any in-flight turn for this source (new utterance)."""
    with _epoch_lock:
        _epochs[source] = _epochs.get(source, 0) + 1
        return _epochs[source]


def _current_epoch(source):
    with _epoch_lock:
        return _epochs.get(source, 0)


class ToolLoopRunner:
    """Owns everything after `parsed` returns, for result-bearing turns."""

    def __init__(self, followup_fn):
        """followup_fn(user_input, prior_reply, tool_results_text, source)
        -> parsed dict | str | None — injected; the loop never imports
        module_llm (testable without network)."""
        self._followup_fn = followup_fn

    # ── turn entry ────────────────────────────────────────────────

    def start_turn(self, parsed, user_text, source, callbacks):
        """Classify the turn's function calls.

        Returns True iff the turn entered the loop (a daemon turn thread
        now owns it).  Returns False immediately when no call is
        result-bearing — classification only, ZERO dispatch: the
        caller's existing side-effect thread stays the single dispatcher
        for fire-and-forget calls.
        """
        if not isinstance(parsed, dict):
            return False
        # Rollback switch (checked once per turn): config false → the
        # one-release legacy blocking path, no loop
        if not load_config().get("LLM", {}).get("deferred_loop_enabled",
                                                 True):
            return self._run_blocking_legacy(parsed, user_text, source,
                                             callbacks)
        callbacks.on_state("CLASSIFY")
        calls = self._result_bearing_calls(parsed.get("function_calls"))
        if not calls:
            return False
        # Holding line (design §2 step 3): reply-0 doubles as the natural
        # holding line (the caller's pipeline speaks it — no double-speak);
        # only when reply-0 is empty does the loop supply one.
        reply0 = parsed.get("reply", "") or ""
        if not reply0.strip():
            played = False
            try:
                from modules.module_llm import _maybe_play_thinking_response
                played = bool(_maybe_play_thinking_response(
                    tool_names=[str(call.get("function", ""))
                                 for call in calls],
                    source=source))
            except Exception:  # noqa: BLE001 — holding line must never fail a turn
                played = False
            if not played:
                try:
                    callbacks.speak(HOLDING_LINE)
                except Exception as exc:  # noqa: BLE001
                    queue_message(f"TOOLLOOP: speak callback failed: {exc}")
        names = ", ".join(str(call.get("function", ""))
                          for call in calls)
        queue_message(f"TOOLLOOP: turn start (source={source}) "
                      f"— tools: {_short(names)}")
        epoch = _current_epoch(source)
        threading.Thread(
            target=self._run_turn,
            args=(parsed, user_text, source, callbacks, epoch, calls),
            daemon=True, name=f"toolloop-{source}").start()
        return True

    def _run_blocking_legacy(self, parsed, user_text, source, callbacks):
        """One-release rollback (deferred_loop_enabled = false).

        The caller owns fire-and-forget dispatch on every path: this legacy
        thread runs ONLY the result-bearing calls (today's blocking-tool
        semantics for them) — result-bearing builtin results are spoken
        directly; MCP/agent-skill result tools (not yet existing) speak the
        canned fallback.  Returns False for turns with no result-bearing
        calls — the caller's background side-effect thread handles those
        exactly as today.
        """
        all_calls = parsed.get("function_calls") or []
        result_calls = self._result_bearing_calls(all_calls)
        if not result_calls:
            return False
        # Daemon thread, NOT inline: the caller (module_main) cannot reach
        # pipeline.join — which sets the reply-0 gate — until start_turn
        # returns; a synchronous gate wait would deadlock the voice harness.
        threading.Thread(target=self._blocking_legacy_turn,
                         args=(parsed, user_text, source, callbacks),
                         daemon=True, name=f"toolloop-legacy-{source}").start()
        return True

    def _blocking_legacy_turn(self, parsed, user_text, source, callbacks):
        all_calls = parsed.get("function_calls") or []
        # ONLY the result-bearing calls — the caller's started-branch already
        # dispatched the fire-and-forget share; dispatching them here too
        # would run every movement twice (review F1-REG1)
        result_calls = self._result_bearing_calls(all_calls)
        ctx = ToolContext(bot_response=parsed, user_input=user_text,
                          source=source, config=load_config())
        # the follow-up must never speak over reply-0 TTS (review F2)
        _wait_for_reply0(callbacks)
        result_results = []
        for call in result_calls:
            name = call.get("function", "")
            descriptor = get_registry().get(name)
            result = get_registry().dispatch(
                name, call.get("parameters", {}) or {}, ctx)
            result_results.append((descriptor, result))
        for descriptor, result in result_results:
            if (descriptor.kind == "builtin"
                    and result.content and not result.is_error):
                line = result.content
            else:
                line = LEGACY_UNAVAILABLE_LINE
            try:
                callbacks.speak(line)
            except Exception as exc:  # noqa: BLE001
                queue_message(f"TOOLLOOP: speak callback failed: {exc}")
        callbacks.on_state("IDLE")
        return True

    # ── the turn thread ───────────────────────────────────────────

    def _run_turn(self, parsed, user_text, source, callbacks, epoch,
                  initial_calls):
        config = load_config()
        llm = config.get("LLM", {})
        max_hops = llm.get("tool_loop_max_hops", 2)
        default_timeout = llm.get("tool_call_timeout", 60)
        request_timeout = llm.get("request_timeout", 120)
        deadline = (time.monotonic()
                    + max_hops * (default_timeout + request_timeout))
        ctx = ToolContext(bot_response=parsed, user_input=user_text,
                          source=source, config=config)
        t0 = time.monotonic()

        parts = []
        generic_parts = []
        generic_speakable_parts = []
        deterministic_parts = []
        pending = initial_calls
        hops_used = 0
        while True:
            if not self._epoch_ok(source, epoch):
                return self._cancel(callbacks, source)
            callbacks.on_state("TOOLS_RUNNING")
            for name, result, duration in self._run_tools(
                    pending, ctx, default_timeout):
                if result.is_error:
                    queue_message(
                        f"TOOLLOOP: tool {_short(name)} ERROR in "
                        f"{duration:.1f}s: {_short(result.content)}")
                else:
                    queue_message(
                        f"TOOLLOOP: tool {_short(name)} ok in "
                        f"{duration:.1f}s ({len(result.content)} chars)")
                text = (result.content if not result.is_error
                        else f"ERROR: {result.content}")
                parts.append(f"{name}: {text}")
                structured = getattr(result, "structured", None) or {}
                if (structured.get("deterministic_speech")
                        and not result.is_error and text.strip()):
                    deterministic_parts.append(text)
                else:
                    generic_parts.append(f"{name}: {text}")
                    generic_speakable_parts.append(
                        self._speakable_entry(name, result))
            if not self._epoch_ok(source, epoch):
                return self._cancel(callbacks, source)
            deterministic_text = "\n".join(deterministic_parts)
            if deterministic_text and not generic_parts:
                queue_message("TOOLLOOP: deterministic tool result — "
                              "speaking directly")
                return self._speak(callbacks, source, epoch,
                                   deterministic_text)
            if time.monotonic() > deadline:
                if deterministic_text:
                    return self._speak_tool_data(
                        callbacks, source, epoch, generic_parts,
                        generic_speakable_parts, prefix=deterministic_text)
                return self._timeout(callbacks, parts)
            callbacks.on_state("FOLLOWUP_LLM")
            hops_used += 1
            tool_text = "\n".join(generic_parts)[-TOOL_RESULT_CHAR_LIMIT:]
            followup = self._safe_followup(
                user_text, parsed.get("reply", "") or "", tool_text,
                source)
            if not self._epoch_ok(source, epoch):
                return self._cancel(callbacks, source)
            if followup is None:
                # request failure -> speak the tool data when any entry is
                # speakable (G9), else the timeout fallback
                queue_message(f"TOOLLOOP: hop {hops_used} follow-up "
                              f"FAILED — speaking fallback")
                return self._speak_tool_data(
                    callbacks, source, epoch, generic_parts,
                    generic_speakable_parts, prefix=deterministic_text)
            if isinstance(followup, dict):
                new_calls = self._result_bearing_calls(
                    followup.get("function_calls"))
                reply = followup.get("reply", "")
            elif isinstance(followup, str):
                new_calls = []
                reply = followup
            else:
                # non-dict/non-str garbage is never spoken verbatim (F5)
                new_calls = []
                reply = FALLBACK_LINE
            queue_message(f"TOOLLOOP: hop {hops_used} follow-up ok "
                          f"(reply {len(str(reply))} chars)")
            if new_calls and hops_used < max_hops:
                pending = new_calls
                continue
            if new_calls:
                # hop limit with still-pending work
                if deterministic_text:
                    return self._speak_tool_data(
                        callbacks, source, epoch, generic_parts,
                        generic_speakable_parts, prefix=deterministic_text)
                return self._timeout(callbacks, parts)
            if not str(reply).strip():
                reply = FALLBACK_LINE
            if deterministic_text:
                reply = f"{deterministic_text}\n{reply}"
            queue_message(f"TOOLLOOP: turn done (source={source}, "
                          f"hops={hops_used}, "
                          f"{time.monotonic() - t0:.1f}s)")
            return self._speak(callbacks, source, epoch, reply)

    # ── helpers ────────────────────────────────────────────────────

    def _result_bearing_calls(self, calls):
        if not calls:
            return []
        out = []
        for call in calls:
            if not isinstance(call, dict):
                continue
            descriptor = get_registry().get(call.get("function", ""))
            if descriptor is not None and descriptor.result_bearing:
                out.append(call)
        return out

    def _run_tools(self, calls, ctx, default_timeout):
        """Run each result-bearing call in its own thread, per-call
        timeout from descriptor.timeout_s; results in call order."""
        results = []
        if not calls:
            return results
        pool = concurrent.futures.ThreadPoolExecutor(
            max_workers=max(1, len(calls)))
        try:
            futures = []
            for call in calls:
                name = call.get("function", "")
                descriptor = get_registry().get(name)
                timeout = (descriptor.timeout_s
                           if descriptor is not None
                           and descriptor.timeout_s is not None
                           else default_timeout)
                submitted = time.monotonic()
                futures.append((name, timeout, submitted, pool.submit(
                    get_registry().dispatch, name,
                    call.get("parameters", {}) or {}, ctx)))
            for name, timeout, submitted, future in futures:
                try:
                    result = future.result(timeout=timeout)
                except concurrent.futures.TimeoutError:
                    result = ToolResult(content="timeout", is_error=True)
                except Exception as exc:  # noqa: BLE001 — by contract
                    result = ToolResult(content=str(exc), is_error=True)
                results.append((name, result,
                                time.monotonic() - submitted))
        finally:
            pool.shutdown(wait=False)
        return results

    def _safe_followup(self, user_text, prior_reply, tool_text, source):
        try:
            return self._followup_fn(user_text, prior_reply, tool_text,
                                     source)
        except Exception as exc:  # noqa: BLE001 — never raise to caller
            queue_message(f"TOOLLOOP: follow-up completion failed: {exc}")
            return None

    @staticmethod
    def _epoch_ok(source, epoch):
        return _current_epoch(source) == epoch

    @staticmethod
    def _cancel(callbacks, source):
        queue_message(
            f"TOOLLOOP: turn cancelled (source={source}) — results "
            f"discarded, not injected into the new turn")
        callbacks.on_state("CANCELLED")
        return None

    @staticmethod
    def _timeout(callbacks, parts):
        queue_message("TOOLLOOP: turn hit its limit — speaking fallback")
        callbacks.on_state("TIMEOUT")
        if parts:
            queue_message(f"TOOLLOOP: raw tool text: "
                          f"{''.join(parts)[:500]}")
        try:
            callbacks.speak(FALLBACK_LINE)
        except Exception as exc:  # noqa: BLE001
            queue_message(f"TOOLLOOP: speak callback failed: {exc}")
        callbacks.on_state("IDLE")
        return None

    @staticmethod
    def _speak(callbacks, source, epoch, reply):
        if _current_epoch(source) != epoch:
            return ToolLoopRunner._cancel(callbacks, source)
        # the follow-up must never speak over reply-0 TTS (review F2)
        _wait_for_reply0(callbacks)
        callbacks.on_state("SPEAK_FOLLOWUP")
        try:
            callbacks.speak(reply)
        except Exception as exc:  # noqa: BLE001
            queue_message(f"TOOLLOOP: speak callback failed: {exc}")
        callbacks.on_state("IDLE")
        return None

    @staticmethod
    def _speakable_entry(name, result):
        """True iff this parts entry may be SPOKEN on the followup-None
        rescue path (G9): the tool is marked speakable, the call did not
        error, and the content is non-empty."""
        descriptor = get_registry().get(name)
        return bool(descriptor is not None
                    and descriptor.speakable
                    and not result.is_error
                    and result.content.strip())

    @staticmethod
    def _speak_tool_data(callbacks, source, epoch, parts, speakable_parts,
                         prefix=""):
        """G9 rescue: the follow-up LLM call failed but the tool data is
        real — speak the trimmed speakable entries instead of discarding
        them. Nothing speakable -> _timeout (FALLBACK_LINE, today's exact
        behavior). Mirrors _speak's contract (epoch re-check + reply-0
        gate, F2) — _timeout has neither, so the data path must not route
        through it. A deterministic prefix is always spoken, even when the
        generic entries are not speakable."""
        data = _trim_speakable(parts, speakable_parts)
        if prefix:
            data = prefix if data is None else f"{prefix}\n{data}"
        if data is None:
            return ToolLoopRunner._timeout(callbacks, parts)
        if _current_epoch(source) != epoch:
            return ToolLoopRunner._cancel(callbacks, source)
        _wait_for_reply0(callbacks)
        callbacks.on_state("TIMEOUT")
        if parts:
            queue_message(f"TOOLLOOP: raw tool text: "
                          f"{''.join(parts)[:500]}")
        queue_message(f"TOOLLOOP: speaking tool data ({len(data)} chars) "
                      f"— follow-up failed")
        try:
            callbacks.speak(data)
        except Exception as exc:  # noqa: BLE001
            queue_message(f"TOOLLOOP: speak callback failed: {exc}")
        callbacks.on_state("IDLE")
        return None


_runner = None


def get_loop_runner(followup_fn=None):
    """Module-level singleton; lazily wired to module_llm's
    followup_completion when no followup_fn is supplied (tests inject
    their own)."""
    global _runner
    if _runner is None:
        if followup_fn is None:
            from modules.module_llm import followup_completion
            followup_fn = followup_completion
        _runner = ToolLoopRunner(followup_fn)
    return _runner
