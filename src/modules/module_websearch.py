"""
Module: Web Search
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
"""
import requests
import re
import xml.etree.ElementTree as ET
from urllib.parse import quote_plus
from ddgs import DDGS
from modules.module_messageQue import queue_message
from modules.module_config import load_config

_WIND_DIRECTIONS = {
    'N': 'north', 'S': 'south', 'E': 'east', 'W': 'west',
    'NE': 'northeast', 'NW': 'northwest', 'SE': 'southeast', 'SW': 'southwest',
    'NNE': 'north northeast', 'ENE': 'east northeast',
    'NNW': 'north northwest', 'WNW': 'west northwest',
    'SSE': 'south southeast', 'ESE': 'east southeast',
    'SSW': 'south southwest', 'WSW': 'west southwest',
}

_WEATHER_REQUEST_PREFIXES = sorted([
    "what's the weather like", "whats the weather like",
    "what is the weather like", "what;s the weather like",
    "what's the weather", "whats the weather", "what is the weather",
    "what;s the weather",
    "how's the weather", "hows the weather", "how is the weather",
    "how;s the weather",
    "what's the forecast", "whats the forecast", "what is the forecast",
    "what;s the forecast",
    "what's the temperature", "whats the temperature",
    "what is the temperature", "what;s the temperature",
    "how hot is it", "how cold is it", "how warm is it",
    "will it rain", "will it snow", "is it going to rain",
    "is it going to snow", "is it raining", "is it snowing",
    "can you tell me", "could you tell me", "tell me",
    "give me", "show me", "get me", "check",
    "what's", "whats", "what is", "what;s",
    "how's", "hows", "how is", "how;s",
    "what", "how", "is", "it", "be", "like",
    "the weather", "the forecast", "the temperature",
    "weather", "forecast", "temperature", "temp",
    "current", "currently", "right now", "outside", "please",
], key=len, reverse=True)

_WEATHER_TIME_SUFFIXES = [
    "day after tomorrow", "this evening", "this week", "next few days",
    "week ahead", "right now", "tonight", "tomorrow", "today",
]

_WEATHER_FILLER_ONLY = {
    "me", "my location", "my area", "here", "outside", "nearby",
    "around", "the weather", "weather", "forecast", "temperature",
    "temp", "current weather", "right now", "fahrenheit", "celsius",
    "in", "at", "for", "near",
}

_TEMPERATURE_FIELDS = {
    "celsius": {
        "temp": "temp_C",
        "feels": "FeelsLikeC",
        "max": "maxtempC",
        "min": "mintempC",
    },
    "fahrenheit": {
        "temp": "temp_F",
        "feels": "FeelsLikeF",
        "max": "maxtempF",
        "min": "mintempF",
    },
}

_TEMPERATURE_LABELS = {
    "celsius": "Celsius",
    "fahrenheit": "Fahrenheit",
}

_TEMPERATURE_ALIASES = {
    "c": "celsius",
    "celsius": "celsius",
    "f": "fahrenheit",
    "fahrenheit": "fahrenheit",
}

_LOCATION_PREPOSITION_RE = re.compile(
    r'\b(?:in|at|for|near)\s+(.+)$', re.IGNORECASE)

_UNIT_PHRASE_RE = re.compile(
    r"\b(?:in|using|as|for)\s+(?:degrees?\s+)?(?:fahrenheit|celsius|[cf])\b",
    re.IGNORECASE)
_UNIT_WORD_RE = re.compile(
    r"\bdegrees?\s*(?:[cf]|fahrenheit|celsius)\b"
    r"|\bfahrenheit\b|\bcelsius\b"
    r"|,\s*[cf]\b"
    r"|\s+[cf]\b$",
    re.IGNORECASE)

_WEATHER_TRAILING_FILLER = ("please", "thanks", "thank you", "for me")

_NEWS_TOP_STORIES_URL = (
    "https://news.google.com/rss?hl=en-US&gl=US&ceid=US:en")

