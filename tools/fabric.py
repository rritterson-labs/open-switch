"""FM10000 behavioral model. No device I/O. Intel 333497-002 §§5.4.1, 11.23.2."""
from dataclasses import dataclass
from itertools import pairwise

CLOCK = 675_000_000
RATE = 25_000_000_000 * 10002 // 10000
PORTS = range(8)


@dataclass(frozen=True)
class Lane:
    physical: int
    logical: int
    quad: bool = False


LANES = tuple(Lane(epl * 4 + lane, 8 + cage * 4 + lane)
              for cage, epl in enumerate((1, 7)) for lane in range(4))
# Cycle zero is implicit. All other None entries are explicit idle probes.
CYCLE = tuple(slot for i in range(4) for slot in (None, LANES[i], LANES[i+4], None))


def words(cycle):
    """Encode just the programmable RX or TX list, excluding implicit idle."""
    if not 2 <= len(cycle) <= 513 or cycle[0] is not None:
        raise ValueError("page size or implicit idle")
    if {p for p in cycle if p is not None} != set(LANES):
        raise ValueError("need eight separate external physical/logical pairs")
    for key in (lambda p: p.logical, lambda p: p.physical // 4):
        for group in {key(p) for p in LANES}:
            hits = [i for i, p in enumerate(cycle) if p and key(p) == group]
            if min(b-a for a, b in pairwise(hits + [hits[0]+len(cycle)])) < 4:
                raise ValueError("cyclic probe spacing")
    for port in LANES:
        if cycle.count(port) * CLOCK * 84 * 8 < RATE * len(cycle):
            raise ValueError("insufficient minimum frame service")
    return [1 << 16 if p is None else p.physical | p.logical << 8 for p in cycle[1:]]


def backlog(period, lengths, phase):
    """Peak queued segments at one input. Exact integer time in cycles times RATE.

    Each complete frame releases ceil(bytes/192) segments together. Arrival wins
    ties. This models demand on probes, not streaming crossbar buffer occupancy.
    """
    elapsed = queued = peak = 0
    probe = phase * RATE
    step = period * RATE
    for length in lengths:
        elapsed += (length + 20) * 8 * CLOCK
        if probe < elapsed:
            count = (elapsed - probe + step - 1) // step
            queued = max(0, queued-count)
            probe += count * step
        queued += (length+191)//192
        peak = max(peak, queued)
    return peak


class Bridge:
    """Reference policy. Access ports accept only untagged frames, trunks only tagged."""
    def __init__(self, access, trunks):
        if set(access) & set(trunks) or not (set(access) | set(trunks)) <= set(PORTS):
            raise ValueError("invalid port assignments")
        self.access = dict(access)
        self.trunks = {p: frozenset(vids) for p, vids in trunks.items()}
        self.members = {p: {vid} for p, vid in access.items()} | self.trunks
        if any(not 1 <= v <= 4094 for vs in self.members.values() for v in vs):
            raise ValueError("invalid VID")
        self.fdb = {}
        self.enabled = False

    def forward(self, port, tag, source, destination):
        if not self.enabled or (port in self.access and tag is not None):
            return {}
        vid = self.access.get(port, tag)
        if vid not in self.members.get(port, ()):
            return {}
        self.fdb[vid, source] = port
        known = self.fdb.get((vid, destination))
        return {p: vid if p in self.trunks else None for p, vids in self.members.items()
                if p != port and vid in vids and known in (None, p)}
