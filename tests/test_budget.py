import unittest

from tools.budget import DAC, LIMIT, SAMPLES


class Budget(unittest.TestCase):
    def test_snapshot(self):
        self.assertEqual([s.subtotal(fanout=DAC) for s in SAMPLES], [26870, 28095, 24245, 25919])
        self.assertEqual([s.subtotal() for s in SAMPLES], [20872, 22097, 18247, 19921])

    def test_strict_ceiling(self):
        for sample in SAMPLES:
            for freight in (0, 2034):
                cap = sample.max_kit(freight=freight)
                if cap < 0:
                    self.assertGreaterEqual(sample.subtotal(kit=0, freight=freight), LIMIT)
                    continue
                self.assertEqual(sample.subtotal(kit=cap, freight=freight), LIMIT-1)
                self.assertEqual(sample.subtotal(kit=cap+1, freight=freight), LIMIT)
                self.assertGreater(cap, 10_000)
            with self.assertRaises(ValueError):
                sample.subtotal(fanout=-1)