_NEWS_TOPIC_FEEDS = {
    "world": "https://news.google.com/rss/headlines/section/topic/WORLD"
             "?hl=en-US&gl=US&ceid=US:en",
    "business": "https://news.google.com/rss/headlines/section/topic/BUSINESS"
                "?hl=en-US&gl=US&ceid=US:en",
    "technology": "https://news.google.com/rss/headlines/section/topic/"
                  "TECHNOLOGY?hl=en-US&gl=US&ceid=US:en",
    "science": "https://news.google.com/rss/headlines/section/topic/SCIENCE"
               "?hl=en-US&gl=US&ceid=US:en",
    "sports": "https://news.google.com/rss/headlines/section/topic/SPORTS"
              "?hl=en-US&gl=US&ceid=US:en",
    "health": "https://news.google.com/rss/headlines/section/topic/HEALTH"
              "?hl=en-US&gl=US&ceid=US:en",
    "entertainment": "https://news.google.com/rss/headlines/section/topic/"
                     "ENTERTAINMENT?hl=en-US&gl=US&ceid=US:en",
}

_NEWS_COUNT_WORDS = {
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
    "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
}

_NEWS_FILLER = {
    "a", "an", "the", "for", "of", "on", "in", "about", "me", "my",
    "give", "get", "show", "tell", "can", "you", "please", "what", "whats",
    "what's", "is", "are", "latest", "recent", "current", "breaking",
    "news", "headline", "headlines", "story", "stories", "top",
    "today", "tonight", "now", "right", "us", "u.s.", "u.s", "usa",
    "american", "america", "national", "nation",
    "happening", "day", "days", "week", "weekend",
}

_NEWS_GENERIC_PHRASES = re.compile(
    r"\bunited states(?: of america)?\b", re.IGNORECASE)

_NEWS_MONTH_RE = re.compile(
    r"\b(?:january|february|march|april|may|june|july|august|september|"
    r"october|november|december)\s+\d{1,2}(?:,\s*\d{4})?\b",
    re.IGNORECASE)
_NEWS_YEAR_RE = re.compile(r"\b20\d{2}\b")


def _get_default_location():
    try:
        cfg = load_config()
        name = cfg.get('CHAR', {}).get('location_name', '')
        if name:
            return name
        lat = cfg.get('CHAR', {}).get('latitude', '')
        lon = cfg.get('CHAR', {}).get('longitude', '')
        if lat and lon:
            return f"{lat},{lon}"
    except Exception:
        pass
    return 'Quebec City'


def _expand_wind_direction(abbr):
    return _WIND_DIRECTIONS.get(abbr.upper(), abbr.lower())


def _clean_location_text(text):
    text = (text or "").lower().replace("’", "'")
    text = re.sub(r"[;`]", "", text)
    text = re.sub(r"[^\w,.\-'\s]", " ", text, flags=re.UNICODE)
    return re.sub(r"\s+", " ", text).strip(" ,.-'")


def _strip_leading_weather_request(text):
    changed = True
    while changed and text:
        changed = False
        for prefix in _WEATHER_REQUEST_PREFIXES:
            if text == prefix:
                return ""
            if text.startswith(prefix + " "):
                text = text[len(prefix):].strip()
                changed = True
                break
    return text


def _strip_weather_time_suffix(text):
    for suffix in _WEATHER_TIME_SUFFIXES:
        text = re.sub(
            r"\s+\b" + re.escape(suffix) + r"\b.*$", "", text,
            flags=re.IGNORECASE)
    return text.strip(" ,.-'")


_UNIT_ABBREV_RE = re.compile(r"°\s*([cf])\b", re.IGNORECASE)


def _normalize_unit_abbreviations(text):
    def _replace(match):
        return " fahrenheit " if match.group(1).lower() == "f" else " celsius "
    return _UNIT_ABBREV_RE.sub(_replace, text or "")


def _strip_unit_phrases(text):
    text = _UNIT_PHRASE_RE.sub(" ", text)
    text = _UNIT_WORD_RE.sub(" ", text)
    return re.sub(r"\s+", " ", text).strip(" ,.-'")


def _strip_trailing_request_words(text):
    changed = True
    while changed and text:
        changed = False
        for suffix in _WEATHER_TRAILING_FILLER:
            if text == suffix:
                return ""
            if text.endswith(" " + suffix):
                text = text[:-len(suffix)].strip(" ,.-'")
                changed = True
                break
    return text


