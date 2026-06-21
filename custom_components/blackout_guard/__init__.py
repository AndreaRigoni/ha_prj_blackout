"""Blackout Guard integration."""

from __future__ import annotations

import asyncio
import logging
from typing import Any

import voluptuous as vol

from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.helpers import config_validation as cv

from .const import (
    ATTR_COMMAND,
    ATTR_CONNECT_TIMEOUT,
    ATTR_HOST,
    ATTR_KEY_PATH,
    ATTR_PORT,
    ATTR_USER,
    DEFAULT_CONNECT_TIMEOUT,
    DEFAULT_PORT,
    DOMAIN,
    SERVICE_REMOTE_SHUTDOWN,
)

_LOGGER = logging.getLogger(__name__)

SERVICE_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_HOST): cv.string,
        vol.Required(ATTR_USER): cv.string,
        vol.Required(ATTR_COMMAND): cv.string,
        vol.Optional(ATTR_KEY_PATH, default="/config/ssh/id_ed25519"): cv.string,
        vol.Optional(ATTR_PORT, default=DEFAULT_PORT): cv.port,
        vol.Optional(ATTR_CONNECT_TIMEOUT, default=DEFAULT_CONNECT_TIMEOUT): vol.All(
            vol.Coerce(int), vol.Range(min=1, max=120)
        ),
    }
)


async def async_setup(hass: HomeAssistant, config: dict[str, Any]) -> bool:
    """Set up the Blackout Guard integration."""

    async def handle_remote_shutdown(call: ServiceCall) -> None:
        host = call.data[ATTR_HOST]
        user = call.data[ATTR_USER]
        command = call.data[ATTR_COMMAND]
        key_path = call.data[ATTR_KEY_PATH]
        port = call.data[ATTR_PORT]
        connect_timeout = call.data[ATTR_CONNECT_TIMEOUT]

        ssh_command = [
            "ssh",
            "-i",
            key_path,
            "-p",
            str(port),
            "-o",
            "BatchMode=yes",
            "-o",
            f"ConnectTimeout={connect_timeout}",
            f"{user}@{host}",
            command,
        ]

        _LOGGER.info("Executing remote shutdown command for %s@%s", user, host)

        process = await asyncio.create_subprocess_exec(
            *ssh_command,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await process.communicate()

        if process.returncode != 0:
            error_text = stderr.decode().strip() or stdout.decode().strip() or "Unknown SSH error"
            raise RuntimeError(f"SSH command failed for {user}@{host}: {error_text}")

        output = stdout.decode().strip()
        if output:
            _LOGGER.debug("Remote shutdown output for %s@%s: %s", user, host, output)

    hass.services.async_register(
        DOMAIN,
        SERVICE_REMOTE_SHUTDOWN,
        handle_remote_shutdown,
        schema=SERVICE_SCHEMA,
    )

    return True
