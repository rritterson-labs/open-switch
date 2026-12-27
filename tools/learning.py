"""Behavioral FM10000 learning path, no register access."""
from zlib import crc32

from tools.fabric import Bridge, Notifications, CYCLE, words


def slots(key):
    """§5.7.7.7.1 with an assumed low-byte-first Ethernet CRC convention."""
    fid, mac = key
    if not 0 < fid < 4095 or not 0 < mac < 2**48:
        raise ValueError("invalid VLAN/MAC")
    data = (fid << 48 | mac).to_bytes(8, "little")
    return tuple(i * 4096 + (crc32(data[i:] + data[:i]) & 4095) for i in range(4))


class Tables:
    def __init__(self, index=slots):
        self.index = index
        self.src = {}
        self.dst = {}
        self.used = set()

    def lookup(self, key, source=False):
        table = self.src if source else self.dst
        for slot in self.index(key):
            entry = table.get(slot)
            if entry and entry[0] == key:
                if source:
                    self.used.add(slot)
                return entry[1] - 1
        return None

    def learn(self, key, port):
        if port not in range(8):
            raise ValueError("invalid port")
        choices = self.index(key)
        slot = next((i for i in choices if i in self.src and self.src[i][0] == key), None)
        if slot is None:
            slot = next((i for i in choices if i not in self.src), None)
        if slot is None:
            return False
        self.src[slot] = self.dst[slot] = (key, port + 1)  # nonzero GLORT
        self.used.add(slot)
        return True

    def age(self):
        for i in self.src.keys() - self.used:
            del self.src[i], self.dst[i]
        self.used.clear()


class Controller:
    """One FID per VID. Only individual unicast sources, valid complete frames."""
    stages = ("identity", "management", "clock", "schedule", "lanes", "policy", "readback")

    def __init__(self, access, trunks, watermark=10):
        self.policy = Bridge(access, trunks)
        self.watermark = watermark
        self.block()

    def block(self):
        self.ready = False
        self.tables = Tables()
        self.queue = Notifications(self.watermark)
        self.loss = None

    def start(self, evidence, clock, cycle=CYCLE, static=None):
        self.block()
        for stage in self.stages:
            if evidence.get(stage) is not True:
                return False
            if stage == "schedule":
                words(cycle, clock)
        for (vid, mac), port in (static or {}).items():
            if (vid not in self.policy.members.get(port, ()) or mac & (1 << 40)
                    or not self.tables.learn((vid, mac), port)):
                self.block()
                return False
        self.static = dict(static or {})
        self.ready = True
        return True

    def age(self):
        if self.ready:
            for key in self.static:
                self.tables.lookup(key, source=True)
            self.tables.age()

    def ingress(self, port, tag, src, dst, valid=True):
        if not self.ready or not 0 < dst < 2**48 or src <= 0 or src >= 2**48 or src & (1 << 40):
            return {}
        if port in self.policy.access and tag is not None:
            return {}
        vid = self.policy.access.get(port, tag)
        if vid not in self.policy.members.get(port, ()):
            return {}
        learned = self.tables.lookup((vid, src), source=True)
        if not valid:
            return {}
        if learned != port:
            if (vid, src) in self.static:
                return {}
            status = self.queue.post(port, vid, src)
            if status != "queued":
                self.loss = status
        known = self.tables.lookup((vid, dst))
        return {p: vid if p in self.policy.trunks else None
                for p, vids in self.policy.members.items()
                if p != port and vid in vids and known in (None, p)}

    def service(self, count):
        """Consume metadata only. An unplaceable key remains unknown."""
        if self.loss:
            # Model detection at polling time, never on the data path.
            # Discard stale moves and require a fresh policy check.
            self.block()
            return None
        misses = 0
        for _ in range(min(count, len(self.queue.events))):
            port, vid, src = self.queue.pop()
            if not self.tables.learn((vid, src), port):
                misses += 1
        return misses
