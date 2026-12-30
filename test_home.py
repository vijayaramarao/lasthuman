import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
import home
import node


class HomeTests(unittest.TestCase):
    def test_sensors(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self.assertIn("CPU: unknown", home.summary("/home", root))
            for name, value in {
                "sys/class/thermal/thermal_zone1/type":"x86_pkg_temp",
                "sys/class/thermal/thermal_zone1/temp":"53000",
                "proc/meminfo":"MemAvailable: 2097152 kB",
                "sys/class/power_supply/AC/online":"0",
                "sys/class/power_supply/BAT0/capacity":"84",
                "proc/net/arp":"header\nprivate x 0x2 hidden * eth0\nother x 0x0 hidden * eth0"
            }.items():
                target = root/name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(value)
            self.assertIn("53.0 C. RAM available: 2.0 GiB", home.summary("/home", root))
            self.assertIn("offline. Battery: 84%", home.summary("/home power", root))
            network = home.summary("/home network", root)
            self.assertIn("neighbours: 1", network)
            self.assertNotIn("private", network)

    def test_access(self):
        msg = SimpleNamespace(source_hash=b"x", signature_validated=True, content=b"/home reboot")
        self.assertIsNone(node.answer(msg, [], None))
        self.assertIn("Read only", node.answer(msg, [b"x"], None))
        msg.signature_validated = False
        self.assertIsNone(node.answer(msg, [b"x"], None))
