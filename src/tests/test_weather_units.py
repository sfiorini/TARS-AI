"""Voice weather unit, location, failure, and TTS tests."""
import configparser
import os
import shutil
import sys
import tempfile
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
                raise RuntimeError(
                    "ddgs stub: tests must patch "
                    "modules.module_websearch.search_google"
                )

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


def _current(**overrides):
    data = {
        "weatherDesc": [{"value": "Patchy rain nearby"}],
        "temp_C": "20",
        "FeelsLikeC": "16",
        "temp_F": "68",
        "FeelsLikeF": "61",
        "humidity": "80",
        "windspeedKmph": "12",
        "winddir16Point": "NNE",
    }
    data.update(overrides)
    return data


def _day(**overrides):
    data = {
        "maxtempC": "20",
        "mintempC": "14",
        "maxtempF": "68",
        "mintempF": "57",
        "hourly": [
            {
                "weatherDesc": [{"value": "Patchy rain nearby"}],
                "chanceofrain": "60",
                "chanceofsnow": "0",
            }
            for _ in range(5)
        ],
    }
    data.update(overrides)
    return data


class TestTemperatureUnitResolution(unittest.TestCase):
    def _unit(self, value=None, missing=False):
        char = {}
        if not missing:
            char["temperature_unit"] = value
        with mock.patch.object(
                websearch, "load_config", return_value={"CHAR": char}):
            return websearch._get_temperature_unit()

    def test_default_is_celsius_when_key_absent(self):
        self.assertEqual(self._unit(missing=True), "celsius")

    def test_fahrenheit_is_read_case_insensitively(self):
        self.assertEqual(self._unit(" Fahrenheit "), "fahrenheit")

    def test_c_and_f_aliases(self):
        self.assertEqual(self._unit("C"), "celsius")
        self.assertEqual(self._unit("f"), "fahrenheit")

    def test_unknown_value_falls_back_to_celsius(self):
        self.assertEqual(self._unit("kelvin"), "celsius")

    def test_load_config_failure_falls_back_to_celsius(self):
        with mock.patch.object(
                websearch, "load_config",
                side_effect=RuntimeError("boom")):
            self.assertEqual(websearch._get_temperature_unit(), "celsius")

    def test_query_unit_override(self):
        with mock.patch.object(
                websearch, "load_config",
                return_value={"CHAR": {"temperature_unit": "celsius"}}):
            self.assertEqual(
                websearch._get_temperature_unit(
                    "what's the weather in Fahrenheit"), "fahrenheit")
            self.assertEqual(
                websearch._get_temperature_unit(
                    "what's the weather in °F in Boston"), "fahrenheit")
            self.assertEqual(
                websearch._get_temperature_unit(
                    "what's the weather in Boston in °C"), "celsius")
            self.assertEqual(
                websearch._get_temperature_unit(
                    "what's the weather in Boston, F"), "fahrenheit")
            self.assertEqual(
                websearch._get_temperature_unit(
                    "what's the weather in Boston, C"), "celsius")
            self.assertEqual(
                websearch._get_temperature_unit(
                    "what's the weather in Boston degrees °F"),
                "fahrenheit")

    def test_dc_abbreviation_is_not_a_unit_override(self):
        with mock.patch.object(
                websearch, "load_config",
                return_value={"CHAR": {"temperature_unit": "fahrenheit"}}):
            self.assertEqual(
                websearch._get_temperature_unit(
                    "what's the weather in Washington, D.C."),
                "fahrenheit")

    def test_legacy_config_without_key_defaults_to_celsius(self):
        from modules import module_config

        template = os.path.abspath(os.path.join(
            os.path.dirname(__file__), "..", "config.ini.template"))
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "config.ini")
            shutil.copyfile(template, path)
            parser = configparser.ConfigParser()
            parser.read(path)
            parser.remove_option("CHAR", "temperature_unit")
            with open(path, "w", encoding="utf-8") as fh:
                parser.write(fh)

            old_path = os.environ.get("TARS_CONFIG_PATH")
            os.environ["TARS_CONFIG_PATH"] = path
            module_config._config_cache = None
            try:
                cfg = module_config.load_config()
                self.assertEqual(
                    cfg["CHAR"]["temperature_unit"], "celsius")
                self.assertEqual(websearch._get_temperature_unit(), "celsius")
            finally:
                module_config._config_cache = None
                if old_path is None:
                    os.environ.pop("TARS_CONFIG_PATH", None)
                else:
                    os.environ["TARS_CONFIG_PATH"] = old_path


