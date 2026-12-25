# Eight-port simulation results

Run `python3 -B -m unittest discover -s tests -v` at the project root. The [model](../tools/fabric.py) is an executable reference for a replacement controller. It does not execute the Silicom driver, program a board or emulate the SerDes. The [source audit](controller.md) identifies why the unmodified proposal cannot use this schedule.

## Candidate schedule

Based on [Intel 333497-002](https://cdrdv2-public.intel.com/333497/ethernet-multi-host-controller-fm10000-family-datasheet.pdf), pp. 62–65 and 595–596. Reserve logical 8–15 for external ports, avoiding the proposal's PEP logical IDs. Use identical RX and TX schedules. No host packet probes are included. This assumes register-only management and excludes control packets needing host queues.

| Cycles | First | Second | Third | Fourth |
|---|---|---|---|---|
| 0–3 | implicit idle | physical 4 → logical 8 | 28 → 12 | idle |
| 4–7 | idle | 5 → 9 | 29 → 13 | idle |
| 8–11 | idle | 6 → 10 | 30 → 14 | idle |
| 12–15 | idle | 7 → 11 | 31 → 15 | idle |

The 15 programmed words have last index 14, Quad clear and simulated page-zero control 0x1c839. Each quad is probed every four clocks, each lane every sixteen including wraparound. At 675 MHz each lane gets 42.1875 million probes/s. A 64-byte frame plus 20 bytes overhead at 25 Gb/s with 200 ppm overspeed needs 37.21 million probes/s. Minimum modeled clock is 595,357,143 Hz. The conservative longest-gap rule also rejects an average-rate-compliant schedule with 75 cycles between probes.

## Exercised behavior

* Checked demand for every integer frame size 64–9,216 bytes, rounding up to 192-byte segments. Tested corrupt lists, including a two-entry quad-mode representation, missing lanes and wraparound violations.
* Simulated eight synchronized sources for each of 16 schedule offsets. Each emits 512 minimum frames then four repetitions of 192, 193, 385, 1518 and 9216 bytes. Segments enter at 192-byte boundaries and frame end. Peak input queue was two segments per lane against four available at 600, 675, 699.405 (rounded) and 980 MHz. The validator rejects 500 MHz. The separate whole-frame batch model tests a deliberately slower 19-cycle service period. No downstream stalls, contention, extra switch tags or clock drift beyond the fixed overspeed are modeled.
* Checked all 40,320 permutations of eight learned unicast destinations, suppressing same-port transmission. These are sequential policy lookups. Separate tests cover disabled forwarding, forbidden tags, unknown destinations, VLAN-scoped duplicate addresses and moves. The ideal bridge installs immediately. A separate FIFO test exercises per-port limits, global overflow and drain order. Integration of asynchronous learning, hardware table placement and recovery remains open.

## Limits on the conclusion

The proposed list can service the modeled external demand. Intel table 1-1 lists 980 MHz, §5.4 uses 675 MHz and page 662 documents a roughly 699.4 MHz default. The [patch clock calculation](https://mails.dpdk.org/archives/dev/2020-March/160463.html) omits the output divider and factor of two in the programmable case (Intel p. 49). Verify actual PLL lock, mux, selection and dividers. Page 62 reports a 129 Gb/s ingress crossbar despite a 400 Gb/s Ethernet rating on page 13. One 192-byte segment per 675 MHz cycle gives 129.6 **GB/s** of theoretical transfer capacity. A unit error is plausible but unconfirmed. A literal aggregate 129 Gb/s limit would preclude sustained 200 Gb/s ingress for large frames. Do not infer measured throughput or peer interoperability from these tests.

The [asynchronous learning experiment](learning.md) adds finite table placement, aging, delayed moves and overload tests.
