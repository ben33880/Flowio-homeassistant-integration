import importlib.util
import sys
import types
import unittest
from pathlib import Path
from unittest.mock import patch


def load_device_link():
    core = types.ModuleType("homeassistant.core")
    core.callback = lambda func: func
    devices = types.ModuleType("homeassistant.helpers.device_registry")
    entities = types.ModuleType("homeassistant.helpers.entity_registry")
    devices.EVENT_DEVICE_REGISTRY_UPDATED = "device_registry_updated"
    entities.EVENT_ENTITY_REGISTRY_UPDATED = "entity_registry_updated"
    devices.async_get = lambda hass: hass.devices
    entities.async_get = lambda hass: hass.entities
    devices.async_entries_for_config_entry = lambda registry, entry_id: [
        device for device in registry.items.values() if device.config_entry_id == entry_id
    ]
    modules = {
        "homeassistant": types.ModuleType("homeassistant"),
        "homeassistant.core": core,
        "homeassistant.helpers": types.ModuleType("homeassistant.helpers"),
        "homeassistant.helpers.device_registry": devices,
        "homeassistant.helpers.entity_registry": entities,
        "flowio_test": types.ModuleType("flowio_test"),
        "flowio_test.const": types.ModuleType("flowio_test.const"),
    }
    modules["flowio_test"].__path__ = []
    modules["flowio_test.const"].DOMAIN = "flowio"
    path = Path(__file__).parents[1] / "custom_components/flowio/device_link.py"
    spec = importlib.util.spec_from_file_location("flowio_test.device_link", path)
    module = importlib.util.module_from_spec(spec)
    with patch.dict(sys.modules, modules):
        spec.loader.exec_module(module)
    return module


class FakeBus:
    def __init__(self):
        self.listeners = {}

    def async_listen(self, event_type, callback):
        self.listeners[event_type] = callback
        return lambda: self.listeners.pop(event_type)

    def fire(self, event_type, **data):
        self.listeners[event_type](types.SimpleNamespace(data=data))


class FakeRegistry:
    def __init__(self, items):
        self.items = items

    def async_get(self, key):
        return self.items.get(key)

    def async_update_device(self, device_id, *, configuration_url):
        self.items[device_id].configuration_url = configuration_url


class DeviceLinkTests(unittest.TestCase):
    def setUp(self):
        self.module = load_device_link()
        self.own = types.SimpleNamespace(
            id="flowio-device", config_entry_id="entry", identifiers={("flowio", "fio")},
            configuration_url=None,
        )
        self.mqtt = types.SimpleNamespace(id="mqtt-device", config_entry_id="mqtt", identifiers=set())
        self.bus = FakeBus()
        self.devices = FakeRegistry({self.own.id: self.own, self.mqtt.id: self.mqtt})
        self.entities = FakeRegistry({})
        hass = types.SimpleNamespace(bus=self.bus, devices=self.devices, entities=self.entities)
        rt = types.SimpleNamespace(
            hass=hass, entry=types.SimpleNamespace(entry_id="entry"), prefix="fio",
            resolve=lambda template: template.format(p="fio"),
        )
        self.link = self.module.DeviceLink(rt)

    def add_source(self, entity_id="sensor.fio_io_wat_tmp", device_id="mqtt-device", platform="mqtt"):
        self.entities.items[entity_id] = types.SimpleNamespace(device_id=device_id, platform=platform)
        self.bus.fire("entity_registry_updated", action="create", entity_id=entity_id)

    def test_existing_source_and_cleanup(self):
        self.mqtt.configuration_url = "http://controller.local"
        self.entities.items["sensor.fio_io_wat_tmp"] = types.SimpleNamespace(
            device_id="mqtt-device", platform="mqtt"
        )
        stop = self.link.start()
        self.assertEqual(self.own.configuration_url, "homeassistant://config/devices/device/mqtt-device")
        self.assertEqual(self.mqtt.configuration_url, "http://controller.local")
        stop()
        self.assertEqual(self.bus.listeners, {})

    def test_late_discovery_removal_and_replacement(self):
        self.link.start()
        self.assertIsNone(self.own.configuration_url)
        self.add_source()
        self.assertEqual(self.own.configuration_url, "homeassistant://config/devices/device/mqtt-device")
        del self.devices.items["mqtt-device"]
        self.bus.fire("device_registry_updated", action="remove", device_id="mqtt-device")
        self.assertIsNone(self.own.configuration_url)
        self.devices.items["new-device"] = types.SimpleNamespace(
            id="new-device", config_entry_id="mqtt", identifiers=set()
        )
        self.entities.items["sensor.fio_io_wat_tmp"].device_id = "new-device"
        self.bus.fire("entity_registry_updated", action="update", entity_id="sensor.fio_io_wat_tmp")
        self.assertEqual(self.own.configuration_url, "homeassistant://config/devices/device/new-device")

    def test_non_mqtt_and_ambiguous_sources(self):
        self.link.start()
        self.add_source(platform="template")
        self.assertIsNone(self.own.configuration_url)
        self.add_source("sensor.fio_io_ph")
        self.assertEqual(self.own.configuration_url, "homeassistant://config/devices/device/mqtt-device")
        self.devices.items["other-device"] = types.SimpleNamespace(
            id="other-device", config_entry_id="mqtt", identifiers=set()
        )
        with self.assertLogs("flowio_test.device_link", level="WARNING"):
            self.add_source("sensor.fio_io_orp", "other-device")
        self.assertIsNone(self.own.configuration_url)

    def test_device_registered_after_entity(self):
        del self.devices.items["mqtt-device"]
        self.link.start()
        self.add_source()
        self.assertIsNone(self.own.configuration_url)
        self.devices.items["mqtt-device"] = self.mqtt
        self.bus.fire("device_registry_updated", action="create", device_id="mqtt-device")
        self.assertEqual(self.own.configuration_url, "homeassistant://config/devices/device/mqtt-device")

    def test_renamed_source_is_removed(self):
        self.link.start()
        self.add_source()
        self.entities.items["sensor.renamed"] = self.entities.items.pop("sensor.fio_io_wat_tmp")
        self.bus.fire(
            "entity_registry_updated", action="update",
            entity_id="sensor.renamed", old_entity_id="sensor.fio_io_wat_tmp",
        )
        self.assertIsNone(self.own.configuration_url)


if __name__ == "__main__":
    unittest.main()