class TestWeatherFormatters(unittest.TestCase):
    def test_current_celsius_names_every_temperature(self):
        out = websearch._format_current_weather(
            _current(), _day(), "Sachse", unit="celsius")
        self.assertIn("20 degrees Celsius", out)
        self.assertIn("16 degrees Celsius", out)
        self.assertIn("high today is 20 degrees Celsius", out)
        self.assertIn("low is 14 degrees Celsius", out)
        self.assertNotIn("Fahrenheit", out)

    def test_current_fahrenheit_names_every_temperature(self):
        out = websearch._format_current_weather(
            _current(), _day(), "Sachse", unit="fahrenheit")
        self.assertIn("68 degrees Fahrenheit", out)
        self.assertIn("61 degrees Fahrenheit", out)
        self.assertIn("high today is 68 degrees Fahrenheit", out)
        self.assertIn("low is 57 degrees Fahrenheit", out)
        self.assertNotIn("Celsius", out)

    def test_fahrenheit_falls_back_to_celsius_fields(self):
        current = _current(temp_F=None, FeelsLikeF=None)
        today = _day(maxtempF=None, mintempF=None)
        out = websearch._format_current_weather(
            current, today, "Sachse", unit="fahrenheit")
        self.assertIn("68 degrees Fahrenheit", out)
        self.assertIn("61 degrees Fahrenheit", out)
        self.assertIn("high today is 68 degrees Fahrenheit", out)
        self.assertIn("low is 57 degrees Fahrenheit", out)

    def test_day_forecast_names_unit_celsius(self):
        out = websearch._format_day_forecast(
            _day(), "Sachse", "tomorrow", unit="celsius")
        self.assertIn("high of 20 degrees Celsius", out)
        self.assertIn("low of 14 degrees Celsius", out)

    def test_day_forecast_names_unit_fahrenheit(self):
        out = websearch._format_day_forecast(
            _day(), "Sachse", "tomorrow", unit="fahrenheit")
        self.assertIn("high of 68 degrees Fahrenheit", out)
        self.assertIn("low of 57 degrees Fahrenheit", out)

    def test_multiday_forecast_names_unit(self):
        forecasts = [
            _day(),
            _day(maxtempC="18", mintempC="12",
                 maxtempF="64", mintempF="54"),
        ]
        out = websearch._format_multiday_forecast(
            forecasts, "Sachse", unit="fahrenheit")
        self.assertIn("high of 68 degrees Fahrenheit", out)
        self.assertIn("low of 57 degrees Fahrenheit", out)
        self.assertIn("high of 64 degrees Fahrenheit", out)
        self.assertIn("low of 54 degrees Fahrenheit", out)

    def test_formatters_default_to_celsius(self):
        out = websearch._format_current_weather(
            _current(), _day(), "Sachse")
        self.assertIn("degrees Celsius", out)


