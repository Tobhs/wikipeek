"""Data update coordinator for Wikipeek."""

from __future__ import annotations

import asyncio
import logging
import random
from datetime import datetime, timedelta, timezone
from urllib.parse import quote

import aiohttp
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import (
    CONF_ARTICLE,
    CONF_LANGUAGE,
    CONF_MODE,
    CONF_MODES,
    CONF_SCAN_INTERVAL,
    DEFAULT_LANGUAGE,
    DEFAULT_MODES,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    MAX_DESC_LEN,
    MAX_SUMMARY_LEN,
    MAX_TITLE_LEN,
    MODE_ARTICLE,
    MODE_FEATURED,
    MODE_ON_THIS_DAY,
    MODE_RANDOM,
    REQUEST_TIMEOUT,
    REST_BASE,
    USER_AGENT,
)

_LOGGER = logging.getLogger(__name__)


def _clean(value, max_len: int) -> str | None:
    """Trim, strip control characters, and length-cap text from the API."""
    if value is None:
        return None
    text = "".join(ch for ch in str(value) if ch.isprintable()).strip()
    return text[:max_len] if text else None


def _safe_https(url) -> str | None:
    """Only accept absolute https URLs (used for images and article links)."""
    if isinstance(url, str) and url.startswith("https://") and len(url) <= 500:
        return url
    return None


def _safe_lang(value) -> str:
    """Wikipedia language code: letters/digits/hyphen only."""
    text = "".join(
        ch for ch in str(value or "").lower() if ch.isalnum() or ch == "-"
    )
    return text[:12] or DEFAULT_LANGUAGE


class WikipeekCoordinator(DataUpdateCoordinator):
    """Fetch a Wikipedia article/summary for the chosen mode."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.entry = entry
        opts = {**entry.data, **entry.options}
        self.language = _safe_lang(opts.get(CONF_LANGUAGE, DEFAULT_LANGUAGE))
        # Enabled modes (migrate from the old single-mode key). We rotate through
        # them, one per update, so the widget cycles through everything selected.
        modes = opts.get(CONF_MODES)
        if not modes:
            single = opts.get(CONF_MODE)
            modes = [single] if single else list(DEFAULT_MODES)
        self.modes = [m for m in modes if m] or list(DEFAULT_MODES)
        self.article = (opts.get(CONF_ARTICLE) or "").strip()
        interval = int(opts.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL))

        self._session = async_get_clientsession(hass)
        self._base = REST_BASE.format(lang=self.language)
        self._index = 0
        self._current_mode = self.modes[0]

        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=interval),
        )

    async def _get_json(self, url: str) -> dict | list | None:
        headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}
        try:
            async with asyncio.timeout(REQUEST_TIMEOUT):
                resp = await self._session.get(url, headers=headers)
                if resp.status == 404:
                    return None
                if resp.status != 200:
                    raise UpdateFailed(f"{url} returned HTTP {resp.status}")
                return await resp.json(content_type=None)
        except (aiohttp.ClientError, asyncio.TimeoutError) as err:
            raise UpdateFailed(f"Request failed: {err}") from err

    async def _async_update_data(self) -> dict:
        # Rotate to the next enabled mode each update.
        mode = self.modes[self._index % len(self.modes)]
        self._index += 1
        self._current_mode = mode

        if mode == MODE_RANDOM:
            return await self._fetch_random()
        if mode == MODE_ARTICLE:
            return await self._fetch_article()
        if mode == MODE_ON_THIS_DAY:
            return await self._fetch_on_this_day()
        return await self._fetch_featured()

    # --- mode fetchers -------------------------------------------------

    async def _fetch_random(self) -> dict:
        data = await self._get_json(f"{self._base}/page/random/summary")
        result = self._normalize_summary(data)
        if not result:
            raise UpdateFailed("No random article returned")
        return result

    async def _fetch_article(self) -> dict:
        if not self.article:
            raise UpdateFailed("No article title configured")
        title = quote(self.article.replace(" ", "_"), safe="")
        data = await self._get_json(f"{self._base}/page/summary/{title}")
        if data is None:
            raise UpdateFailed(f"Article not found: {self.article}")
        result = self._normalize_summary(data)
        if not result:
            raise UpdateFailed(f"Could not read article: {self.article}")
        return result

    async def _fetch_featured(self) -> dict:
        now = datetime.now(timezone.utc)
        url = f"{self._base}/feed/featured/{now:%Y/%m/%d}"
        data = await self._get_json(url)
        if not isinstance(data, dict):
            raise UpdateFailed("No featured feed returned")
        result = self._normalize_summary(data.get("tfa"))
        if not result:
            raise UpdateFailed("No featured article available today")
        return result

    async def _fetch_on_this_day(self) -> dict:
        now = datetime.now(timezone.utc)
        url = f"{self._base}/feed/onthisday/events/{now:%m/%d}"
        data = await self._get_json(url)
        events = data.get("events") if isinstance(data, dict) else None
        if not events:
            raise UpdateFailed("No 'on this day' events available")
        event = random.choice(events)
        pages = event.get("pages") or []
        page = self._normalize_summary(pages[0] if pages else None) or {}
        year = event.get("year")
        text = _clean(event.get("text"), MAX_SUMMARY_LEN) or ""
        title = f"{year}: {text}" if year else text
        return {
            "mode": self._current_mode,
            "language": self.language,
            "title": _clean(title, MAX_TITLE_LEN),
            "summary": text,
            "description": _clean(f"On this day, {year}", MAX_DESC_LEN)
            if year
            else None,
            "image": page.get("image"),
            "url": page.get("url"),
            "year": year,
        }

    # --- helpers -------------------------------------------------------

    def _normalize_summary(self, summary) -> dict | None:
        """Turn a Wikipedia 'summary' object into our flat structure."""
        if not isinstance(summary, dict):
            return None
        titles = summary.get("titles") if isinstance(summary.get("titles"), dict) else {}
        title = _clean(
            summary.get("title") or titles.get("normalized"), MAX_TITLE_LEN
        )
        if not title:
            return None
        thumb = summary.get("thumbnail")
        image = _safe_https((thumb or {}).get("source")) if isinstance(thumb, dict) else None
        urls = summary.get("content_urls")
        desktop = (urls or {}).get("desktop") if isinstance(urls, dict) else {}
        url = _safe_https((desktop or {}).get("page"))
        return {
            "mode": self._current_mode,
            "language": self.language,
            "title": title,
            "summary": _clean(summary.get("extract"), MAX_SUMMARY_LEN),
            "description": _clean(summary.get("description"), MAX_DESC_LEN),
            "image": image,
            "url": url,
            "year": None,
        }
