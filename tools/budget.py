"""Screen sampled prices in USD cents. Unknown items never produce a pass."""
from dataclasses import dataclass

LIMIT = 30_000
KIT = 10_000
DAC = 2_999
SUPPLY = 2_495
STORAGE = 795
FAN = 832
BASE = SUPPLY + STORAGE + FAN


@dataclass(frozen=True)
class Sample:
    name: str
    controller: int
    extras: int
    missing: str

    def subtotal(self, *, kit=KIT, fanout=0, freight=0):
        if min(kit, fanout, freight, self.controller, self.extras) < 0:
            raise ValueError("negative price")
        return kit + 2 * fanout + BASE + self.controller + self.extras + freight

    def max_kit(self, **kwargs):
        # A negative value means even a donated kit cannot fit this sample.
        return LIMIT - 1 - self.subtotal(kit=0, **kwargs)


SAMPLES = (
    Sample("CM5 Lite", 6750, 0, "carrier prototype, regulators"),
    Sample("CM4 Lite", 4125, 3850, "slot adaptation"),
    Sample("CM4 custom", 4125, 0, "carrier prototype, regulators"),
    Sample("Pi 5", 4500, 1299, "5 V conversion, possible lane remap"),
)


if __name__ == "__main__":
    for s in SAMPLES:
        print(s.name, "USD cents, incomplete", "with fanouts", s.subtotal(fanout=DAC),
              "without", s.subtotal(), "max kit", s.max_kit(),
              "also missing", s.missing)