class TestLocationExtraction(unittest.TestCase):
    def _extract(self, query, location_name="Cheyenne Mountain, Colorado"):
        cfg = {"CHAR": {"location_name": location_name}}
        with mock.patch.object(websearch, "load_config", return_value=cfg):
            return websearch._extract_location(query)

    def test_typo_and_filler_are_stripped(self):
        self.assertEqual(
            self._extract("WHat;s the weather like in Sachse tx tomorrow"),
            "sachse tx")

    def test_punctuation_and_comma_are_preserved(self):
        self.assertEqual(
            self._extract("what's the weather in Sachse, TX?"),
            "sachse, tx")

    def test_time_phrase_is_stripped(self):
        self.assertEqual(
            self._extract("what is the weather in New York this week"),
            "new york")

    def test_period_in_place_name_is_preserved(self):
        self.assertEqual(
            self._extract("weather in St. Louis"), "st. louis")

    def test_no_location_falls_back_to_config(self):
        self.assertEqual(
            self._extract("what's the weather"),
            "Cheyenne Mountain, Colorado")

    def test_filler_only_query_falls_back_to_config(self):
        self.assertEqual(
            self._extract("what's the weather like outside right now"),
            "Cheyenne Mountain, Colorado")

    def test_preposition_inside_place_name_is_not_split(self):
        self.assertEqual(
            self._extract("weather in Inverness"), "inverness")

    def test_near_me_falls_back_to_config(self):
        self.assertEqual(
            self._extract("how's the weather near me"),
            "Cheyenne Mountain, Colorado")

    def test_leading_article_in_place_name_is_preserved(self):
        self.assertEqual(
            self._extract("weather in The Hague"), "the hague")

    def test_place_names_with_filler_words_are_preserved(self):
        self.assertEqual(
            self._extract("weather in Tell City"), "tell city")
        self.assertEqual(
            self._extract("weather in Truth or Consequences"),
            "truth or consequences")
        self.assertEqual(
            self._extract("weather in Isle of Man"), "isle of man")

    def test_temperature_query_routes_to_weather(self):
        self.assertTrue(websearch._is_weather_query(
            "what's the temperature in Sachse"))

    def test_unit_word_is_not_a_location(self):
        self.assertEqual(
            self._extract("what's the weather in Fahrenheit"),
            "Cheyenne Mountain, Colorado")

    def test_unit_override_is_not_part_of_location(self):
        self.assertEqual(
            self._extract("weather in Sachse in Fahrenheit"), "sachse")
        self.assertEqual(
            self._extract("weather in Sachse, Fahrenheit"), "sachse")
        self.assertEqual(
            self._extract("weather in Fahrenheit in Boston"), "boston")
        self.assertEqual(
            self._extract("weather in Fahrenheit, Boston"), "boston")
        self.assertEqual(
            self._extract("weather in °F in Boston"), "boston")
        self.assertEqual(
            self._extract("weather in Boston in °F"), "boston")
        self.assertEqual(
            self._extract("weather in °C in Boston"), "boston")
        self.assertEqual(
            self._extract("weather in Washington, D.C. in °F"),
            "washington, d.c")
        self.assertEqual(
            self._extract("weather in °F in Washington, D.C."),
            "washington, d.c")
        self.assertEqual(
            self._extract("weather for °F in Boston"), "boston")
        self.assertEqual(
            self._extract("weather in Boston, F"), "boston")
        self.assertEqual(
            self._extract("weather in Boston, C"), "boston")
        self.assertEqual(
            self._extract("weather in Boston degrees °F"), "boston")
        self.assertEqual(
            self._extract("weather in Boston F please"), "boston")
        self.assertEqual(
            self._extract("weather in Boston C please"), "boston")

    def test_polite_suffix_is_not_part_of_location(self):
        self.assertEqual(
            self._extract("weather in Boston please"), "boston")
        self.assertEqual(
            self._extract("weather in Boston, please"), "boston")
        self.assertEqual(
            self._extract("weather in Boston thanks"), "boston")

    def test_get_weather_url_excludes_unit_and_polite_words(self):
        response = mock.MagicMock()
        response.json.return_value = {
            "current_condition": [_current()],
            "weather": [_day()],
        }
        response.raise_for_status.return_value = None
        cfg = {"CHAR": {
            "location_name": "Cheyenne Mountain, Colorado",
            "temperature_unit": "celsius",
        }}
        with mock.patch.object(websearch, "load_config", return_value=cfg), \
             mock.patch.object(
                 websearch.requests, "get", return_value=response) as get:
            out = websearch.get_weather(
                "weather in Sachse in Fahrenheit please")

        url = get.call_args[0][0]
        self.assertIn("wttr.in/sachse?", url)
        self.assertNotIn("fahrenheit", url)
        self.assertNotIn("please", url)
        self.assertIn("68 degrees Fahrenheit", out)


