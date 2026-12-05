import logging

from homeassistant.core import callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

_SOURCES = (
    "sensor.{p}_io_wat_tmp",
    "sensor.{p}_io_ph",
    "sensor.{p}_io_orp",
    "switch.{p}_io_flt_pmp",
)


class DeviceLink:
    def __init__(self, rt):
        self._rt = rt
        self._sources = {rt.resolve(source) for source in _SOURCES}
        self._target_id = None
        self._unsubs = []

    def start(self):
        hass = self._rt.hass
        self._unsubs = [
            hass.bus.async_listen(er.EVENT_ENTITY_REGISTRY_UPDATED, self._entity_changed),
            hass.bus.async_listen(dr.EVENT_DEVICE_REGISTRY_UPDATED, self._device_changed),
        ]
        self._update()
        return self.stop

    def stop(self):
        for unsub in self._unsubs:
            unsub()
        self._unsubs.clear()

    @callback
    def _entity_changed(self, event):
        if event.data["entity_id"] in self._sources or event.data.get("old_entity_id") in self._sources:
            self._update()

    @callback
    def _device_changed(self, event):
        device_id = event.data["device_id"]
        if event.data["action"] == "remove" and device_id == self._target_id:
            self._update()
        elif event.data["action"] == "create":
            entities = er.async_get(self._rt.hass)
            if any(
                (entry := entities.async_get(entity_id)) is not None
                and entry.platform == "mqtt"
                and entry.device_id == device_id
                for entity_id in self._sources
            ):
                self._update()

    @callback
    def _update(self):
        rt = self._rt
        entities = er.async_get(rt.hass)
        devices = dr.async_get(rt.hass)
        target_ids = {
            entry.device_id
            for entity_id in self._sources
            if (entry := entities.async_get(entity_id)) is not None
            and entry.platform == "mqtt"
            and entry.device_id
            and devices.async_get(entry.device_id) is not None
        }
        if len(target_ids) > 1:
            _LOGGER.warning("Plusieurs appareils MQTT correspondent au préfixe %s ; lien non créé", rt.prefix)
        self._target_id = next(iter(target_ids)) if len(target_ids) == 1 else None
        url = f"homeassistant://config/devices/device/{self._target_id}" if self._target_id else None
        for device in dr.async_entries_for_config_entry(devices, rt.entry.entry_id):
            if (DOMAIN, rt.prefix) in device.identifiers and device.configuration_url != url:
                devices.async_update_device(device.id, configuration_url=url)
