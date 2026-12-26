"""Check pinned public SONiC definitions offline. Never apply vendor configs."""
import json
from pathlib import Path
import sys


def portmap(path):
    result = {}
    for line in path.read_text().splitlines():
        if line.startswith("portmap_"):
            lane, mode = line.split("=")[1].split(":", 1)
            if lane in result:
                raise ValueError("duplicate physical lane")
            result[lane] = mode
    return result


def interfaces(path):
    return json.loads(path.read_text())["interfaces"]


def verify(root):
    dx = interfaces(root/"dx.json")
    sku = interfaces(root/"dxsku.json")
    dell = interfaces(root/"dell.json")
    bcm = portmap(root/"dx.bcm")
    if (root/"dx.sai").read_text().strip() != (
            "SAI_INIT_CONFIG_FILE=/usr/share/sonic/platform/th-seastone-dx010-config-flex-all.bcm"):
        raise ValueError("wrong ASIC profile")
    expected = {}
    for platform in (dx, dell):
        lanes = []
        for i in range(32):
            name = f"Ethernet{i*4}"
            spec = platform[name]
            group = spec["lanes"].split(",")
            lanes.extend(map(int, group))
            if len(group) != 4 or len(spec["breakout_modes"]["4x25G[10G]"]) != 4:
                raise ValueError(name)
            if platform is dell:
                continue
            mode = sku[name]["default_brkout_mode"]
            aliases = spec["breakout_modes"][mode]
            width = 4//len(aliases)
            for j, alias in enumerate(aliases):
                start = j*width
                expected[f"Ethernet{i*4+start}"] = [
                    ",".join(group[start:start+width]), alias, str(i+1), str(width*25000)]
            if [bcm[l] for l in group] != ["100", "25:i", "25:50:i", "25:i"]:
                raise ValueError("unexpected flex layout "+name)
        if sorted(lanes) != list(range(1,129)):
            raise ValueError("missing or repeated lane")
    ix = portmap(root/"ix.bcm")
    for model, count in (("dx", 96), ("ix", 48)):
        rows = [s.split() for s in (root/(model+".ini")).read_text().splitlines()
                if s.strip() and not s.startswith("#")]
        ports = {name: data for name, *data in rows}
        if len(rows) != len(ports) or sum(v[-1]=="25000" for v in ports.values()) != count:
            raise ValueError("bad port count")
        if model == "dx" and ports != expected:
            raise ValueError("DX010 inconsistent hardware SKU")
        if model == "ix":
            used = set()
            for lane, _, _, speed in ports.values():
                group = lane.split(",")
                if (used.intersection(group) or len(group)*25000 != int(speed)
                        or ix[group[0]] != str(int(speed)//1000)):
                    raise ValueError("IX8 ASIC mismatch "+lane)
                used.update(group)
        first = [ports[f"Ethernet{i}"][0] for i in range(8)]
        if len(set(first)) != 8 or any(ports[f"Ethernet{i}"][-1] != "25000" for i in range(8)):
            raise ValueError("invalid sample")
        print(model, count, "25G ports, selected lanes", first)


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
