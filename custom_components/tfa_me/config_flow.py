"""TFA.me station integration: config_flow.py."""

import logging
from typing import Any, override

import probatio
from tfa_me_ha_local.client import (
    TFAmeClient,
    TFAmeConnectionError,
    TFAmeHTTPError,
    TFAmeJSONError,
    TFAmeTimeoutError,
)
from tfa_me_ha_local.validators import TFAmeValidator

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_HOST
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.service_info.zeroconf import ZeroconfServiceInfo

from .const import DEFAULT_STATION_NAME, DOMAIN, VALID_JSON_MEASUREMENT_KEYS
from .helper import user_input_to_tfa_host

_LOGGER = logging.getLogger(__name__)


STEP_USER_DATA_SCHEMA = probatio.Schema(
    {
        probatio.Required(CONF_HOST, default=""): str,
    }
)


class TFAmeConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle the config flow for TFA.me."""

    VERSION = 1
    MINOR_VERSION = 1

    _discovered_host_or_id: str = ""

    @override
    async def async_step_zeroconf(
        self, discovery_info: ZeroconfServiceInfo
    ) -> ConfigFlowResult:
        """Discover TFA.me stations via Zeroconf."""
        station_id = (discovery_info.properties.get("id") or "").strip().lower()
        formatted_station_id = (
            f"{station_id[:3].upper()}-"
            f"{station_id[3:6].upper()}-"
            f"{station_id[6:].upper()}"
        )

        if len(station_id) != 9 or not TFAmeValidator().is_valid_ip_or_tfa_me(
            formatted_station_id
        ):
            return self.async_abort(reason="invalid_discovery_info")

        await self.async_set_unique_id(station_id)
        self._abort_if_unique_id_configured()

        self.context["title_placeholders"] = {
            "name": f"{DEFAULT_STATION_NAME} {formatted_station_id}",
        }

        self._discovered_host_or_id = f"{discovery_info.host} or {formatted_station_id}"

        return await self.async_step_user()

    @override
    async def async_step_user(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> ConfigFlowResult:
        """Handle the initial step."""
        errors: dict[str, str] = {}

        if user_input is not None:
            address = user_input[CONF_HOST].strip()
            validator = TFAmeValidator()

            if not validator.is_valid_ip_or_tfa_me(address):
                errors[CONF_HOST] = "invalid_ip_host"
            else:
                host = user_input_to_tfa_host(address)
                session = async_get_clientsession(self.hass)
                client = TFAmeClient(
                    host,
                    "sensors",
                    log_level=1,
                    session=session,
                )

                try:
                    json_data = await client.async_get_sensors()
                    _, gateway_id, _, _ = client.parse_and_filter_json(
                        json_data=json_data,
                        valid_keys=VALID_JSON_MEASUREMENT_KEYS,
                    )
                except TFAmeTimeoutError:
                    errors["base"] = "timeout_connect"
                except TFAmeConnectionError:
                    errors["base"] = "cannot_connect"
                except TFAmeHTTPError, TFAmeJSONError:
                    errors["base"] = "invalid_response"
                except Exception:
                    _LOGGER.exception(
                        "Unexpected exception while validating TFA.me host"
                    )
                    errors["base"] = "unknown"
                else:
                    await self.async_set_unique_id(gateway_id)
                    self._abort_if_unique_id_configured()

                    title = f"{DEFAULT_STATION_NAME} '{gateway_id.upper()}'"

                    return self.async_create_entry(
                        title=title,
                        data={CONF_HOST: host},
                    )

        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(
                STEP_USER_DATA_SCHEMA,
                user_input
                if user_input is not None
                else {CONF_HOST: self._discovered_host_or_id},
            ),
            errors=errors,
        )
