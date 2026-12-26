"""Translate the published rrc_2x100gm topology into an offline split-port plan.

No platform file is emitted. The RDIF API's resource encoding is unverified.
"""
from dataclasses import asdict, dataclass
import json
from pathlib import Path
import re
import sys

from tools.fabric import LANES


@dataclass(frozen=True)
class Port:
    logical: int
    physical: int
    epl: int
    lane: int
    shared_cage: int
    flood_mask: int


def translate(text):
    cfg = {}
    for line in text.splitlines():
        line = line.partition("#")[0].strip()
        if not line.startswith("api.platform.config.switch.0."):
            continue
        key, kind, value = line.split(None, 2)
        if key in cfg:
            raise ValueError("duplicate key " + key)
        cfg[key] = value.strip('"')

    def field(name):
        return cfg["api.platform.config.switch.0." + name]

    cpu = field("cpuPort")
    if (field("numPorts"), cpu, field("bootCfg.mgmtPep"),
            field("bootCfg.pep.6.bar4Allowed"), field("portIndex."+cpu+".portMapping")) != (
            "7", "6", "6", "1", "LOG=6 PCIE=6"):
        raise ValueError("wrong management profile")
    for idx, pep in [(0, 8), (3, 0), (4, 2), (5, 4)]:
        if field(f"portIndex.{idx}.portMapping") != f"LOG={idx} PCIE={pep}":
            raise ValueError("unexpected host mapping")
    result = []
    mask = sum(1 << p.logical for p in LANES)
    for cage in range(2):
        prefix = f"portIndex.{cage+1}."
        if field(prefix+"hwResourceId") != str(cage):
            raise ValueError("unexpected cage")
        for lane in range(4):
            mapped = field(prefix+f"lane.{lane}.portMapping")
            match = re.fullmatch(r"LOG=(\d+) EPL=(\d+) LANE=(\d+)", mapped)
            if not match:
                raise ValueError("invalid lane record")
            old, epl, channel = map(int, match.groups())
            new = LANES[len(result)]
            if (old, channel, epl*4 + channel) != (cage+1, lane, new.physical):
                raise ValueError("wrong physical map")
            result.append(Port(new.logical, new.physical, epl, lane, cage,
                               mask & ~(1 << new.logical)))
    return result


if __name__ == "__main__":
    ports = translate(Path(sys.argv[1]).read_text())
    if len(ports) != 8 or len({p.logical for p in ports}) != 8:
        raise ValueError("wrong number of ports")
    for port in ports:
        if port.flood_mask != 0xff00 ^ (1 << port.logical):
            raise ValueError("unexpected host, missing peer or reflection")
    print(json.dumps([asdict(p) for p in ports], indent=2))
