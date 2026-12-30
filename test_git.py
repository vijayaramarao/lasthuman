import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from lhgit import handle


class BundleAccess(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.msg = SimpleNamespace(content=b"/git get demo", signature_validated=True, source_hash=b"a")

    def test_permissions(self):
        self.assertIsNone(handle(self.msg, [], self.root))
        self.msg.signature_validated = False
        self.assertIsNone(handle(self.msg, [b"a"], self.root))

    def test_bounds(self):
        target = self.root / "demo.bundle"
        for data in (b"invalid", b"# v2 git bundle\n" + bytes(262144)):
            target.write_bytes(data)
            self.assertFalse(handle(self.msg, [b"a"], self.root)[1])

    def test_link(self):
        private = self.root / "private"
        private.write_bytes(b"# v2 git bundle\n")
        (self.root / "demo.bundle").symlink_to(private)
        self.assertFalse(handle(self.msg, [b"a"], self.root)[1])