def _extract_unit_override(query):
    lower = _normalize_unit_abbreviations(query).lower()
    unit_abbrev = re.search(
        r"\bdegrees?\s*([cf])\b|(?:^|[,\s])([cf])\b", lower)
    if "fahrenheit" in lower or (
            unit_abbrev and (unit_abbrev.group(1) or unit_abbrev.group(2))
            == "f"):
        return "fahrenheit"
    if "celsius" in lower or (
            unit_abbrev and (unit_abbrev.group(1) or unit_abbrev.group(2))
            == "c"):
        return "celsius"
    return None


def _extract_location(query):
    normalized = _normalize_unit_abbreviations(query)
    cleaned = _strip_unit_phrases(_clean_location_text(normalized))
    match = _LOCATION_PREPOSITION_RE.search(cleaned)
    if match:
        candidate = _strip_weather_time_suffix(match.group(1))
    else:
        candidate = _strip_leading_weather_request(cleaned)
        candidate = _strip_weather_time_suffix(candidate)
    candidate = _strip_trailing_request_words(candidate)
    candidate = _strip_unit_phrases(candidate)
    candidate = _strip_trailing_request_words(candidate)
    candidate = re.sub(r"\s+", " ", candidate).strip(" ,.-'")
    lower = candidate.lower()
    if not candidate or lower in _WEATHER_FILLER_ONLY:
        return _get_default_location()
    if lower in _WEATHER_TIME_SUFFIXES:
        return _get_default_location()
    if any(ch.isalnum() for ch in candidate):
        return candidate
    return _get_default_location()


def _get_temperature_unit(query=None):
    override = _extract_unit_override(query)
    if override:
        return override
    try:
        cfg = load_config()
        char = cfg.get('CHAR') or {}
        raw = str(char.get('temperature_unit', 'celsius'))
    except Exception:
        return 'celsius'
    return _TEMPERATURE_ALIASES.get(raw.strip().lower(), 'celsius')


def _temperature_value(block, kind, unit):
    unit = unit if unit in _TEMPERATURE_FIELDS else 'celsius'
    value = block.get(_TEMPERATURE_FIELDS[unit][kind])
    if value not in (None, ''):
        return value
    other = 'fahrenheit' if unit == 'celsius' else 'celsius'
    other_value = block.get(_TEMPERATURE_FIELDS[other][kind])
    if other_value in (None, ''):
        return None
    try:
        number = float(other_value)
    except (TypeError, ValueError):
        return None
    if unit == 'fahrenheit':
        return round(number * 9 / 5 + 32)
    return round((number - 32) * 5 / 9)


def _format_temperature(value, unit):
    if value is None:
        return "an unknown temperature"
    label = _TEMPERATURE_LABELS.get(unit, 'Celsius')
    try:
        number = int(round(float(value)))
    except (TypeError, ValueError):
        return f"{value} degrees {label}"
    return f"{number} degrees {label}"


def _as_int(value):
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return None


def _is_weather_query(query):
    lower = (query or "").lower()
    return any(word in lower for word in (
        "weather", "forecast", "temperature", "how hot", "how cold",
        "how warm", "will it rain", "will it snow", "humidity",
        "wind speed", "raining", "snowing",
    ))


def _parse_news_request(query):
    text = (query or "").lower().replace("’", "'")
    text = _NEWS_GENERIC_PHRASES.sub(" ", text)
    text = _NEWS_MONTH_RE.sub(" ", text)
    text = _NEWS_YEAR_RE.sub(" ", text)

    count = 5
    match = re.search(
        r"\btop\s+(\d{1,2}|" + "|".join(_NEWS_COUNT_WORDS) + r")\b", text)
    if not match:
        match = re.search(
            r"\b(\d{1,2}|" + "|".join(_NEWS_COUNT_WORDS) +
            r")\s+top\b", text)
    if not match:
        match = re.search(
            r"(?<![\w-])(\d{1,2}|" + "|".join(_NEWS_COUNT_WORDS) +
            r")\s+(?:news|headlines?|stories?)\b", text)
    if match:
        raw = match.group(1)
        count = _NEWS_COUNT_WORDS.get(raw, raw)
        try:
            count = int(count)
        except (TypeError, ValueError):
            count = 5
        text = text[:match.start()] + " " + text[match.end():]
    count = max(1, min(10, count))

    text = re.sub(r"[^a-z0-9.\s-]", " ", text)
    tokens = [t for t in re.split(r"\s+", text)
              if t and t not in _NEWS_FILLER]
    topic = " ".join(tokens).strip(" .-")
    if not topic:
        return count, None
    if topic in _NEWS_TOPIC_FEEDS:
        return count, topic
    return count, topic


