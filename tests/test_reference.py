from pathlib import Path
import unittest



class Reference(unittest.TestCase):
    def test_isolated_reference(self):
        template = Path(__file__).resolve().parents[1] / "examples" / "crs504.rsc"
        sections = {}
        for line in template.read_text().splitlines():
            if not line or line.startswith("#"):
                continue
            if line.startswith("/"):
                section = line
                sections[section] = []
            else:
                sections[section].append(line.split())
        expected = {f"qsfp28-{c}-{lane}" for c in (1, 2) for lane in range(1, 5)}
        ethernet = sections["/interface ethernet"]
        self.assertEqual(len(ethernet), 8)
        self.assertEqual({row[1] for row in ethernet}, expected)
        for row in ethernet:
            self.assertEqual(row[0], "set")
            self.assertEqual(row[2:], ["advertise=25G-baseCR", "auto-negotiation=yes"])
        bridge, = sections["/interface bridge"]
        self.assertIn("vlan-filtering=yes", bridge)
        self.assertIn("frame-types=admit-only-vlan-tagged", bridge)
        rows = sections["/interface bridge port"]
        access = {}
        for row in rows:
            fields = dict(token.split("=") for token in row[1:])
            self.assertEqual(fields["bridge"], "lab25")
            self.assertEqual(fields["hw"], "yes")
            self.assertEqual(fields["ingress-filtering"], "yes")
            self.assertEqual(fields["frame-types"], "admit-only-untagged-and-priority-tagged")
            access[fields["interface"]] = int(fields["pvid"])
        self.assertEqual(len(rows), 8)
        self.assertEqual(access, dict.fromkeys(expected, 110))
        vlan, = sections["/interface bridge vlan"]
        self.assertEqual(vlan[:3], ["add", "bridge=lab25", "vlan-ids=110"])
        self.assertEqual(set(vlan[3].removeprefix("untagged=").split(",")), expected)
        self.assertEqual(len(vlan), 4)
