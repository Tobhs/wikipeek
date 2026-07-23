"""Constants for the Wikipeek integration."""

from __future__ import annotations

DOMAIN = "wikipeek"
DEFAULT_NAME = "Wikipeek"

# Configuration keys
CONF_LANGUAGE = "language"
CONF_MODE = "mode"  # legacy single-mode key (migrated to CONF_MODES)
CONF_MODES = "modes"
CONF_ARTICLE = "article"
CONF_SCAN_INTERVAL = "scan_interval"

# Modes the user can choose from
MODE_FEATURED = "featured"
MODE_RANDOM = "random"
MODE_ARTICLE = "article"
MODE_ON_THIS_DAY = "on_this_day"
MODES = [MODE_FEATURED, MODE_RANDOM, MODE_ARTICLE, MODE_ON_THIS_DAY]

# Defaults / limits
DEFAULT_MODE = MODE_FEATURED
DEFAULT_MODES = [MODE_FEATURED]
DEFAULT_LANGUAGE = "en"
DEFAULT_SCAN_INTERVAL = 3600  # seconds (1 hour)
MIN_SCAN_INTERVAL = 60
MAX_SCAN_INTERVAL = 86400

# Wikipedia REST API (free, public, no key). Base is per-language.
# <base> = https://<lang>.wikipedia.org/api/rest_v1
REST_BASE = "https://{lang}.wikipedia.org/api/rest_v1"

REQUEST_TIMEOUT = 20  # seconds
USER_AGENT = "home-assistant-wikipeek/1.0 (+https://github.com/Tobhs/wikipeek)"
ATTRIBUTION = "Content from Wikipedia, the free encyclopedia (CC BY-SA 4.0)"

# Length caps for text pulled from the API
MAX_TITLE_LEN = 250  # Home Assistant state is capped at 255 chars
MAX_SUMMARY_LEN = 1500
MAX_DESC_LEN = 200
