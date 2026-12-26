> Historical $200 study. See the [current $300 design](silicom-300.md).

# Initial architecture screen

Research snapshot, 2026-12-25. Prices are observed USD listings, subject to stock, location and checkout. No hardware tested or ordered. The supplied handoff supplies hypotheses. Its suggested initial purchase and physical tests are deferred pending feasibility.

## Silicom PE3100G2DQIRM-QX4

Use one FM10840 for eight independent external MACs if both QSFP28 cages can split concurrently. Treat VLAN functions and near-wire-rate as handoff design targets, separate from hard eligibility. Target near-wire-rate across every pair. Run the controller locally under OpenWrt with out-of-band management. Require VLAN-aware hardware FDB, tagged trunks, PVID access ports, isolated flooding, persistent policy and per-lane telemetry. Do not depend on a cloud service.

The [RDIF guide §1.4.3 figure](https://device.report/m/bfabb649fb8c000718bb5f9223bbc300e4ab8abf9f5e824ce65a7bc43db20789.pdf#page=7) shows P3/P4 on SlimSAS (PEP0/2), P5/P6 on the edge (PEP4/6), P6 for management. The prose names FM10820 where the figure names FM10840. Verify IDs on the actual board. P6 is a guide label, not a PCI function number. The drawing does not identify which edge lanes reach it.

The [board data sheet pp. 2, 5](https://www.silicom-usa.com/wp-content/uploads/2018/11/PE3100G2DQIRM-Content-Director-Server-Adapter.pdf) specifies x8+x8 on an x16 edge. Mount the 167.65 by 111.15 mm board horizontally in either rack height. Verify riser, bracket, heatsink, fan duct and DAC bend clearance before CAD signoff. The printed airflow unit is “200FLM”. Confirm the intended local velocity and test at the heatsink with the lid fitted. The SR4 entry says 29.52 W but 2.94 A at 12 V implies 35.28 W. At an illustrative 85% conversion efficiency the DC budget is 51 W, leaving 15.72 W at that higher figure for everything else. Neither figure bounds DAC operation or peak load.

### Price sensitivity

| Item | Quantity | Unit | Extended |
|---|---:|---:|---:|
| [Used kit](https://www.ebay.com/itm/166169704237) | 1 | $100 | $100 |
| [MCP7F00-A01A fanout](https://www.ebay.com/itm/205395686628) | 2 | $34.99 | $69.98 |

The $169.98 subtotal leaves strictly less than $30.02 for all other items. The displayed $20.34 kit freight and a single $9.35 cable freight charge would leave at most $0.32 spendable before taxes, host, power, cooling, riser and chassis. This is a sensitivity case, not a combined destination quote. Check availability for two cables and actual length/coding. The [$88 card](https://www.ebay.com/itm/257006928476) was sold out. As a hypothetical sourcing target only, with a $100 kit and $60 for all other non-cable costs, each fanout must cost **under $20** delivered. Excluding both mandatory fanouts for sensitivity only leaves strictly less than $100 before kit freight. Stock for two and combined freight remain unverified. Host, riser, PSU, cooling, rack and any required test fixtures remain unpriced. Seek cheaper surplus combinations.

### Bring-up gates

1. Use an isolated x86 test fixture supporting two x8 roots at the edge and two further paths through PE316IRM if required. Inventory PCI topology, subsystem IDs, BAR sizes and negotiated links without manual device programming (PCI enumeration can write configuration). Map management by documented device identity and topology, never enumeration order.
2. Audit the [proposed DPDK implementation](https://mails.dpdk.org/archives/dev/2019-December/153177.html) before reuse. In this v2 proposal, fm10k_switch_dpdk_cfg_check rejects an absent master PF. The default mapping loop appears to reuse a stale port pointer. Test explicit PF maps and audit the newer revision before porting. This check establishes neither sufficiency of one PF nor a minimum lane width. Its QXSL4 board case and EPL scheduling do not by themselves prove exact QX4 support. Resolve board ID, firmware licensing, switch reset, port mode and PF assumptions before enabling transmit. No code imported.
3. With external peers isolated, require eight distinct link states and MAC counters. Unplug one lane at a time, check FEC and siblings. Start with forwarding disabled, install static VLAN membership and FDB, enable only tested ports. Confirm same-cage and cross-cage transfers with PCIe counters. Test forbidden traffic during cold boot, reset and daemon failure. Disconnect peers on any leakage and recover by isolated cold boot.
4. Verify the handoff's proposed MAC notification FIFO against Intel document 333497 §5.7.7.7.2 before implementation. If confirmed, reconcile moves, aging and overflow in software, leaving learned forwarding in silicon. Test duplicate MACs in distinct FIDs. No claim of native Linux bridge offload.
5. Remove auxiliary paths first, then retain only the verified PEP6 management path, then reduce width one step at a time with powered, mapped fixtures. Repeat cold boot, learning, isolation and load tests after each change. A CM5 carrier remains speculative until the minimum topology is demonstrated and prototype cost included.

## Comparators

* [CRS504](https://mikrotik.com/product/crs504_4xq_in) supports 16 breakout links, 41 W published maximum, $799 suggested before fanouts. [CRS510](https://mikrotik.com/product/crs510_8xs_2xq_in) has eight native sockets, $999 suggested. Both exceed budget at list. Used pricing remains separate.
* [SN2010](https://network.nvidia.com/sites/default/files/doc-2020/pb-sn2010.pdf) has 18 native endpoints. 57 W typical with passive cabling leaves just 3 W nominal margin and does not establish a maximum. Seek a measured eight-port configuration and used price.
* Four ordinary dual-port NICs lack a demonstrated hardware path between cards. Require evidence of a cross-card switching fabric before spending the host budget.

Before qualification require exact-board concurrent breakout, a legally obtainable controller stack running on OpenWrt or equivalent, hardware FDB tests and whole-unit power measurements. No qualifying build yet. These samples do not exclude cheaper cards, surplus switches, alternate cable sourcing or a custom design.
