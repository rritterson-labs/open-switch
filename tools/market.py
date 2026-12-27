"""One-unit cash, thermal and acoustic sensitivity. All prices in cents."""
from math import log10
from tools.budget import LIMIT

# OEM card, SSD, external brick, two fans, shelf, power harness, enclosure,
# storage installation, freight. The last four are allowances.
PARTS = (4995, 699, 1940, 2*1695, 1799, 2500, 3500, 1500, 3000)


def ny(net):
    # 8.875% scenario rounded half-up once
    return (net * 108875 + 50000) // 100000


def cooling(fraction, load=37.2, efficiency=.85):
    """Fraction of pair's free delivery actually traversing the duct."""
    if not 0 < fraction <= 1 or not 0 < efficiency <= 1 or load < 0:
        raise ValueError("invalid operating point")
    dc = load + 2*.96
    flow = 2*11.83*fraction
    area = .100*.025
    velocity = flow / (area/.3048**2)
    rise = dc / (1.18*1005*flow*.3048**3/60)
    return velocity, rise, dc/efficiency


def quieter(candidate, reference, uncertainty):
    """Use background-corrected LAeq or matching peak metrics, same geometry."""
    if uncertainty < 0:
        raise ValueError("negative per-reading uncertainty")
    return candidate + uncertainty < reference - uncertainty


def cascaded(ports, units):
    """Upper bound for a connected tree, consuming two ports per edge."""
    return units*ports - 2*(units-1)


if __name__ == "__main__":
    for name, net in (("R2T7N", sum(PARTS)), ("891G5", sum(PARTS)-4995+2160),
                      ("Pi", 28559), ("DX010", 18499), ("3232C", 22500),
                      ("IX8", 26892), ("R630 bare + kit", 11500+11000+12034)):
        print(name, "net, taxed, remaining cents", net, ny(net), LIMIT-1-ny(net))
    print("pre-tax ceiling", max(x for x in range(LIMIT) if ny(x) < LIMIT))
    print("pair only, dBA", 19.3+10*log10(2))
    for fraction in (.2, .25, .4, .6):
        print(fraction, "LFM, K, W", cooling(fraction))
