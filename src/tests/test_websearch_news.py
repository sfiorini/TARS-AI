"""Voice news feed parsing, routing, failure, and prompt tests."""
import sys
import threading
import types
import unittest
from unittest import mock

_STUBBED_DDGS = False
websearch = None


def setUpModule():
    global _STUBBED_DDGS, websearch
    _STUBBED_DDGS = False
    try:
        import ddgs  # noqa: F401
    except ImportError:
        stub = types.ModuleType("ddgs")

        class _DDGS:
            def text(self, *args, **kwargs):
                raise RuntimeError("ddgs stub: tests must patch search_google")

        stub.DDGS = _DDGS
        sys.modules["ddgs"] = stub
        _STUBBED_DDGS = True

    from modules import module_websearch as _websearch
    websearch = _websearch


def tearDownModule():
    global websearch
    if _STUBBED_DDGS:
        sys.modules.pop("ddgs", None)
    websearch = None


from skills import skill_web_search


def _rss(titles):
    items = "".join(
        f"<item><title>{title}</title></item>" for title in titles)
    return f"<rss><channel>{items}</channel></rss>".encode()


def _response(titles):
    response = mock.MagicMock()
    response.content = _rss(titles)
    response.raise_for_status.return_value = None
    return response


class TestNewsRequestParsing(unittest.TestCase):
    def test_top_five_us_news_is_generic(self):
        count, topic = websearch._parse_news_request(
            "Give me the 5 top US news for today")
        self.assertEqual(count, 5)
        self.assertIsNone(topic)

    def test_model_query_is_generic(self):
        count, topic = websearch._parse_news_request(
            "top 5 US news headlines today December 1 2026")
        self.assertEqual(count, 5)
        self.assertIsNone(topic)

    def test_latest_technology_news_is_a_topic(self):
        count, topic = websearch._parse_news_request(
            "latest technology news today 2026")
        self.assertEqual(count, 5)
        self.assertEqual(topic, "technology")

    def test_news_about_ai_keeps_the_topic(self):
        count, topic = websearch._parse_news_request("news about AI")
        self.assertEqual(count, 5)
        self.assertEqual(topic, "ai")

    def test_generic_united_states_news_is_generic(self):
        count, topic = websearch._parse_news_request(
            "top 5 news in the United States today")
        self.assertEqual(count, 5)
        self.assertIsNone(topic)
        self.assertEqual(
            websearch._parse_news_request("top news in America")[:2],
            (5, None))

    def test_state_topic_is_not_removed_as_a_country_word(self):
        count, topic = websearch._parse_news_request(
            "state department news")
        self.assertEqual(count, 5)
        self.assertEqual(topic, "state department")

    def test_count_words_and_clamping(self):
        self.assertEqual(
            websearch._parse_news_request("top ten world news")[:2],
            (10, "world"))
        self.assertEqual(
            websearch._parse_news_request("top 99 news")[0], 10)
        self.assertEqual(
            websearch._parse_news_request("top 0 news")[0], 1)

    def test_date_is_not_read_as_a_count(self):
        count, topic = websearch._parse_news_request(
            "news December 1 2026")
        self.assertEqual(count, 5)
        self.assertIsNone(topic)

    def test_numeric_topic_is_preserved(self):
        count, topic = websearch._parse_news_request("COVID-19 news")
        self.assertEqual(count, 5)
        self.assertEqual(topic, "covid-19")


