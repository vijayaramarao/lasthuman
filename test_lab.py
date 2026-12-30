import unittest
from unittest.mock import Mock
import lab


class LabTests(unittest.TestCase):
    def test_links(self):
        for mode in lab.ROUTES:
            self.assertEqual(lab.command("/lab "+mode, None), lab.command("/lab "+mode, None))
        slow, _, _ = lab.trial("slow", lambda: "pong")
        self.assertEqual(len(slow), 20)
        self.assertGreaterEqual(min(slow), 4000)
        weak, retries, _ = lab.trial("weak", lambda: "pong")
        self.assertTrue(0 < len(weak) < 20)
        self.assertGreater(retries, 0)

    def test_outage(self):
        ask = Mock()
        self.assertEqual(lab.trial("outage", ask), ([], 40, []))
        ask.assert_not_called()

    def test_relay(self):
        ask = Mock(return_value="💬"*80)
        self.assertEqual(lab.command("/lab ask Hi", ask), "Simulated relay: "+"💬"*39+"…")
        ask.assert_called_once_with("Hi")

    def test_word_limit(self):
        self.assertEqual(lab.compact("a"*160), "a"*160)
        self.assertEqual(lab.compact("a"*150+" wavelengths"), "a"*150+"…")
