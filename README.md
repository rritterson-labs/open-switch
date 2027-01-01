# open-switch

[PoE revision and internal patch panel](docs/poe-panel.md) · [1U and 2U layouts](docs/poe-layouts.pdf) · [PoE budget](docs/poe-bom.xlsx)

[Earlier AC enclosure plan and budget](docs/enclosure.md) · [Drawing](docs/enclosure-plan.pdf) · [Editable BOM](docs/enclosure-bom.xlsx)

**Current target** — eight simultaneous hardware-switched 25 GbE links on any purchasable hardware, under $300 delivered excluding external breakout cables, at most 60 W and 2U, quieter than an R740 with HP fans at 30%. See the [market comparison](docs/market.md), [integrated Atom candidate](docs/atom.md) and [earlier Silicom/Pi design](docs/silicom-300.md). No build has qualified.

## Acceptance criteria

* Count independent external 25 GbE Ethernet interfaces. Report native sockets separately from breakouts. A breakout counts only with evidence of concurrent operation in the target OS and a documented fanout choice. Exclude internal links and management.
* Identify a bootable switch or router OS, its license, the board support and the driver or SDK that programs the forwarding hardware. Establish learned L2 forwarding between every pair of ports, including across chips, without host forwarding. A NIC with virtual switching alone is insufficient.
* Budget one working unit in USD. Include boards, controller, storage, licenses, PSU, cooling, rack hardware, enclosure, adapters, mandatory internal cabling, fabrication minimums, assembly, tooling specific to the build, prototype costs and delivery. Track taxes and destination assumptions separately. Do not amortize over a production run. Exclude breakout cables from switch cost and show the all-in amount separately for mandatory internal fanouts once quoted. Include their local electrical load.
* Require at most 60 W at the system input with all claimed links active, including conversion losses, cooling and installed local modules. Record media, load, ambient and peak separately. Typical draw alone cannot qualify. Verify rack fit within 2U including mounts and airflow, prefer 1U.
* Require closet operation strictly quieter than the reference R740 with HP fans at 30%. Compare complete systems at matched distance, ambient and placement. See the [measurement protocol](docs/atom.md#closet-test).
* Rank qualifying options by total price, power, port count then size. Keep alternatives and explain trade-offs, especially large power penalties for small savings.

## Verification before recommending a build

1. Record dated, orderable single-unit sources and exact revisions. Flag missing data as unknown. Distinguish excluded listings from infeasible architectures.
2. Trace each lane from silicon to connector. Check SerDes mode, clocks, FEC, EEPROM access, reset, firmware and thermal limits. For custom boards require stackup, routing constraints, power sequencing, mechanical clearances, DRC and fabrication quotes.
3. On a candidate, cold boot and persist configuration, check negotiated speed and error counters, and verify MAC learning and isolation with port counters and CPU path instrumentation. Sweep ordered pairs, then run simultaneous bidirectional traffic at minimum and full frame sizes. Report throughput and loss separately from offload. Eight full-rate links imply 200 Gb/s ingress and 200 Gb/s egress. At 64 bytes per frame plus 20 bytes of preamble and interframe overhead this is 297.62 million frames/s aggregate ingress. Record wall power and temperatures through thermal equilibrium.
4. Keep documentary evidence, simulation and bench results distinct. Review criteria, candidate elimination and final recommendation independently at each milestone.

## Interpretation and evidence limits

Publish reproducible integration instructions and editable sources for original hardware and software. Report vendor hardware documentation, OS license, driver source, SDK access and firmware redistribution separately. Given RouterOS is allowed, proprietary dependencies can qualify if an individual builder can legally obtain and use them. Identify any closed components explicitly.

Require simultaneous links and hardware forwarding. Report oversubscription and worst cross-chip cut capacity, with nonblocking performance preferred. No minimum packet rate was specified.

Shipping destination, taxes and startup treatment are provisional screening assumptions. Flag results that depend on them for separate evaluation. Use a provisional US destination (ZIP 10001) for comparable shipping quotes. Require a delivered total including applicable taxes strictly below $300. Also report pre-tax subtotal and remaining headroom for other destinations. Screen conservatively against 60 W including startup and transients, flagging unknown peaks separately from sustained violations.

A documented pre-purchase recommendation requires evidence for every constraint and a list of remaining bench risks. Reserve bench qualification for measurements. For a no-build conclusion, cite a decisive barrier for each plausible path and separate unresolved leads from failures. Missing quotes alone cannot establish impossibility.

See the [initial architecture screen](docs/screen.md) for sources and bring-up gates.

The [controller audit and inventory tool](docs/controller.md) cover PCIe and breakout dependencies.

See [eight-port simulation results](docs/simulation.md) for the proposed schedule and its limits.

See the [historical $200 budget](docs/budget.md) for the closest sampled configurations and purchase limits.

## Repository checks

GitHub manages CodeQL through default setup. It scans Python and GitHub Actions. [Dependabot](.github/dependabot.yml) checks weekly for updates to workflow actions and the [optional document generation dependencies](tools/requirements.txt). The simulation tests use only the Python standard library.
