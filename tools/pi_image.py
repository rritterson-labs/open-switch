"""Inspect only the digest-pinned OpenWrt 25.12.0 rpi-5 squashfs factory image."""
import gzip
import hashlib
from pathlib import Path
import struct
import sys

SHA256 = "3f8941b31962fccc23db91224ce0dee746906ce0df33401507e85d99bec3dd91"


def properties(blob):
    """Walk FDT tokens within a known image, retaining raw property values."""
    magic, size, pos, names = struct.unpack_from(">4I", blob)
    if magic != 0xd00dfeed or size > len(blob):
        raise ValueError("invalid FDT")
    path = []
    while pos < size:
        token, = struct.unpack_from(">I", blob, pos)
        pos += 4
        if token == 1:
            end = blob.index(0, pos)
            path.append(blob[pos:end].decode())
            pos = (end+4) & ~3
        elif token == 2:
            path.pop()
        elif token == 3:
            length, offset = struct.unpack_from(">II", blob, pos)
            pos += 8
            name = blob[names+offset:blob.index(0, names+offset)].decode()
            yield "/".join(path), name, blob[pos:pos+length]
            pos += (length+3) & ~3
        elif token == 9:
            return
        elif token != 4:
            raise ValueError("unknown token")
    raise ValueError("missing end token")


def trees(data):
    if hashlib.sha256(data).hexdigest() != SHA256:
        raise ValueError("expected OpenWrt 25.12.0 rpi-5 squashfs factory image")
    image = gzip.decompress(data)
    for offset in (18149376, 18548736):
        size, = struct.unpack_from(">I", image, offset+4)
        tree = {(path, key): value for path, key, value
                in properties(image[offset:offset+size])}
        if not tree["", "compatible"].startswith(b"raspberrypi,5-model-b\0"):
            raise ValueError("unexpected base device tree")
        yield tree


def inspect(tree, bar0=2 << 20):
    node = tree["/__symbols__", "pciex1"].rstrip(b"\0").decode()
    if tree["/__overrides__", "pciex1"] != tree[node, "phandle"] + b"status\0":
        raise ValueError("missing status override")
    if tree[node, "max-link-speed"] != struct.pack(">I", 2):
        raise ValueError("expected Gen2")
    parent = tree[node, "msi-parent"]
    if not any(k == "phandle" and v == parent and (p, "msi-controller") in tree
               for (p, k), v in tree.items()):
        raise ValueError("missing MSI controller")
    for flags, start, cpu, length in struct.iter_unpack(">IQQQ", tree[node, "ranges"]):
        if flags == 0x02000000:
            # Test natural alignment of one PF, larger BARs first.
            end = start
            for size in (64 << 20, bar0, 8192):
                end = (end + size - 1) // size * size + size
            if end <= min(start + length, 1 << 32):
                return node, tree[node, "status"], hex(start), hex(cpu), length, end-start
    raise ValueError("no suitable non-prefetchable window")


if __name__ == "__main__":
    for base in trees(Path(sys.argv[1]).read_bytes()):
        for bar_size in (2 << 20, 4 << 20):
            print(inspect(base, bar_size))
