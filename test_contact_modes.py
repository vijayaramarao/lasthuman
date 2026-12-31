import unittest
from contact_modes import Reachability, choices


class ContactTests(unittest.TestCase):
    def test_unpaired(self):
        self.assertEqual(choices(Reachability(lxmf=True)), ("verify contact",))

    def test_no_peer_path(self):
        self.assertEqual(choices(Reachability(paired=True)), ("save draft",))

    def test_media_needs_signalling(self):
        peer = Reachability(paired=True, video=True, audio=True, lxmf=True)
        self.assertEqual(choices(peer), ("message",))

    def test_voice_only(self):
        peer = Reachability(paired=True, signalling=True, audio=True)
        self.assertEqual(choices(peer), ("voice call", "push to talk"))

    def test_video(self):
        peer = Reachability(paired=True, signalling=True, audio=True, video=True)
        self.assertEqual(choices(peer)[0], "video call")

    def test_attachment_limit(self):
        peer = Reachability(paired=True, lxmf=True, file_budget=128)
        self.assertIn("send attachment", choices(peer, attachment_bytes=128))
        self.assertEqual(choices(peer, attachment_bytes=129), ("message",))
