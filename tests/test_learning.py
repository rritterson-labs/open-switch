import itertools
import unittest

from tools.fabric import CLOCK, PORTS
from tools.learning import Controller, Tables, slots


class Learning(unittest.TestCase):
    def setUp(self):
        self.controller = Controller(dict.fromkeys(PORTS, 1), {})
        self.good = dict.fromkeys(Controller.stages, True)
        self.controller.start(self.good, CLOCK)

    def test_all_startup_combinations(self):
        c = self.controller
        for flags in itertools.product((True, False), repeat=len(c.stages)):
            evidence = dict(zip(c.stages, flags))
            self.assertEqual(c.start(evidence, CLOCK), all(flags))
            self.assertEqual(bool(c.ingress(0, None, 1, 2)), all(flags))
        with self.assertRaises(ValueError):
            c.start(self.good, 500_000_000)
        self.assertFalse(c.ready)

    def test_learn_then_forward_without_controller(self):
        c = self.controller
        for p in PORTS:
            self.assertEqual(len(c.ingress(p, None, p+1, 99)), 7)
        self.assertFalse(c.tables.dst)
        self.assertEqual(len(c.queue.events), 8)
        self.assertEqual(c.service(8), 0)
        for p, q in itertools.permutations(PORTS, 2):
            self.assertEqual(c.ingress(p, None, p+1, q+1), {q: None})
        self.assertFalse(c.queue.events)

    def test_delayed_move_aging_and_tagging(self):
        c = Controller({0: 1, 1: 1, 2: 2}, {3: [1, 2]})
        c.start(self.good, CLOCK)
        self.assertFalse(c.ingress(0, 2, 1, 2))
        self.assertFalse(c.ingress(1, None, 1, 2, valid=False))
        self.assertFalse(c.queue.events)
        for p in (0, 2, 1):
            c.ingress(p, None, 1, 2)
        c.service(2)
        self.assertEqual(c.ingress(3, 1, 2, 1), {0: None})
        c.service(1)
        self.assertEqual(c.ingress(3, 1, 2, 1), {1: None})
        self.assertEqual(c.ingress(3, 2, 2, 1), {2: None})
        c.service(10)
        c.tables.age()
        self.assertEqual(c.ingress(1, None, 1, 2), {3: 1})
        c.tables.age()
        self.assertIsNone(c.tables.lookup((2, 1)))
        self.assertEqual(c.tables.lookup((1, 1)), 1)

    def test_quota_and_global_recovery(self):
        for wm, limit in [(10, 80), (100, 511)]:
            c = Controller(dict.fromkeys(PORTS, 1), {}, wm)
            for _ in range(2):
                c.start(self.good, CLOCK)
                c.ingress(0, None, 1000, 2000)
                c.service(1)
                for i in range(limit):
                    self.assertEqual(c.ingress(i % 8, None, i+1, 1000),
                                     {} if i % 8 == 0 else {0: None})
                self.assertTrue(c.ready)
                self.assertEqual(c.ingress(1, None, 999, 1000), {0: None})
                self.assertEqual(c.loss, "quota" if wm == 10 else "full")
                self.assertIsNone(c.service(1))
                self.assertFalse(c.ready)
                self.assertFalse(c.tables.src or c.tables.dst or c.queue.events)

    def test_four_set_pressure(self):
        t = Tables(lambda key: (0, 4096, 8192, 12288))
        for i in range(1, 5):
            self.assertTrue(t.learn((2, i), i))
        self.assertFalse(t.learn((2, 5), 5))
        self.assertIsNone(t.lookup((2, 5)))
        self.assertTrue(t.learn((2, 4), 7))
        self.assertEqual(t.lookup((2, 4)), 7)
        self.assertEqual(t.src, t.dst)

    def test_hash_independent_bit_serial(self):
        for fid, mac in [(1, 1), (4094, 0x02abcdef1234), (101, 0x123456789abc)]:
            key = fid << 48 | mac
            for i, slot in enumerate(slots((fid, mac))):
                crc = 0xffffffff
                for bit in range(64):
                    feedback = (crc ^ (key >> ((bit+8*i) % 64))) & 1
                    crc = (crc >> 1) ^ (0xedb88320 if feedback else 0)
                self.assertEqual(slot, i*4096 + (~crc & 4095))

    def test_cold_burst_and_relearn(self):
        c = Controller({0: 10, 1: 10, 2: 20}, {3: [20]})
        c.start(self.good, CLOCK)
        for _ in range(38):  # about one microsecond at minimum frame size
            self.assertEqual(c.ingress(0, None, 1, 2), {1: None})
        self.assertEqual(c.loss, "quota")
        self.assertIsNone(c.service(10))
        self.assertFalse(c.ingress(1, None, 2, 1))
        c.start(self.good, CLOCK)
        c.ingress(0, None, 1, 2)
        c.service(1)
        for _ in range(38):
            self.assertEqual(c.ingress(0, None, 1, 2), {1: None})
        self.assertFalse(c.queue.events)
        self.assertIsNone(c.loss)

    def test_destination_only_does_not_refresh_source(self):
        t = Tables()
        t.learn((10, 5), 1)
        t.age()
        self.assertEqual(t.lookup((10, 5)), 1)
        t.age()
        self.assertIsNone(t.lookup((10, 5)))

    def test_invalid_sources_and_fid(self):
        for mac in (0, -1, 1 << 40, (1 << 48)-1, 1 << 48):
            self.assertFalse(self.controller.ingress(0, None, mac, 2))
        self.assertFalse(self.controller.queue.events)
        for fid in (0, 4095):
            with self.assertRaises(ValueError):
                slots((fid, 1))

    def test_move_and_return_before_service(self):
        c = self.controller
        c.ingress(0, None, 1, 2)
        c.service(1)
        self.assertEqual(next(iter(c.tables.dst.values()))[1], 1)
        c.ingress(1, None, 1, 2)
        c.ingress(0, None, 1, 2)
        self.assertEqual(len(c.queue.events), 1)
        c.service(1)
        self.assertEqual(c.ingress(2, None, 2, 1), {1: None})
        c.ingress(0, None, 1, 2)
        c.service(2)
        self.assertEqual(c.ingress(2, None, 2, 1), {0: None})

    def test_header_hit_before_crc_and_invalid_destination(self):
        c = self.controller
        self.assertFalse(c.ingress(0, None, 1, 0))
        self.assertFalse(c.queue.events)
        c.ingress(0, None, 1, 2)
        c.service(1)
        c.age()
        self.assertFalse(c.ingress(1, None, 1, 2, valid=False))
        c.age()
        self.assertEqual(c.tables.lookup((1, 1)), 0)
        self.assertFalse(c.queue.events)

    def test_preprovisioned_burst(self):
        c = self.controller
        self.assertFalse(c.start(self.good, CLOCK, static={(2, 1): 0}))
        static = {(1, p+1): p for p in PORTS}
        self.assertTrue(c.start(self.good, CLOCK, static=static))
        for _ in range(100):
            for p in PORTS:
                q = (p+1) % 8
                self.assertEqual(c.ingress(p, None, p+1, q+1), {q: None})
            c.age()
        self.assertFalse(c.ingress(1, None, 1, 2))
        self.assertFalse(c.queue.events)
        self.assertTrue(c.ready)
