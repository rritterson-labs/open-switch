from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest

from tools.inventory import inventory


class InventoryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def add(self, name):
        path = self.root / name
        path.mkdir()
        for field, value in dict(vendor="8086", device="15a4",
                                 subsystem_vendor="1374", subsystem_device="01C2").items():
            (path / field).write_text(f"0x{value}\n")
        return path

    def test_separate_functions_no_management_inference(self):
        self.add("0000:82:00.0")
        first = self.add("0000:01:00.0")
        (first / "current_link_width").write_text("1\n")
        (first / "current_link_speed").write_text("5.0 GT/s PCIe\n")
        (first / "resource0").mkdir()  # would fail if read as a file
        a, b = inventory(self.root)
        self.assertEqual(a["bdf"], first.name)
        self.assertEqual(a["current_link_width"], "1")
        self.assertEqual(a["current_link_speed"], "5.0 GT/s PCIe")
        self.assertIsNone(b["current_link_width"])
        self.assertNotIn("master", a)

    def test_each_identifier_required(self):
        for i, field in enumerate(("vendor", "device", "subsystem_vendor", "subsystem_device")):
            (self.add(f"0000:01:00.{i}") / field).write_text("0xffff")
        self.assertEqual(inventory(self.root), [])

    def test_partial_scan_fails(self):
        self.add("0000:01:00.0")
        field = self.add("0000:02:00.0") / "device"
        field.unlink()
        with self.assertRaises(FileNotFoundError):
            inventory(self.root)
        field.write_text("malformed")
        with self.assertRaises(ValueError):
            inventory(self.root)

    def test_pci_symlink(self):
        path = self.add("fixture")
        (self.root / "0000:02:00.0").symlink_to(path)
        self.assertEqual(inventory(self.root)[0]["topology"], str(path))

    def test_cli_exit_codes(self):
        command = [sys.executable, "-B", str(Path(__file__).resolve().parents[1]
                   / "tools" / "inventory.py"), "--devices", str(self.root)]
        empty = subprocess.run(command, capture_output=True)
        self.assertEqual(empty.returncode, 1)
        self.assertEqual(json.loads(empty.stdout)["candidate_functions"], [])
        path = self.add("0000:01:00.0")
        match = subprocess.run(command, capture_output=True)
        self.assertEqual(match.returncode, 0)
        self.assertEqual(json.loads(match.stdout)["candidate_functions"][0]["bdf"], path.name)
        (path / "vendor").unlink()
        broken = subprocess.run(command, capture_output=True)
        self.assertEqual(broken.returncode, 2)
        self.assertEqual(broken.stdout, b"")