class TestNewsFeed(unittest.TestCase):
    def test_generic_top_news_uses_top_stories(self):
        with mock.patch(
                "modules.module_websearch.requests.get",
                return_value=_response(
                    [f"Headline {i}" for i in range(1, 8)])
        ) as get:
            out = websearch.get_news("Give me the 5 top US news for today")

        url = get.call_args[0][0]
        self.assertIn("news.google.com/rss?", url)
        self.assertNotIn("/rss/search", url)
        self.assertEqual(
            len([line for line in out.splitlines() if line[:1].isdigit()]), 5)

    def test_technology_news_uses_topic_feed(self):
        with mock.patch(
                "modules.module_websearch.requests.get",
                return_value=_response(["Chip news"])
        ) as get:
            websearch.get_news("latest technology news today 2026")

        url = get.call_args[0][0]
        self.assertIn("section/topic/TECHNOLOGY", url)

    def test_generic_united_states_news_uses_top_stories(self):
        with mock.patch(
                "modules.module_websearch.requests.get",
                return_value=_response(["A headline"])
        ) as get:
            websearch.get_news(
                "top 5 news in the United States today")

        url = get.call_args[0][0]
        self.assertIn("news.google.com/rss?", url)
        self.assertNotIn("/rss/search", url)

    def test_unknown_topic_uses_search_feed(self):
        with mock.patch(
                "modules.module_websearch.requests.get",
                return_value=_response(["AI news"])
        ) as get:
            websearch.get_news("news about AI")

        url = get.call_args[0][0]
        self.assertIn("/rss/search", url)
        self.assertIn("q=ai", url)

    def test_duplicate_titles_are_dropped(self):
        with mock.patch(
                "modules.module_websearch.requests.get",
                return_value=_response(
                    ["Same story", "Same story!", "Other"])
        ):
            out = websearch.get_news("top news")

        self.assertIn("Same story", out)
        self.assertIn("Other", out)
        self.assertEqual(out.count("Same story"), 1)

    def test_long_titles_are_not_truncated(self):
        long_title = "A very long headline " + ("word " * 40)
        with mock.patch(
                "modules.module_websearch.requests.get",
                return_value=_response([long_title])
        ):
            out = websearch.get_news("top 1 news")

        self.assertIn(long_title.strip(), out)

    def test_source_suffix_is_removed(self):
        with mock.patch(
                "modules.module_websearch.requests.get",
                return_value=_response(["Headline - The Source"])
        ):
            out = websearch.get_news("top news")

        self.assertIn("Headline", out)
        self.assertNotIn("The Source", out)

    def test_fewer_items_than_requested_are_returned(self):
        with mock.patch(
                "modules.module_websearch.requests.get",
                return_value=_response(["Only one", "Only two"])
        ):
            out = websearch.get_news("top 5 news")

        self.assertEqual(
            len([line for line in out.splitlines() if line[:1].isdigit()]), 2)

    def test_empty_feed_is_a_failure(self):
        with mock.patch(
                "modules.module_websearch.requests.get",
                return_value=_response([])
        ):
            out = websearch.get_news("top news")

        self.assertIn("No recent news", out)

    def test_request_error_is_a_failure(self):
        with mock.patch(
                "modules.module_websearch.requests.get",
                side_effect=RuntimeError("boom")
        ):
            out = websearch.get_news("top news")

        self.assertIn("Couldn't get news", out)

    def test_malformed_feed_is_a_failure(self):
        response = mock.MagicMock()
        response.content = b"<not-rss"
        response.raise_for_status.return_value = None
        with mock.patch(
                "modules.module_websearch.requests.get",
                return_value=response):
            out = websearch.get_news("top news")

        self.assertIn("Couldn't get news", out)


