# Can a single PCIe lane manage eight switch ports?

**No demonstrated path yet.** The March 2020 Silicom v3 proposal cannot deliver the target by changing speed and PF count alone. A one-lane controller is still worth evaluating if a powered adapter can reach the management endpoint. Do not commit to a carrier PCB on this evidence.

## Source trace

This audit covers the [March 20 series](https://mails.dpdk.org/archives/dev/2020-March/160459.html), independent of the earlier v2 patch and later community modifications. The public archive contains BSD-3-Clause file headers. No vendor code or firmware is included. Verify the rights and revision of the embedded SPICO images separately before distributing any port.

1. [Definitions](https://mails.dpdk.org/archives/dev/2020-March/160460.html) and [device table and configuration](https://mails.dpdk.org/archives/dev/2020-March/160462.html). The QXSL4 symbol covers QX4, QS4 and QL4. The expected PCI pair is 8086:15a4, subsystem 1374:01c2. The descriptor has two external ports at 100G, two external port logic blocks (EPLs) and four PCIe endpoints (PEPs). Confirm the exact SKU from the label. The generated four-PEP profile requests four physical functions (PFs).
2. [Device initialization](https://mails.dpdk.org/archives/dev/2020-March/160464.html). For a PF, the software tests FM10K_CTRL_BAR4_ALLOWED in FM10K_CTRL to identify management access. A PCI address or a BAR size alone cannot prove this.
3. [Switch startup](https://mails.dpdk.org/archives/dev/2020-March/160463.html). fm10k_switch_dpdk_port_start checks a nonzero PF maximum and equality between registered and configured PF counts. Registration can return success without starting the switch. The subsequent configuration check requires a master. A one-PF configuration could reach this gate with the master alone. It still has four possible PEP indices. Registration derives indices from the last MAC octet and the maximum PF count, putting the master at index three. Check all PF maps, absent endpoint handling and mailbox dependencies before trying reduced wiring. Never equate four PFs with four PCIe lanes.
4. [External port construction](https://mails.dpdk.org/archives/dev/2020-March/160461.html). The speed case for 25 selects one lane. The two-port descriptor divided by two EPLs yields one port per EPL. The index quotient and remainder select lane zero in each cage. The desired eight-port model would yield lanes 0–3 on each EPL. The configuration array ext_port_map uses FM10K_SW_EXT_PORTS_MAX = 4. Increasing only the descriptor count risks out-of-bounds access. Audit every logical and physical port map, GLORT, scheduler, interrupt, counter and flood mask before enabling eight ports. Test all 56 distinct ordered pairs.
5. Hardware flow actions in the proposal do not establish a learning bridge. Require forwarding lookups, independent VLAN membership and MAC moves without sending ordinary traffic through host queues. Require an OpenWrt build and boot test before accepting the controller.

## Read-only inventory on an isolated Linux fixture

Run `python3 tools/inventory.py` as an ordinary user. It reads PCI ID and negotiated link metadata from sysfs and reports resolved topology paths. No BAR mapping, configuration writes, driver binding or network access. Exit 0 means at least one matching function, 1 means none, 2 means an input error. Missing optional link files are null. Do not infer that multiple matches share a board or that one match proves reduced-width startup. Collect results after each cold boot in the [bring-up sequence](screen.md).

Run `python3 -B -m unittest discover -s tests -v` against synthetic directories. The tests do not require PCI hardware. No live machine was inventoried.

## Silicon evidence and design consequences

[Intel 333497-002 rev 2.1](https://cdrdv2-public.intel.com/333497/ethernet-multi-host-controller-fm10000-family-datasheet.pdf) resolves three handoff questions.

* Pages 201–204 document x1, x2, x4 and x8 at Gen1–3 and restrictions on lane reversal. A host with x1 is a valid silicon experiment. Establish the board edge pinout, clock, reset and power first. A simple riser could reach the wrong PEP.
* Page 222 rules out management from a VF. Page 222 describes a warm-reset default, but pages 212, 254 and 670 describe preserved state, EEPROM reload and a cold-reset default. Never assume warm reset grants access. The permission bit by itself cannot identify a unique connector. Correlate it with board topology and configuration. No live BAR access is implemented here.
* Pages 132 and 137–139 confirm software-assisted learning. Hardware reports source misses and moves, and exposes usage bits for aging. Use a distinct forwarding domain per isolated VLAN. The 512-position FIFO holds 511 events. With per-port limits raised sufficiently, event 512 without intervening reads is dropped and raises overflow. At 297.62 million frames/s an adversarial all-miss stream could exhaust 511 slots in about 1.72 microseconds if each frame generates a notification. At the default per-port watermark of ten (p. 532), eight equally busy ports can instead hit their quotas at 80 events in 0.269 microseconds. Test quota exhaustion separately. This is a stress calculation, not a measured event rate. On overflow treat learned state as stale, preserve static policy, block affected forwarding while invalidating dynamic state and draining events, then relearn within VLAN bounds. Verify recovery under repeated overflow before accepting a small controller.

### Can a cheaper controller bypass PCIe?

Intel §§9.4 and 11.25.2.45 describe an I²C target enabled by default at 7-bit address 0x40 with global register access. This would allow a very inexpensive Linux SBC in principle. There are three unresolved obstacles.

* No verified route from this board's external pins to that bus. Verify the schematic, pull-ups, voltage, power sequencing and clock source first. Do not assume the slot SMBus is connected.
* The [v3 I²C initialization](https://mails.dpdk.org/archives/dev/2020-March/160460.html) clears the target enable bit. Porting that sequence unchanged could disconnect the controller. Determine actual state after board initialization and how to share the bus with module management.
* At 400 kHz, 16 bytes plus ACK clocks alone take 360 microseconds. This caps even idealized 16-byte event transfers below 2,778/s before addressing, status reads or table writes. Intel §11.12.2.2 advances the FIFO on reading the upper 64 bits. Establish coherent access over 32-bit word transfers and safe recovery after a partial read. No throughput guarantee follows from register visibility.

Keep this path conditional on board documentation. The design cannot rely on an unverified solder modification or remove PCIe clock and power costs by assumption.

## Required changes before lab traffic

The Extra High review identified additional constraints, checked against the linked March patches.

| Area | v3 behavior | Required replacement |
|---|---|---|
| Port map | Patch 3 defines two fm10k_epl_port_map elements. Patch 4 indexes one per external port during attach. | Prevent index 2 and higher on that array. Allocate eight independent logical ports with distinct GLORTs and no PEP collisions. |
| Scheduler | Patch 4 hardcodes QUAD_ON for both EPL slots even at 25G. fm10k_switch_determine_epls selects EPL 1 and 7. | Model eight independent slots with Quad cleared for RX and TX (Intel p. 595). Predicted physical indices are 4–7 and 28–31. Verify lane order and per-port bandwidth experimentally. |
| Cage reset | Patch 2 selects the first expander for port zero and the second for all others. | Own reset and low-power signals per cage. Confirm a sibling link survives a single lane flap. |
| Isolation | Patch 4 disables learning and ingress filtering, populates every VLAN with all configured ports and forwards on MST0. Patch 3 includes PF-directed flow rules. | Start with external forwarding blocked. Remove host redirects, configure ingress and egress membership, FIDs, learning and flood masks, read back and verify before releasing any port. Test a failed configuration mid-update. |

These are software blockers for the audited version. They do not establish a silicon limit or describe every fork.

## First interoperability gate

Intel pages 299, 302 and 834 allow four independent lanes per EPL but classify the single-lane 25G mode as non-standard. The 25.78125 Gb/s line rate alone does not establish compatibility. Patch 4's 25G case selects 100GBASE-R with independent lanes, conflicting with the four-lane requirement in §11.3.3.6. Investigate the alternative 25.78125 Gb/s 10GBASE-R mode described on page 312. Require repeatable link training, matching peer FEC settings, clean error counters and bidirectional frame delivery on one lane, then all eight simultaneously. Reject this board for a one-shot build until that evidence exists.

The four-PEP descriptor forces PEP6 and interrupt mask 0x7f in patch 4 independently of the configured PF count. Rework interrupt routing and prove readiness with absent PEPs. Patch 5 requires BAR0 and BAR4 mappings for PFs. Record BAR lengths and MSI-X availability separately from the inventory tool before attempting initialization.