def _news_url(topic):
    if topic in _NEWS_TOPIC_FEEDS:
        return _NEWS_TOPIC_FEEDS[topic]
    if topic:
        return (
            "https://news.google.com/rss/search?q="
            f"{quote_plus(topic)}&hl=en-US&gl=US&ceid=US:en")
    return _NEWS_TOP_STORIES_URL


def _detect_time_reference(query):
    lower_q = query.lower()
    if 'day after tomorrow' in lower_q:
        return 2, "the day after tomorrow"
    if 'tomorrow' in lower_q:
        return 1, "tomorrow"
    if any(w in lower_q for w in ['tonight', 'this evening']):
        return 0, "tonight"
    if any(w in lower_q for w in ['this week', 'next few days', 'week ahead']):
        return -1, "this week"
    return 0, "right now"


def _format_current_weather(current, today_forecast, location, unit='celsius'):
    unit = unit if unit in _TEMPERATURE_FIELDS else 'celsius'
    descriptions = current.get('weatherDesc') or [{}]
    condition = descriptions[0].get('value', 'unknown conditions')
    temp = _temperature_value(current, 'temp', unit)
    feels_like = _temperature_value(current, 'feels', unit)
    humidity = current.get('humidity')
    wind_speed = current.get('windspeedKmph')
    wind_dir = _expand_wind_direction(current.get('winddir16Point', ''))

    parts = [
        f"Right now in {location} it's {condition.lower()}, "
        f"{_format_temperature(temp, unit)}"
    ]

    temp_i = _as_int(temp)
    feels_i = _as_int(feels_like)
    if (temp_i is not None and feels_i is not None
            and abs(temp_i - feels_i) >= 3):
        parts.append(
            f"but it feels like {_format_temperature(feels_like, unit)}")

    wind_i = _as_int(wind_speed)
    if wind_i is not None and wind_i > 5 and wind_dir:
        parts.append(
            f"Wind is coming from the {wind_dir} at {wind_speed} "
            f"kilometers per hour")

    humidity_i = _as_int(humidity)
    if humidity_i is not None and humidity_i >= 70:
        parts.append(f"Humidity is at {humidity} percent")

    if today_forecast:
        high = _temperature_value(today_forecast, 'max', unit)
        low = _temperature_value(today_forecast, 'min', unit)
        parts.append(
            f"The high today is {_format_temperature(high, unit)} "
            f"and the low is {_format_temperature(low, unit)}")

    return ". ".join(parts) + "."


def _format_day_forecast(day_data, location, time_label, unit='celsius'):
    unit = unit if unit in _TEMPERATURE_FIELDS else 'celsius'
    high = _temperature_value(day_data, 'max', unit)
    low = _temperature_value(day_data, 'min', unit)
    hourly = day_data.get('hourly', [])

    condition = "mixed conditions"
    if hourly:
        mid_idx = min(4, len(hourly) - 1)
        desc = hourly[mid_idx].get('weatherDesc', [{}])
        if desc and desc[0].get('value'):
            condition = desc[0]['value'].lower()

    parts = [
        f"{time_label.capitalize()} in {location} expect {condition} "
        f"with a high of {_format_temperature(high, unit)} "
        f"and a low of {_format_temperature(low, unit)}"
    ]

    if hourly:
        rain_vals = [_as_int(h.get('chanceofrain', 0)) or 0 for h in hourly]
        snow_vals = [_as_int(h.get('chanceofsnow', 0)) or 0 for h in hourly]
        max_snow = max(snow_vals) if snow_vals else 0
        max_rain = max(rain_vals) if rain_vals else 0
        if max_snow >= 40:
            parts.append(f"There's about a {max_snow} percent chance of snow")
        elif max_rain >= 40:
            parts.append(f"There's about a {max_rain} percent chance of rain")

    return ". ".join(parts) + "."


