import itertools
import unittest
from dataclasses import replace

from tools.fabric import Bridge, CLOCK, CYCLE, LANES, PORTS, RATE, backlog, page_zero_control, words


class Schedule(unittest.TestCase):
    def test_register_layout(self):
        self.assertEqual(page_zero_control(CYCLE), 0x1c839)
        self.assertEqual(words(CYCLE), [
            0x804, 0xc1c, 65536, 65536, 0x905, 0xd1d, 65536, 65536,
            0xa06, 0xe1e, 65536, 65536, 0xb07, 0xf1f, 65536])

    def test_reject_legacy_and_corrupt_lists(self):
        legacy = (None, replace(LANES[0], quad=True), replace(LANES[4], quad=True))
        for bad in (legacy, (None, *LANES), CYCLE[:-1], CYCLE+(None,)*3,
                    CYCLE[:1]+(LANES[1],)+CYCLE[2:], CYCLE*28+(None,)*59, CYCLE*33, CYCLE[1:]):
            with self.subTest(bad=len(bad)), self.assertRaises(ValueError):
                words(bad)

    def test_every_frame_length(self):
        for size in range(64, 9217):
            demand = RATE * ((size+191)//192) * len(CYCLE)
            self.assertLess(demand, CLOCK * 8 * (size+20), size)

    def test_all_phases_and_overload_control(self):
        for phase in range(len(CYCLE)):
            self.assertEqual(backlog(len(CYCLE), [64]*4096, phase), 1)
            self.assertGreater(backlog(19, [64]*4096, phase), 100)
            self.assertLessEqual(backlog(len(CYCLE), [64, 192, 193, 384, 385]*512, phase), 3)


class Forwarding(unittest.TestCase):
    def test_every_permutation_including_hairpin_suppression(self):
        switch = Bridge(dict.fromkeys(PORTS, 1), {})
        switch.enabled = True
        for port in PORTS:
            switch.forward(port, None, port, 99)
        for permutation in itertools.permutations(PORTS):
            for src, dst in enumerate(permutation):
                self.assertEqual(switch.forward(src, None, src, dst),
                                 {} if src == dst else {dst: None})

    def test_vlan_isolation_moves_and_fail_closed(self):
        switch = Bridge({0: 10, 1: 10, 2: 20, 3: 20}, {4: [10, 20], 5: [20]})
        self.assertEqual(switch.forward(0, None, 1, 2), {})
        switch.enabled = True
        for port, tag in [(0, 10), (1, 20), (4, None), (5, 10), (6, 20), (7, None)]:
            self.assertEqual(switch.forward(port, tag, 1, 2), {})
        self.assertFalse(switch.fdb)
        self.assertEqual(switch.forward(0, None, 1, 2), {1: None, 4: 10})
        self.assertEqual(switch.forward(2, None, 1, 2), {3: None, 4: 20, 5: 20})
        self.assertEqual(switch.forward(4, 10, 2, 1), {0: None})
        self.assertEqual(switch.forward(4, 20, 2, 1), {2: None})
        self.assertEqual(switch.forward(1, None, 1, 2), {4: 10})
        self.assertEqual(switch.forward(4, 10, 2, 1), {1: None})
        self.assertEqual(switch.forward(4, 20, 2, 1), {2: None})


class Stress(unittest.TestCase):
    def test_streaming(self):
        from tools.fabric import streaming
        for hz in (600_000_000, CLOCK, 699_404_762, 980_000_000):
            for offset in range(len(CYCLE)):
                frames = [64]*512 + [192, 193, 385, 1518, 9216]*4
                self.assertLessEqual(streaming(CYCLE, frames, hz, offset), 2)
        with self.assertRaisesRegex(ValueError, "insufficient"):
            words(CYCLE, 500_000_000)

    def test_learning_limits(self):
        from tools.fabric import Notifications
        fifo = Notifications()
        for port in PORTS:
            for mac in range(10):
                self.assertEqual(fifo.post(port, 1, mac), "queued")
            self.assertEqual(fifo.post(port, 1, 10), "quota")
        self.assertEqual(len(fifo.events), 80)
        self.assertEqual(fifo.pop(), (0, 1, 0))
        self.assertEqual(fifo.post(0, 1, 10), "queued")
        fifo = Notifications(100)
        for mac in range(511):
            self.assertEqual(fifo.post(mac % 8, 1, mac), "queued")
        self.assertEqual(fifo.post(7, 1, 511), "full")
        for mac in range(511):
            self.assertEqual(fifo.pop(), (mac % 8, 1, mac))
        self.assertEqual(sum(fifo.usage.values()), 0)

    def test_fm10420_variants(self):
        from tools.fabric import board_lanes, schedule, streaming
        for subsystem, base in [(0x01c0, 24), (0x01c1, 28)]:
            cycle = schedule(board_lanes(subsystem))
            regs = words(cycle, 600_000_000, subsystem=subsystem)
            self.assertEqual([reg & 255 for reg in regs if reg != 65536],
                             [4, base, 5, base+1, 6, base+2, 7, base+3])
            for offset in range(len(cycle)):
                self.assertLessEqual(streaming(cycle, [64, 193, 1518]*32,
                                               600_000_000, offset, subsystem=subsystem), 2)
        with self.assertRaises(ValueError):
            words(CYCLE, subsystem=0x01c0)
