from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
import rescue


class Rescue(unittest.TestCase):
    def setUp(self):
        self.db = Path(self.enterContext(tempfile.TemporaryDirectory()))/"board"
        self.allowed = {b"a", b"b"}

    def send(self, action, peer=b"a", sent=9999, now=10000, valid=True):
        msg = SimpleNamespace(source_hash=peer, timestamp=sent, signature_validated=valid,
                              content=b"/rescue "+action.encode())
        return rescue.handle(msg, self.allowed, self.db, now)

    def test_delayed(self):
        self.assertIn("NEEDS HELP", self.send("need"))
        self.assertIn("Ignored", self.send("safe", sent=9998))
        self.assertIn("NEEDS HELP", self.send("list", b"b"))
        self.send("clear", sent=10000)
        self.assertIn("Ignored", self.send("safe"))
        self.assertIn("No current", self.send("list"))

    def test_privacy(self):
        self.assertIsNone(self.send("safe", valid=False))
        self.assertIsNone(self.send("list", b"c"))
        self.send("safe")
        self.send("need", b"b")
        self.assertIn("SAFE", self.send("list", b"b"))
        self.allowed.remove(b"a")
        self.assertNotIn("SAFE", self.send("list", b"b"))

    def test_time(self):
        for t in (6400, 10100, float("nan")):
            self.assertIn("Not saved", self.send("safe", sent=t))
        self.send("safe")
        self.assertIn("No current", self.send("list", now=13599))

    def test_clock_correction(self):
        self.assertIn("Not saved", self.send("safe", now=46184))
        self.assertIn("SAFE", self.send("safe"))
        self.assertIn("No current", self.send("list", now=9000))