def _format_multiday_forecast(forecasts, location, unit='celsius'):
    unit = unit if unit in _TEMPERATURE_FIELDS else 'celsius'
    day_names = ["Today", "Tomorrow", "The day after"]
    parts = [f"Here's the forecast for {location}"]

    for i, day in enumerate(forecasts[:3]):
        high = _temperature_value(day, 'max', unit)
        low = _temperature_value(day, 'min', unit)
        hourly = day.get('hourly', [])
        condition = "mixed"
        if hourly:
            mid_idx = min(4, len(hourly) - 1)
            desc = hourly[mid_idx].get('weatherDesc', [{}])
            if desc and desc[0].get('value'):
                condition = desc[0]['value'].lower()
        name = day_names[i] if i < len(day_names) else f"Day {i+1}"
        parts.append(
            f"{name}, {condition}, high of "
            f"{_format_temperature(high, unit)} and low of "
            f"{_format_temperature(low, unit)}")

    return ". ".join(parts) + "."


def search_google(query):
    lower = (query or "").lower()

    if _is_weather_query(lower):
        return get_weather(query)

    if any(word in lower for word in
           ['news', 'headline', 'headlines', 'top stories', 'breaking']):
        return get_news(query)

    return web_search(query)


def web_search(query):
    try:
        queue_message(f"Searching web: {query}")
        ddgs = DDGS()
        results = list(ddgs.text(query, max_results=5))

        if not results:
            return f"No results found for '{query}'."

        formatted = []
        for r in results[:3]:
            title = r.get('title', '').strip()
            body = r.get('body', '').strip()
            if body:
                if len(body) > 200:
                    body = body[:197] + "..."
                formatted.append(f"• {title}: {body}")
            elif title:
                formatted.append(f"• {title}")

        if formatted:
            queue_message(f"Found {len(formatted)} results")
            return "\n".join(formatted)

        return f"No results found for '{query}'."

    except Exception as e:
        queue_message(f"Search error: {e}")
        return f"Search failed: {str(e)}"


def get_news(query):
    try:
        count, topic = _parse_news_request(query)
        queue_message(
            f"Getting news for: {topic or 'top stories'} (max {count})")
        response = requests.get(
            _news_url(topic), timeout=10,
            headers={"User-Agent": "Mozilla/5.0"})
        response.raise_for_status()

        root = ET.fromstring(response.content)
        headlines = []
        seen = set()
        for item in root.findall(".//item"):
            title = item.find("title")
            if title is None or not title.text:
                continue
            clean_title = title.text.rsplit(" - ", 1)[0].strip()
            if not clean_title:
                continue
            key = re.sub(r"[^a-z0-9]+", " ", clean_title.lower()).strip()
            if key in seen:
                continue
            seen.add(key)
            headlines.append(clean_title)
            if len(headlines) >= count:
                break

        if headlines:
            queue_message(f"Found {len(headlines)} headlines")
            return "Latest headlines:\n" + "\n".join(
                f"{i + 1}. {h}" for i, h in enumerate(headlines))

        return f"No recent news found about {topic or 'top stories'}."

    except Exception as e:
        queue_message(f"News error: {e}")
        return f"Couldn't get news: {str(e)}"


def get_weather(query):
    location = _extract_location(query)
    location_display = location.title()
    unit = _get_temperature_unit(query)

    try:
        forecast_day, time_label = _detect_time_reference(query)
        queue_message(f"Getting weather for: {location} ({time_label})")

        response = requests.get(
            f"https://wttr.in/{quote_plus(location)}?format=j1", timeout=10)
        response.raise_for_status()
        data = response.json()

        if 'current_condition' not in data or not data['current_condition']:
            return f"Weather data unavailable for {location_display}. The weather service may be temporarily down."

        current = data['current_condition'][0]
        forecasts = data.get('weather', [])

        if forecast_day == 0 and time_label == "right now":
            return _format_current_weather(
                current, forecasts[0] if forecasts else None,
                location_display, unit=unit)

        if 0 <= forecast_day <= 2 and forecast_day < len(forecasts):
            return _format_day_forecast(
                forecasts[forecast_day], location_display, time_label,
                unit=unit)

        if forecast_day == -1 and forecasts:
            return _format_multiday_forecast(
                forecasts, location_display, unit=unit)

        return f"Couldn't get the forecast for {time_label} in {location_display}."

    except Exception as e:
        queue_message(f"Weather error: {e}")
        return f"Couldn't get the weather for {location_display} right now."


def search_google_news(query):
    return get_news(query)


def search_duckduckgo(query):
    return search_google(query)