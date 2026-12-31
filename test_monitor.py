import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock
import monitor


class Monitor(unittest.TestCase):
    def test_restarts(self):
        with TemporaryDirectory() as d:
            root=Path(d)
            for name in ("aprs","radio",".state"):
                (root/name).mkdir()
            for count in (0,3,3,1,2):
                (root/"aprs/status.json").write_text(json.dumps(dict(count=count,updated=100)))
                (root/"radio/status.json").write_text(json.dumps(dict(packets=count,updated=100,last_rssi=-91)))
                state=monitor.sample(root,101)
            self.assertEqual(state["aprs"]["total"],5)
            self.assertIn("-91 dBm",monitor.summary(root/monitor.HISTORY))
            folder=root/".state"
            (folder/"alert-peer").write_text("01"*16)
            send=Mock(side_effect=[False,True])
            for _ in range(3):
                monitor.notify(state,send,folder)
            self.assertEqual(send.call_count,2)

    def test_stale(self):
        with TemporaryDirectory() as d:
            root=Path(d)
            (root/"aprs").mkdir()
            (root/"aprs/status.json").write_text('{"updated":100,"count":8}')
            self.assertFalse(monitor.sample(root,150))
