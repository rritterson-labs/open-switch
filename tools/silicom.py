"""Offline PE3100G2DQIRM design checks. No hardware access or register writes."""
from decimal import Decimal, ROUND_HALF_UP

from tools.budget import LIMIT, SAMPLES
from tools.fabric import LANES, CYCLE, words, page_zero_control

# Intel 333497-002, Table 11-3, §11.3.3.6. Word offsets, not byte addresses.
EPL_B = tuple(0x0e0000 + 0x400*i + 0x305 for i in range(9))
RATE_MBPS = Decimal("25781.25")
SINGLE_LANE = 1
BASER = 6


def breakout_image():
    """Generate the PCS allocation independently for each of the nine EPLs."""
    image = dict.fromkeys(EPL_B, 0)
    for lane in LANES:
        block, channel = divmod(lane.physical, 4)
        image[EPL_B[block]] |= SINGLE_LANE << 16 | BASER << (4*channel)
    return image


def decode(image):
    """Accept only the proposed independent-lane profile. Return active lane IDs."""
    if set(image) != set(EPL_B):
        raise ValueError("incomplete EPL image")
    active = []
    for block, address in enumerate(EPL_B):
        word = image[address]
        if word == 0:
            continue
        if word >> 16 != SINGLE_LANE:
            raise ValueError("invalid allocation or reserved bits")
        for channel in range(4):
            if (word >> (4*channel)) & 15 != BASER:
                raise ValueError("wrong PCS for independent lane")
            active.append(4*block + channel)
    if active != [4, 5, 6, 7, 28, 29, 30, 31]:
        raise ValueError("unexpected active lanes")
    return active


def split_sequence(before, *, quiescent):
    """Model §7.7.8, with no MMIO. Only the two external EPLs are changed."""
    if quiescent is not True or before.keys() != set(EPL_B):
        raise ValueError("require quiescent traffic and complete starting image")
    target = breakout_image()
    if any(before[a] for a in EPL_B if not target[a]):
        raise ValueError("unexpected active block")
    if any(not 0 <= value < 6 << 16 for value in before.values()):
        raise ValueError("reserved allocation")
    disabled = {a: v & 0x70000 for a, v in before.items()}
    allocated = {a: v & 0x70000 for a, v in target.items()}
    return disabled, allocated, target


def plan(clock):
    image = breakout_image()
    lanes = decode(image)
    entries = words(CYCLE, clock)
    if [word & 255 for word in entries if not word & 65536] != [
            lanes[i] for i in (0, 4, 1, 5, 2, 6, 3, 7)]:
        raise ValueError("scheduler mapping disagrees with PCS")
    return image, entries, page_zero_control(CYCLE, clock)


def landed(*, adapter, kit=10000, freight=2034, mounting=1200, other=0, tax_bps=0):
    """USD cents. Freight is total freight. Apply scenario tax to entire sum."""
    if any(type(x) is not int or x < 0 for x in (adapter, kit, freight, mounting, other, tax_bps)):
        raise ValueError("nonnegative integer amounts required")
    pi = next(s for s in SAMPLES if s.name == "Pi 5")
    net = pi.subtotal(kit=kit, freight=freight) - pi.extras + adapter + 1404 + 500 + 1799 + mounting + other
    gross = Decimal(net) * (10000 + tax_bps) / 10000
    return int(gross.quantize(Decimal(1), rounding=ROUND_HALF_UP))


def watts(card, fan, host, card_eff, host_eff):
    """All loads are DC watts including downstream conversion losses."""
    if min(card, fan, host) < 0 or not (0 < card_eff <= 1 and 0 < host_eff <= 1):
        raise ValueError("invalid power assumptions")
    return (card + fan) / card_eff + host / host_eff


def adapter_ceiling(tax_bps, **options):
    """Maximum total spend for one adapter including all prototypes, cents."""
    low, high = -1, LIMIT
    while high - low > 1:
        mid = (low + high) // 2
        if landed(adapter=mid, tax_bps=tax_bps, **options) < LIMIT:
            low = mid
        else:
            high = mid
    return low


# CEM positions for the two edge x8 groups. Group orientation is unverified.
# Each tuple is host TX +/-, host RX +/-. No power or sideband routing here.
CONTACTS = {0: ("B14", "B15", "A16", "A17"),
            7: ("B45", "B46", "A47", "A48"),
            8: ("B50", "B51", "A52", "A53"),
            15: ("B78", "B79", "A80", "A81")}


def endpoint(lane, *, upper_pep, reversed_group):
    """Hypothesis test only. No evidence this board trains at reduced width."""
    if upper_pep not in (4, 6) or lane not in CONTACTS:
        raise ValueError("unknown mapping")
    if lane % 8 != (7 if reversed_group else 0):
        return None
    return upper_pep if lane >= 8 else 10-upper_pep


if __name__ == "__main__":
    print("EPL addresses and values (hex, word units)")
    image, entries, control = plan(675_000_000)
    print({hex(a): hex(v) for a, v in image.items()})
    print("RX/TX slots", len(entries), "control", hex(control))
    for bps in (0, 800, 888):
        total = landed(adapter=3000, tax_bps=bps)
        print("adapter ceiling cents", adapter_ceiling(bps), "tax bps", bps, "total cents", total, "remaining cents", LIMIT-1-total)
    for board in (29.52, 35.28, 45.2):
        for host in (6, 10, 15):
            print("card", board, "host", host, "AC W", round(watts(board, .96, host, .85, .85), 2))
