"""Config and options flow for Wikipeek."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_NAME
from homeassistant.core import callback
from homeassistant.helpers import selector

from .const import (
    CONF_ARTICLE,
    CONF_LANGUAGE,
    CONF_MODE,
    CONF_MODES,
    CONF_SCAN_INTERVAL,
    DEFAULT_LANGUAGE,
    DEFAULT_MODES,
    DEFAULT_NAME,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    MAX_SCAN_INTERVAL,
    MIN_SCAN_INTERVAL,
    MODE_ARTICLE,
    MODES,
)


def _modes_selector() -> selector.SelectSelector:
    return selector.SelectSelector(
        selector.SelectSelectorConfig(
            options=MODES,
            translation_key="mode",
            multiple=True,
            mode=selector.SelectSelectorMode.LIST,
        )
    )


def _interval_selector() -> Any:
    return vol.All(
        vol.Coerce(int), vol.Range(min=MIN_SCAN_INTERVAL, max=MAX_SCAN_INTERVAL)
    )


def _current_modes(opts: dict[str, Any]) -> list[str]:
    """Read the enabled modes, migrating from the old single-mode key."""
    modes = opts.get(CONF_MODES)
    if not modes:
        single = opts.get(CONF_MODE)
        modes = [single] if single else list(DEFAULT_MODES)
    return modes


def _validate(user_input: dict[str, Any]) -> dict[str, str]:
    errors: dict[str, str] = {}
    modes = user_input.get(CONF_MODES) or []
    if not modes:
        errors[CONF_MODES] = "mode_required"
    elif MODE_ARTICLE in modes and not (user_input.get(CONF_ARTICLE) or "").strip():
        errors[CONF_ARTICLE] = "article_required"
    return errors


class WikipeekConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Initial configuration."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        errors: dict[str, str] = {}

        if user_input is not None:
            errors = _validate(user_input)
            if not errors:
                return self.async_create_entry(
                    title=user_input[CONF_NAME], data=user_input
                )

        schema = vol.Schema(
            {
                vol.Required(CONF_NAME, default=DEFAULT_NAME): str,
                vol.Required(
                    CONF_MODES, default=list(DEFAULT_MODES)
                ): _modes_selector(),
                vol.Optional(CONF_ARTICLE, default=""): str,
                vol.Required(CONF_LANGUAGE, default=DEFAULT_LANGUAGE): str,
                vol.Required(
                    CONF_SCAN_INTERVAL, default=DEFAULT_SCAN_INTERVAL
                ): _interval_selector(),
            }
        )
        return self.async_show_form(
            step_id="user", data_schema=schema, errors=errors
        )

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> config_entries.OptionsFlow:
        return WikipeekOptionsFlow(config_entry)


class WikipeekOptionsFlow(config_entries.OptionsFlow):
    """Edit modes, article, language and interval after setup."""

    def __init__(self, config_entry: config_entries.ConfigEntry) -> None:
        self._entry = config_entry

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        errors: dict[str, str] = {}
        opts = {**self._entry.data, **self._entry.options}

        if user_input is not None:
            errors = _validate(user_input)
            if not errors:
                return self.async_create_entry(title="", data=user_input)
            opts = {**opts, **user_input}

        schema = vol.Schema(
            {
                vol.Required(
                    CONF_MODES, default=_current_modes(opts)
                ): _modes_selector(),
                vol.Optional(
                    CONF_ARTICLE, default=opts.get(CONF_ARTICLE, "")
                ): str,
                vol.Required(
                    CONF_LANGUAGE, default=opts.get(CONF_LANGUAGE, DEFAULT_LANGUAGE)
                ): str,
                vol.Required(
                    CONF_SCAN_INTERVAL,
                    default=opts.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
                ): _interval_selector(),
            }
        )
        return self.async_show_form(
            step_id="init", data_schema=schema, errors=errors
        )
