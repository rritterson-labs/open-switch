"""Read only the PCI sysfs metadata needed for Silicom candidate inventory."""
import argparse
import json
from pathlib import Path
import re
import sys

FIELDS = ("vendor", "device", "subsystem_vendor", "subsystem_device")
EXPECTED = ("8086", "15a4", "1374", "01c2")


def identifier(path):
    value = path.read_text().strip().lower()
    if not re.fullmatch(r"0x[0-9a-f]{4}", value):
        raise ValueError(f"invalid PCI ID in {path}")
    return value[2:]


def inventory(root):
    candidates = []
    for device in sorted(root.iterdir()):
        if not re.fullmatch(r"[0-9a-fA-F]{4}:[0-9a-fA-F]{2}:[01][0-9a-fA-F]\.[0-7]", device.name):
            continue
        ids = []
        for key, expected in zip(FIELDS, EXPECTED):
            value = identifier(device / key)
            if value != expected:
                break
            ids.append(value)
        else:
            row = dict(zip(FIELDS, ids))
            row["bdf"] = device.name
            row["topology"] = str(device.resolve(strict=True))
            for key in ("current_link_width", "current_link_speed"):
                try:
                    row[key] = (device / key).read_text().strip()
                except FileNotFoundError:
                    row[key] = None
            candidates.append(row)
    return candidates


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--devices", type=Path, default=Path("/sys/bus/pci/devices"))
    args = parser.parse_args()
    try:
        rows = inventory(args.devices)
    except (OSError, ValueError) as exc:
        print(f"Incomplete PCI inventory: {exc}", file=sys.stderr)
        return 2
    print(json.dumps({"candidate_functions": rows}, indent=2))
    return 0 if rows else 1


if __name__ == "__main__":
    sys.exit(main())
