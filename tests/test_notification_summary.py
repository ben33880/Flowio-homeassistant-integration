import importlib.util
import sys
import types
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import AsyncMock, patch


def load_runtime():
    core = types.ModuleType("homeassistant.core")
    core.HomeAssistant = type("HomeAssistant", (), {})
    exceptions = types.ModuleType("homeassistant.exceptions")
    exceptions.HomeAssistantError = type("HomeAssistantError", (Exception,), {})
    device_registry = types.ModuleType("homeassistant.helpers.device_registry")
    device_registry.DeviceInfo = type("DeviceInfo", (), {})
    helpers = types.ModuleType("homeassistant.helpers")
    util = types.ModuleType("homeassistant.util")
    util.dt = types.ModuleType("homeassistant.util.dt")
    util.slugify = lambda value: value

    package = types.ModuleType("flowio_test")
    package.__path__ = []
    const = types.ModuleType("flowio_test.const")
    for name in (
        "CONF_DIS_SLOT", "CONF_FILTRATION_SLOT", "CONF_IOS_LEVEL",
        "CONF_MOBILE_DEVICES", "CONF_NOTIFY_RECAP", "CONF_PH_SLOT",
        "CONF_PREFIX", "DEFAULT_DIS_SLOT", "DEFAULT_FILTRATION_SLOT",
        "DEFAULT_IOS_LEVEL", "DEFAULT_PH_SLOT", "DOMAIN", "SIGNAL_DOSING",
        "SIGNAL_PUMPS", "SIGNAL_UPDATE",
    ):
        setattr(const, name, name)
    const.THRESHOLDS = []
    health = types.ModuleType("flowio_test.health")
    health.HealthMonitor = type("HealthMonitor", (), {})
    localization = types.ModuleType("flowio_test.localization")
    localization.localize = lambda hass, key, **kwargs: {
        "notifications.summary.water": "Eau",
        "notifications.summary.air": "Air",
        "notifications.summary.pressure": "Pression",
        "notifications.summary.ph_tank": "Cuve pH",
        "notifications.summary.disinfection_tank": "Cuve désinf.",
    }.get(key, key)
    quality = types.ModuleType("flowio_test.quality")
    quality.BAD, quality.GOOD, quality.MEDIUM = "bad", "good", "medium"
    quality.as_float = lambda state: None
    quality.grade = lambda *args: None
    modules = {
        "homeassistant": types.ModuleType("homeassistant"),
        "homeassistant.core": core,
        "homeassistant.exceptions": exceptions,
        "homeassistant.helpers": helpers,
        "homeassistant.helpers.device_registry": device_registry,
        "homeassistant.util": util,
        "homeassistant.util.dt": util.dt,
        "flowio_test": package,
        "flowio_test.const": const,
        "flowio_test.health": health,
        "flowio_test.localization": localization,
        "flowio_test.quality": quality,
    }
    path = Path(__file__).parents[1] / "custom_components/flowio/runtime.py"
    spec = importlib.util.spec_from_file_location("flowio_test.runtime", path)
    module = importlib.util.module_from_spec(spec)
    with patch.dict(sys.modules, modules):
        spec.loader.exec_module(module)
    return module


class NotificationSummaryTests(unittest.TestCase):
    def test_compact_summary_groups_categories_and_separates_tanks(self):
        module = load_runtime()
        runtime = module.FlowioRuntime.__new__(module.FlowioRuntime)
        runtime.hass = types.SimpleNamespace(states={"unused": None})
        runtime.resolve = lambda template: template
        readings = {
            "sensor.{p}_io_ph": "pH 7,80 🔴",
            "sensor.{p}_io_orp": "ORP 761 mV 🟠",
            "sensor.{p}_io_wat_tmp": "Eau 9,3 °C",
            "sensor.{p}_io_air_tmp": "Air 10,5 °C",
            "sensor.{p}_io_psi": "Pression 0,3 PSI",
        }
        tanks = {
            "Cuve pH": "20,0 L (100 %) 🟢",
            "Cuve désinf.": "20,0 L (100 %) 🟢",
        }
        runtime._reading = lambda template, label, *args, **kwargs: readings.get(template)
        runtime._tank = lambda label, *args, **kwargs: f"{label} {tanks[label]}"

        self.assertEqual(
            runtime.context_line(compact=True),
            "\n".join(
                [
                    "🧪 pH 7,80 🔴 · ORP 761 mV 🟠",
                    "🌡️ Eau 9,3 °C · Air 10,5 °C",
                    "📊 Pression 0,3 PSI",
                    "🧴 Cuve pH 20,0 L (100 %) 🟢",
                    "🧴 Cuve désinf. 20,0 L (100 %) 🟢",
                ]
            ),
        )


class LiveNotificationTests(unittest.IsolatedAsyncioTestCase):
    async def test_android_live_messages_expire_without_affecting_ios_or_clear(self):
        module = load_runtime()
        runtime = module.FlowioRuntime.__new__(module.FlowioRuntime)
        android = types.SimpleNamespace(android=True, tv=False)
        ios = types.SimpleNamespace(android=False, tv=False)
        runtime.hass = None
        runtime.conf = {module.CONF_NOTIFY_RECAP: False}
        runtime.prefix = "fio"
        runtime.resolve_targets = lambda: ([android, ios], [])
        runtime._deliver = AsyncMock()

        for update in (False, True):
            with self.subTest(update=update):
                runtime._deliver.reset_mock()
                await runtime.async_send_live(
                    "Filtration",
                    "pump",
                    started=datetime.now(timezone.utc),
                    progress=(50, "En cours"),
                    update=update,
                )
                android_data = runtime._deliver.await_args_list[0].args[3]
                ios_data = runtime._deliver.await_args_list[1].args[3]
                self.assertEqual(android_data["ttl"], 0)
                self.assertEqual(android_data["priority"], "high")
                self.assertNotIn("ttl", ios_data)
                self.assertNotIn("priority", ios_data)

        runtime._deliver.reset_mock()
        await runtime.async_clear_live("pump")
        for call in runtime._deliver.await_args_list:
            self.assertEqual(call.args[2], "clear_notification")
            self.assertEqual(call.args[3], {"tag": "flowio_fio_live_pump"})


if __name__ == "__main__":
    unittest.main()
