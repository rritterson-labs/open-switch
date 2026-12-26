from decimal import Decimal
import unittest

from tools.silicom import (EPL_B, LIMIT, RATE_MBPS, breakout_image, decode,
                           landed, plan, watts)
from tools.silicom import CONTACTS, adapter_ceiling, endpoint
from tools.pi_image import inspect, trees


class SilicomTests(unittest.TestCase):
    def test_candidate_and_legacy(self):
        image, entries, control = plan(600_000_000)
        self.assertEqual({a: w for a, w in image.items() if w},
                         {0xe0705: 0x16666, 0xe1f05: 0x16666})
        self.assertEqual(len(entries), 15)
        self.assertEqual(control, 0x1c839)
        self.assertEqual(RATE_MBPS * 64 / 66, Decimal(25000))
        for block in (1, 7):
            for lane in range(4):
                bad = image.copy()
                bad[EPL_B[block]] += (8-6) << (4*lane)
                with self.assertRaisesRegex(ValueError, "PCS"):
                    decode(bad)

    def test_stale_unused_blocks(self):
        image = breakout_image()
        prior = 0
        for address in EPL_B:
            prior |= image[address]
            image[address] = prior
        with self.assertRaisesRegex(ValueError, "unexpected"):
            decode(image)

    def test_power_sensitivity(self):
        self.assertAlmostEqual(watts(35.28, .96, 10, .85, .85), 54.4)
        self.assertGreater(watts(35.28, .96, 15, .85, .85), 60)
        self.assertGreater(watts(45.2, .96, 6, .85, .85), 60)

    def test_cost_boundary(self):
        self.assertEqual(LIMIT, 30000)
        self.assertEqual(landed(adapter=1299), 26858)
        self.assertEqual(landed(adapter=1299, tax_bps=800), 29007)
        self.assertLess(landed(adapter=1299, other=919, tax_bps=800), LIMIT)
        self.assertGreaterEqual(landed(adapter=1299, other=920, tax_bps=800), LIMIT)

    def test_invalid_image_and_window(self):
        with self.assertRaises(ValueError):
            list(trees(b"unexpected image"))
        tree = {("/__symbols__", "pciex1"): b"/pci\0",
                ("/__overrides__", "pciex1"): bytes(4)+b"status\0",
                ("/pci", "phandle"): bytes(4),
                ("/pci", "msi-parent"): bytes(4),
                ("/pci", "msi-controller"): b"",
                ("/pci", "max-link-speed"): bytes.fromhex("00000002"),
                ("/pci", "ranges"): bytes.fromhex("02000000")+bytes(16)+(64<<20).to_bytes(8,"big")}
        with self.assertRaisesRegex(ValueError, "window"):
            inspect(tree)

    def test_custom_adapter_threshold(self):
        for tax in (0, 800, 888):
            cap = adapter_ceiling(tax)
            self.assertLess(landed(adapter=cap, tax_bps=tax), LIMIT)
            self.assertGreaterEqual(landed(adapter=cap+1, tax_bps=tax), LIMIT)
        self.assertEqual(landed(adapter=3000), 28559)
        self.assertEqual(adapter_ceiling(0), 4440)

    def test_no_universal_management_lane(self):
        self.assertEqual(len(set(pin for pins in CONTACTS.values() for pin in pins)), 16)
        winners = set()
        for pep in (4, 6):
            for reverse in (False, True):
                hits = [i for i in CONTACTS if endpoint(i, upper_pep=pep,
                        reversed_group=reverse) == 6]
                self.assertEqual(len(hits), 1)
                winners.update(hits)
        self.assertEqual(winners, set(CONTACTS))
        self.assertEqual(endpoint(0, upper_pep=6, reversed_group=False), 4)
        self.assertEqual(endpoint(8, upper_pep=6, reversed_group=False), 6)

    def test_transition(self):
        from tools.silicom import split_sequence
        before = {a: 0x50008 if w else 0 for a, w in breakout_image().items()}
        with self.assertRaises(ValueError):
            split_sequence(before, quiescent=False)
        disabled, allocated, image = split_sequence(before, quiescent=True)
        for addr in (0xe0705, 0xe1f05):
            self.assertEqual([s[addr] for s in (disabled, allocated, image)],
                             [0x50000, 0x10000, 0x16666])
        self.assertEqual(len(decode(image)), 8)
        before[EPL_B[3]] = 0x50008
        with self.assertRaises(ValueError):
            split_sequence(before, quiescent=True)
