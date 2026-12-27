import unittest
from itertools import permutations

from tools.fabric import Bridge, board_lanes, schedule, streaming, words
from tools.market import PARTS, cascaded, cooling, ny, quieter


class Market(unittest.TestCase):
    def test_budget(self):
        self.assertEqual(sum(PARTS), 23323)
        self.assertEqual(ny(sum(PARTS)), 25393)
        self.assertEqual(ny(27554), 29999)
        self.assertEqual(ny(27555), 30001)

    def test_thermal_and_noise(self):
        self.assertLess(cooling(.2)[0], 200)
        self.assertGreater(cooling(.25)[0], 200)
        self.assertLess(cooling(.25)[2], 60)
        self.assertGreater(cooling(.25, 50)[2], 60)
        self.assertFalse(quieter(30, 30, 0))
        self.assertFalse(quieter(28, 30, 1))
        self.assertTrue(quieter(27, 30, 1))

    def test_external_count(self):
        self.assertEqual(cascaded(2, 4), 2)
        self.assertEqual(cascaded(4, 2), 6)
        self.assertEqual(cascaded(4, 3), 8)

    def test_atom_mapping(self):
        sku = 0x01d0
        lanes = board_lanes(sku)
        cycle = schedule(lanes)
        for clock in (600_000_000, 675_000_000):
            regs = words(cycle, clock, subsystem=sku)
            self.assertEqual(sorted((x & 255, x >> 8) for x in regs if x != 65536),
                             [(i, i+1) for i in range(8)])
            for offset in range(16):
                self.assertLessEqual(streaming(cycle, [64, 193, 1518, 9216]*100,
                                               clock, offset, subsystem=sku), 2)
        policy = Bridge(dict.fromkeys(range(8), 100), {})
        policy.enabled = True
        for lane in lanes:
            self.assertEqual(len(policy.forward(lane.physical, None, lane.logical, 99)), 7)
        for a, b in permutations(lanes, 2):
            self.assertEqual(policy.forward(a.physical, None, a.logical, b.logical),
                             {b.physical: None})
