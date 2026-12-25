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


def words(cycle, clock=CLOCK):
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
        hits = [i for i, p in enumerate(cycle) if p == port]
        gap = max(b-a for a, b in pairwise(hits + [hits[0]+len(cycle)]))
        if clock * 84 * 8 < RATE * gap:
            raise ValueError("insufficient minimum frame service")
    return [1 << 16 if p is None else p.physical | p.logical << 8 for p in cycle[1:]]


def page_zero_control(cycle, clock=CLOCK):
    last = len(words(cycle, clock)) - 1
    return 1 | last << 2 | 1 << 11 | last << 13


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


def streaming(cycle, frames, clock=CLOCK, offset=0):
    """Synchronized eight-source input, one probe per cycle, no downstream stalls."""
    words(cycle, clock)
    queues = dict.fromkeys(LANES, 0)
    peak = 0
    tick = 0
    now = 0
    for size in frames:
        if not 64 <= size <= 9216:
            raise ValueError("unsupported size")
        now += 20 * 8 * clock
        for start in range(0, size, 192):
            now += min(192, size-start) * 8 * clock
            while tick * RATE < now:
                slot = cycle[(tick + offset) % len(cycle)]
                if slot and queues[slot]:
                    queues[slot] -= 1
                tick += 1
            for port in queues:
                queues[port] += 1
                peak = max(peak, queues[port])
    return peak


class Notifications:
    """Single-consumer learning event FIFO. Model drops separately from IRQ delivery."""
    def __init__(self, watermark=10):
        from collections import deque
        self.events = deque()
        self.usage = dict.fromkeys(PORTS, 0)
        self.watermark = watermark

    def post(self, port, vid, source):
        if self.usage[port] >= self.watermark:
            return "quota"
        if len(self.events) == 511:
            return "full"
        self.events.append((port, vid, source))
        self.usage[port] += 1
        return "queued"

    def pop(self):
        port, vid, source = self.events.popleft()
        self.usage[port] -= 1
        return port, vid, source
