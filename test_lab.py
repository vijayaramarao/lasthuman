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

    def test_recovery(self):
        delivered, expired, duplicates = lab.recover(30)
        self.assertEqual(expired, [0])
        self.assertEqual(delivered[5], 30)
        self.assertEqual(duplicates, 1)
        self.assertEqual(lab.recover(0, False)[2], 0)
        self.assertFalse(lab.recover(120)[0])

    def test_expiry_during_retry(self):
        for seconds in range(121):
            delivered, expired, duplicates = lab.recover(seconds)
            self.assertEqual(sorted([*delivered, *expired]), list(range(0,50,5)))
            for sent, received in delivered.items():
                self.assertGreaterEqual(received, max(seconds, sent))
                self.assertLess(received - sent, 30)

    def test_recover_command(self):
        self.assertIn("9/10", lab.command("/lab recover", None))
        for arg in ("-1", "121", "1 2", "²"):
            self.assertIn("Use", lab.command("/lab recover "+arg, None))