class TestWeatherFailurePath(unittest.TestCase):
    def test_weather_failure_markers_are_failures(self):
        for text in (
            "Couldn't get the weather for Sachse right now.",
            "Couldn't get the forecast for tomorrow in Sachse.",
            "Weather data unavailable for Sachse. The weather service may be temporarily down.",
        ):
            with self.subTest(text=text):
                self.assertTrue(skill_web_search._is_failure_result(text))

    def test_success_is_not_a_failure(self):
        self.assertFalse(skill_web_search._is_failure_result(
            "Right now in Sachse it's patchy rain nearby, "
            "20 degrees Celsius."))

    def test_weather_failure_is_not_summarized(self):
        ctx = {
            "bot_response": {"reply": "Let me check the weather."},
            "user_input": "what's the weather in Sachse",
        }
        with mock.patch(
                "modules.module_websearch.search_google",
                return_value="Couldn't get the weather for Sachse right now."
        ), mock.patch.object(
                skill_web_search, "_summarize_search_results") as summarize:
            out = skill_web_search.execute({"query": "weather Sachse"}, ctx)

        summarize.assert_not_called()
        self.assertIn("couldn't get the weather", out.lower())
        self.assertTrue(getattr(out, "deterministic_speech", False))

    def test_weather_unavailable_is_not_summarized(self):
        ctx = {
            "bot_response": {"reply": "Let me check the weather."},
            "user_input": "what's the weather in Sachse",
        }
        with mock.patch(
                "modules.module_websearch.search_google",
                return_value=(
                    "Weather data unavailable for Sachse. "
                    "The weather service may be temporarily down.")
        ), mock.patch.object(
                skill_web_search, "_summarize_search_results") as summarize:
            out = skill_web_search.execute({"query": "weather Sachse"}, ctx)

        summarize.assert_not_called()
        self.assertIn("couldn't get the weather", out.lower())

    def test_temperature_failure_is_reported_as_weather(self):
        ctx = {
            "bot_response": {"reply": "Let me check."},
            "user_input": "what's the temperature in Sachse",
        }
        with mock.patch(
                "modules.module_websearch.search_google",
                return_value="Couldn't get the weather for Sachse right now."
        ), mock.patch.object(
                skill_web_search, "_summarize_search_results") as summarize:
            out = skill_web_search.execute(
                {"query": "temperature in Sachse"}, ctx)

        summarize.assert_not_called()
        self.assertIn("couldn't get the weather", out.lower())

    def test_successful_weather_is_returned_directly(self):
        ctx = {
            "bot_response": {"reply": "Let me check the weather."},
            "user_input": "what's the weather in Sachse",
        }
        results = (
            "Right now in Sachse it's patchy rain nearby, "
            "68 degrees Fahrenheit.")
        with mock.patch(
                "modules.module_websearch.search_google",
                return_value=results
        ), mock.patch.object(
                skill_web_search, "_summarize_search_results") as summarize:
            out = skill_web_search.execute({"query": "weather Sachse"}, ctx)

        summarize.assert_not_called()
        self.assertEqual(out, results)
        self.assertTrue(getattr(out, "deterministic_speech", False))


class TestSummaryPrompt(unittest.TestCase):
    def _prompt(self, search_results, user_question):
        captured = []
        response = mock.MagicMock()
        response.json.return_value = {
            "choices": [{"message": {
                "content": "It is 68 degrees Fahrenheit."}}]}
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
        fake_llm = types.ModuleType("modules.module_llm")
        fake_llm.character_manager = types.SimpleNamespace(char_name="TARS")
        fake_llm.content_text = lambda content: "ok"
        with mock.patch("requests.post", _post), \
             mock.patch("modules.module_config.load_config",
                        return_value=fake_cfg), \
             mock.patch.dict(sys.modules, {"modules.module_llm": fake_llm}):
            skill_web_search._summarize_search_results(
                search_results, user_question)
        return captured[0]["messages"][0]["content"]

    def test_weather_prompt_requires_explicit_units(self):
        prompt = self._prompt(
            "68 degrees Fahrenheit", "weather in Sachse")
        self.assertIn("degrees Fahrenheit", prompt)
        self.assertIn("never give a bare", prompt)
        self.assertIn("never invent a forecast", prompt)

    def test_news_prompt_requires_headlines(self):
        prompt = self._prompt(
            "Latest headlines:\n1. A\n2. B", "top 5 US news")
        self.assertIn("do not say there is no news", prompt.lower())
        self.assertIn("list that many", prompt.lower())


class TestTtsUnits(unittest.TestCase):
    def test_degree_symbols_keep_their_unit(self):
        from modules import module_llm
        self.assertIn(
            "degrees Fahrenheit", module_llm._sanitize_for_tts("66°F"))
        self.assertIn(
            "degrees Celsius", module_llm._sanitize_for_tts("19°C"))
        self.assertIn(
            "degrees", module_llm._sanitize_for_tts("20°"))