class TestNewsRouting(unittest.TestCase):
    def test_news_query_does_not_fall_through_to_web_search(self):
        with mock.patch.object(
                websearch, "get_news",
                return_value="Latest headlines:\n1. A headline") as get_news, \
             mock.patch.object(websearch, "web_search") as web_search:
            out = websearch.search_google(
                "Give me the 5 top US news for today")

        get_news.assert_called_once()
        web_search.assert_not_called()
        self.assertIn("Latest headlines", out)

    def test_news_failure_does_not_fall_through_to_web_search(self):
        with mock.patch.object(
                websearch, "get_news",
                return_value="No recent news found about top stories."), \
             mock.patch.object(websearch, "web_search") as web_search:
            out = websearch.search_google("top news")

        web_search.assert_not_called()
        self.assertIn("No recent news", out)

    def test_temperature_query_routes_to_weather(self):
        with mock.patch.object(
                websearch, "get_weather",
                return_value="weather result") as get_weather, \
             mock.patch.object(websearch, "web_search") as web_search:
            out = websearch.search_google("temperature in Sachse")

        get_weather.assert_called_once()
        web_search.assert_not_called()
        self.assertEqual(out, "weather result")

    def test_successful_news_is_returned_directly_without_truncation(self):
        ctx = {
            "bot_response": {"reply": "Let me check the news."},
            "user_input": "top 10 US news",
        }
        headlines = [
            f"Headline {i} " + ("x" * 120) for i in range(1, 11)]
        results = "Latest headlines:\n" + "\n".join(
            f"{i}. {h}" for i, h in enumerate(headlines, 1))
        with mock.patch(
                "modules.module_websearch.search_google",
                return_value=results), \
             mock.patch.object(
                skill_web_search, "_summarize_search_results") as summarize:
            out = skill_web_search.execute({"query": "top news"}, ctx)

        summarize.assert_not_called()
        self.assertEqual(out, results)
        self.assertIn(headlines[-1], out)
        self.assertTrue(getattr(out, "deterministic_speech", False))

    def test_news_failure_is_not_summarized(self):
        ctx = {
            "bot_response": {"reply": "Let me check the news."},
            "user_input": "Give me the 5 top US news for today",
        }
        with mock.patch(
                "modules.module_websearch.search_google",
                return_value="Couldn't get news: boom"), \
             mock.patch.object(
                skill_web_search, "_summarize_search_results") as summarize:
            out = skill_web_search.execute({"query": "top news"}, ctx)

        summarize.assert_not_called()
        self.assertIn("couldn't get the news", out.lower())
        self.assertTrue(getattr(out, "deterministic_speech", False))

    def test_news_failure_after_both_sources_is_explicit(self):
        ctx = {
            "bot_response": {"reply": "Let me check the news."},
            "user_input": "top 5 news",
        }
        with mock.patch(
                "modules.module_websearch.search_google",
                return_value="Search failed: no network"), \
             mock.patch.object(
                skill_web_search, "_summarize_search_results") as summarize:
            out = skill_web_search.execute({"query": "top news"}, ctx)

        summarize.assert_not_called()
        self.assertIn("couldn't get the news", out.lower())

    def test_news_prompt_requires_headlines(self):
        captured = []
        response = mock.MagicMock()
        response.json.return_value = {
            "choices": [{"message": {
                "content": "Here are the top five headlines."}}]}
        response.raise_for_status.return_value = None

        def _post(url, headers=None, json=None, timeout=None):
            captured.append(json)
            return response

        fake_cfg = {
            "LLM": {
                "api_key": "k",
                "llm_backend": "other",
                "base_url": "https://x",
                "other_model": "m",
                "temperature": 0.7,
            },
            "CHAR": {"character_name": "TARS"},
        }
        long_headline = "Last headline " + ("x" * 200)
        results = "Latest headlines:\n" + "\n".join(
            f"{i}. {long_headline}" for i in range(1, 11))
        fake_llm = types.ModuleType("modules.module_llm")
        fake_llm.character_manager = types.SimpleNamespace(char_name="TARS")
        fake_llm.content_text = lambda content: "ok"
        with mock.patch("requests.post", _post), \
             mock.patch("modules.module_config.load_config",
                        return_value=fake_cfg), \
             mock.patch.dict(sys.modules, {"modules.module_llm": fake_llm}):
            skill_web_search._summarize_search_results(
                results, "top 10 US news")

        prompt = captured[0]["messages"][0]["content"]
        self.assertIn("do not say there is no news", prompt.lower())
        self.assertIn("list that many", prompt.lower())
        self.assertIn(long_headline, prompt)


def _real_web_search_descriptor():
    from modules.module_skills import SkillManager

    manager = SkillManager()
    manager._skills = {"web_search": skill_web_search}
    manager._skill_meta = {"web_search": skill_web_search.SKILL}
    manager._disabled = set()
    return next(manager.iter_descriptors())


