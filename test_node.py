import unittest
from unittest.mock import patch
import node
import LXMF
import RNS


class Messages(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.object(RNS.Reticulum, "get_instance")).return_value.is_blackholed.return_value = False
        self.enterContext(patch.object(RNS.Transport, "register_destination"))
        def destination():
            return RNS.Destination(RNS.Identity(), RNS.Destination.IN,
                                   RNS.Destination.SINGLE, "lxmf", "delivery")
        sender, receiver = destination(), destination()
        self.allowed = [sender.hash]
        with patch.object(RNS.Identity, "recall", side_effect=lambda addr, **kw: {
                sender.hash: sender.identity, receiver.hash: receiver.identity}.get(addr)):
            msg = LXMF.LXMessage(receiver, sender, "/ping")
            msg.pack()
            self.msg = LXMF.LXMessage.unpack_from_bytes(msg.packed)

    def test_ping(self):
        self.assertEqual(node.answer(self.msg, self.allowed, None), "Last Human online.")

    def test_denied(self):
        self.assertIsNone(node.answer(self.msg, [], None))
        self.msg.signature_validated = False
        self.assertIsNone(node.answer(self.msg, self.allowed, None))

    @patch("node.generate", return_value="💬"*100)
    def test_bounds(self, generate):
        self.msg.content = b"question"
        self.assertEqual(len(node.answer(self.msg, self.allowed, "test").encode()), 320)
        generate.side_effect = TimeoutError()
        self.assertEqual(node.answer(self.msg, self.allowed, "test"), "Local model unavailable.")
