> Historical $200 study. See the [current $300 design](silicom-300.md).

# Purchase screen and closest sampled configuration

Snapshot 2026-12-25. USD for one build. No purchases. **None of the sampled configurations qualifies.** These are partial bills for specific combinations. Prices are observations, not universal component minima. Only subtract a priced item if its function is covered elsewhere.

## Lowest subtotal among the sampled PCIe adapter combinations

A Raspberry Pi 5 1 GB managing one Silicom card over PCIe x1 has the lowest subtotal among the configurations with a separately priced PCIe adapter or IO board. It targets eight independent lanes with the [modeled list](simulation.md), a horizontal card in 2U and a locally managed OpenWrt controller. No complete driver, measured power, mechanical assembly or validated port count exists. Do not buy this combination on the basis of the calculation.

| Component | Count | Extended USD |
|---|---:|---:|
| [PE3100G2DQIRM-QX4 kit](https://www.ebay.com/itm/166169704237) | 1 | 100.00 |
| [Mellanox MCP7F00-A02AR 2.5 m breakout](https://www.ebay.com/itm/327105210918) | 2 | 59.98 |
| [Pi 5 1 GB, product brief p. 3](https://pip-assets.raspberrypi.com/categories/892-raspberry-pi-5/documents/RP-008348-DS-6-raspberry-pi-5-product-brief.pdf) | 1 | 45.00 |
| [Waveshare PCIe x1 board C](https://www.waveshare.com/product/raspberry-pi/hats/interface-power/pcie-to-pcie-x1-board-c.htm) | 1 | 12.99 |
| [12 V 5 A brick](https://www.adafruit.com/product/352) | 1 | 24.95 |
| [16 GB microSD](https://www.pishop.us/product/sandisk-edge-16gb-microsd-card-a1-u1-class-10-blank/) | 1 | 7.95 |
| [Sunon MF40201VX-1000U-G99](https://www.digikey.com/en/products/detail/sunon-fans/MF40201VX-1000U-G99/7927784) | 1 | 8.32 |
| **Incomplete subtotal** | | **259.19** |

The kit showed two available, the cable more than ten with free standard shipping. Confirm actual checkout and coding. The kit's displayed $20.34 freight would raise the subtotal to $279.53. Neither figure includes tax, other delivery, 5 V conversion, rack hardware, case, fasteners, duct, wiring, additional riser or test fixtures. The adapter accepts a long card mechanically. Its slot power, clocking, reset and connection to PEP6 are unproven. The fan is a cost example pending duct pressure and velocity testing. An adapter's rated output cannot establish wall draw. At 85% assumed efficiency and the conservative 35.28 W card scenario, only 15.72 W DC remains for the host, fan and downstream losses. See [power discrepancy](screen.md).

## Sensitivity to architecture

Run `git show 135c744:tools/budget.py | python3 -B` to reproduce prices in cents. Columns omit all unknowns above. Maximum kit price assumes every missing cost and freight is zero and caps spend at $199.99.

| Controller and adapter | With two breakouts | No cables | Maximum kit with breakouts |
|---|---:|---:|---:|
| Pi 5 and Waveshare | $259.19 | $199.21 | $40.80 |
| [CM5 Lite CM5002000](https://pip-assets.raspberrypi.com/categories/944-raspberry-pi-compute-module-5/documents/RP-008181-DS-12-cm5-product-brief.pdf), $67.50 before carrier | $268.70 | $208.72 | $31.29 |
| [CM4 Lite CM4001000](https://pip-assets.raspberrypi.com/categories/634-raspberry-pi-compute-module-4/documents/RP-008169-DS-4-cm4-product-brief.pdf), $41.25 plus [CM4IO](https://www.pishop.us/product/raspberry-pi-compute-module-cm4io-board/) $38.50 | $280.95 | $220.97 | $19.04 |
| CM4 Lite before custom carrier | $242.45 | $182.47 | $57.54 |

The custom CM4 subtotal is $16.74 below the Pi 5 subtotal before fabrication, connectors, regulation, assembly and prototype delivery. Even excluding both cables, the displayed kit freight brings that CM4 scenario to $202.81 before the carrier. Neither custom design has a priced prototype, so neither can be ranked as a complete build. The Pi 5 without cables leaves at most $0.78, already erased by the displayed kit shipping. A cheaper donor or integrated host could change this comparison. With the observed kit and fanouts alone the entire balance for host, power, cooling and chassis is $40.01, or $19.67 after the displayed kit freight. The sampled brick alone exceeds the latter.

## Other market observations

* [CRS504 listing](https://www.ebay.com/itm/168935662408) at $675 before breakout exceeds the limit. This is the closest documented low-power turnkey breakout reference in this sample. [MikroTik](https://mikrotik.com/product/crs504_4xq_in) specifies RouterOS, 16 possible breakout links, 44 mm height and 41 W maximum. Two fanouts for eight endpoints give $734.98 before delivery, subject to compatibility.
* [Dell S5212F-ON](https://www.ebay.com/itm/336804226028) at $990 sold and [SN2010](https://www.ebay.com/itm/287497174260) at $1,995 out of stock are historical comparisons only.
* [Celestica DX010 listing snapshot](https://www.ebay.com/sch/i.html?_nkw=100gbe+switch&_sacat=0&_sop=12) at $199.99 consumes every cent before the first fanout. The search result is volatile. Even granting compatible breakout, this offer plus the sampled pair reaches $259.97. No 60 W claim.
* A new [XCKU3P-1FFVD900E](https://www.digikey.com/en/products/detail/xilinx-inc/XCKU3P-1FFVD900E/122-2038-ND/7219007) at $1,558.75 fails on device cost alone before testing lane suitability. This does not generalize to salvaged FPGA boards.

This screen excludes the listed combinations. It does not close the search for alternative surplus hardware or establish a working runner-up.