class _ToolLoopCase(unittest.TestCase):
    def setUp(self):
        super().setUp()
        from modules.module_toolregistry import ToolRegistry, reset_registry
        import modules.module_toolloop as toolloop

        reset_registry()
        self.addCleanup(reset_registry)
        self.registry = ToolRegistry()
        self.registry.register(_real_web_search_descriptor())
        self._patcher = mock.patch.object(
            toolloop, "get_registry", return_value=self.registry)
        self._patcher.start()
        self.addCleanup(self._patcher.stop)
        self.spoken = []
        self.done = threading.Event()
        self.followup_calls = []

    def _on_state(self, state):
        if state == "IDLE":
            self.done.set()

    def _followup(self, user_input, prior_reply, tool_text, source):
        self.followup_calls.append(tool_text)
        return {"reply": "The model says there is no news."}

    def _run(self, query, calls=None):
        from modules.module_toolloop import ToolLoopRunner, TurnCallbacks

        if calls is None:
            calls = [{"function": "web_search",
                      "parameters": {"query": query}}]
        runner = ToolLoopRunner(self._followup)
        runner.start_turn(
            {"reply": "Let me check.",
             "function_calls": calls,
             "new_memories": []},
            query, "voice",
            TurnCallbacks(speak=self.spoken.append,
                          on_state=self._on_state))
        self.assertTrue(self.done.wait(5.0))


class TestDeterministicSpeechThroughToolLoop(_ToolLoopCase):
    def test_ten_long_rss_titles_reach_speech_in_full(self):
        titles = [
            f"Headline {i} " + ("word " * 40) for i in range(1, 11)]
        with mock.patch(
                "modules.module_websearch.requests.get",
                return_value=_response(titles)):
            self._run("top 10 news")

        self.assertEqual(self.followup_calls, [])
        self.assertEqual(len(self.spoken), 1)
        for title in titles:
            self.assertIn(title.strip(), self.spoken[0])
        self.assertNotIn("The model says there is no news.", self.spoken[0])

    def test_weather_failure_reaches_speech_without_followup(self):
        with mock.patch(
                "modules.module_websearch.requests.get",
                side_effect=RuntimeError("network down")):
            self._run("weather Boston")

        self.assertEqual(self.followup_calls, [])
        self.assertEqual(len(self.spoken), 1)
        self.assertIn("couldn't get the weather", self.spoken[0].lower())

    def test_news_failure_reaches_speech_without_followup(self):
        with mock.patch(
                "modules.module_websearch.requests.get",
                side_effect=RuntimeError("network down")):
            self._run("top 5 news")

        self.assertEqual(self.followup_calls, [])
        self.assertEqual(len(self.spoken), 1)
        self.assertIn("couldn't get the news", self.spoken[0].lower())

    def test_real_skill_mixed_batch_keeps_news_out_of_followup(self):
        from modules.module_toolregistry import ToolDescriptor

        titles = [
            f"Headline {i} " + ("word " * 40) for i in range(1, 11)]
        self.registry.register(ToolDescriptor(
            name="generic", kind="builtin", description="",
            parameters=None, result_bearing=True, timeout_s=5.0,
            execute=lambda params, ctx: "generic data"))

        def _false_followup(user_input, prior_reply, tool_text, source):
            self.followup_calls.append(tool_text)
            return {"reply": "The model says there is no news."}

        from modules.module_toolloop import ToolLoopRunner, TurnCallbacks
        with mock.patch(
                "modules.module_websearch.requests.get",
                return_value=_response(titles)):
            runner = ToolLoopRunner(_false_followup)
            runner.start_turn(
                {"reply": "Let me check.",
                 "function_calls": [
                     {"function": "web_search",
                      "parameters": {"query": "top 10 news"}},
                     {"function": "generic", "parameters": {}}],
                 "new_memories": []},
                "top 10 news", "voice",
                TurnCallbacks(speak=self.spoken.append,
                              on_state=self._on_state))
            self.assertTrue(self.done.wait(5.0))

        self.assertEqual(len(self.followup_calls), 1)
        self.assertNotIn(titles[0].strip(), self.followup_calls[0])
        self.assertIn("generic: generic data", self.followup_calls[0])
        self.assertEqual(len(self.spoken), 1)
        for title in titles:
            self.assertIn(title.strip(), self.spoken[0])
        self.assertIn("The model says there is no news.", self.spoken[0])
