# Expanded 25 GbE hardware comparison

The integrated designs below use preliminary budget and power estimates. The [dedicated enclosure plan](enclosure.md) supersedes those estimates for R2T7N at $291.88 including provisional tax and 47.2 W modeled typical input.

US research snapshot 2026-12-25. **No purchase cleared every gate.** The [integrated Atom switch](atom.md) is the best development candidate for multimode fiber. Retain the [Pi design](silicom-300.md) for passive copper. Neither is bench-qualified. The least expensive complete switch observed here was the $184.99 DX010, with much worse observed power than the target.

The limits are eight independent 25 GbE ports switched in hardware, locally manageable, strictly under $300 delivered excluding external breakouts, at most 60 W at input, ≤2U and strictly quieter than the user's R740 with HP fans at 30%. Any failed constraint removes an offer from consideration. Missing proof is a hold. Prices are single-build observations, including full minimum lots. They do not guarantee checkout, condition or software entitlements. The provisional ZIP 10001 comparison uses [8.875%](https://portal.311.nyc.gov/article/?kanumber=KA-01675) on the entire estimated amount. The pre-tax cap is $275.54 under single-rounding assumptions. Other destinations may change the result.

## Plausible cost, including surplus

| Candidate | Before tax | NYC scenario | Finding |
|---|---:|---:|---|
| [Dell 0891G5](https://www.ebay.com/itm/136290231644) integrated OEM | $204.88 | $223.06 | Cheapest modeled DIY configuration. No bracket, uncertain revision, no returns. Assumes same installation costs. |
| [Dell R2T7N](https://www.ebay.com/itm/133528614500) integrated OEM | $233.23 | $253.93 | Preferred test candidate. Eight optical links in controller model, quiet 2U concept, 46.02 W estimated typical. [Details and unresolved gates](atom.md). |
| [Celestica Seastone DX010](https://www.ebay.com/itm/227344556431) | $184.99 | $201.41 | [Owner telemetry](https://www.reddit.com/r/homelab/comments/n5opo2/comment/hj0yz0w/) shows 160.50 W input, 143.75 W DC and fans over 12,000 RPM. That operating point fails. No qualifying low-power profile found. |
| [Cisco Nexus 3232C](https://www.ebay.com/itm/227425629869) | $225 | $244.97 | [Cisco](https://www.cisco.com/c/en/us/products/collateral/switches/nexus-3232c-switch/datasheet-c78-734883.html) supports 4×25 per cage, 205 W typical, 66.1 dBA sound power at 40% duty. No qualifying reduced profile. Sound power cannot be directly compared to closet sound pressure. Verify NX-OS rights on resale. |
| [Quanta T4048-IX8](https://www.ebay.com/itm/377758993561) | $268.92 | $292.79 | $250 plus $18.92 [sample freight](https://www.ebay.com/sch/i.html?_nkw=qsfp28+switch). Dented ports and wiped OS, ONIE only. No verified 60 W or quiet profile. $7.20 left for repairs, hardware and delivery changes. |
| [PE3100G2DQIRM-QX4](https://www.ebay.com/itm/166169704237) + Pi 5 | $285.59 | $310.94 | $30 assumed prototype, single-lane management unproven. Original fan lacks acoustic qualification. Under this tax assumption adapter spend must drop to ≤$19.95 with zero other changes. |
| Same kit + [Dell R630](https://www.ebay.com/itm/236831238368) | ≥$345.34 | ≥$375.99 | $115 server plus $110 displayed server freight and $120.34 kit delivered. [BIOS](https://i.dell.com/sites/csdocuments/merchandizing_docs/ja/poweredge-r630-owners-manual-en-us-180912.pdf#page=62) offers x8+x8 on eligible x16 slots. Verify installed riser. Missing RAM, storage, and rails. Even at 90% efficiency and 35.28 W card, only 18.72 W DC remains for both Xeons, board, memory, fans and drives. No credible power or noise pass. |

Complete-switch rows assume included rack hardware, licenses and zero unsampled shipping for screening. Confirm before ranking. The R630 addresses PCIe topology only. A [Supermicro X10SDV-4C-TLN2F](https://www.ebay.com/itm/146702138316) at $220 plus the $100 card already exceeds budget. An [X470 Taichi Ultimate](https://www.ebay.com/itm/277751929465) at $149.99 plus kit and freight leaves $5.21 pre-tax for CPU, RAM, power, storage and mounting. Two separate x8 slots would also need correct single-edge routing. The [CM4 and CM5 options](budget.md) retain the Pi management problem. A cheaper carrier alone cannot establish cold boot.

## Software checks on the surplus switches

Run `python3 -B -m tools.sonic_map DIRECTORY` using the eight pinned files and names in [CI](../.github/workflows/simulation.yml). This reads data only. SONiC is the candidate NOS with hardware switching through the vendor SAI. Verify exact ONIE identity, hardware revision, compatible licensed ASIC libraries and bootable image. ONIE alone is an installer.

* [DX010](https://github.com/sonic-net/sonic-buildimage/tree/cbd805516d447590cbfaa934ee0a444a66673b2f/device/celestica/x86_64-cel_seastone-r0) — all 128 lane IDs unique. The 25-50 SKU agrees across platform, hardware SKU, static ports and Broadcom flex map. 96 single 25G and 16 dual-lane 50G interfaces. Select Ethernet0–7, cages 1–2, lanes 65–72. SAI must actually transition the initial aggregate groups. A pair of [QSFP28 fanouts](https://www.ebay.com/itm/327105210918) is a candidate pending coding and FEC checks.
* [Quanta IX8](https://github.com/sonic-net/sonic-buildimage/tree/cbd805516d447590cbfaa934ee0a444a66673b2f/device/quanta/x86_64-quanta_ix8_rglbmc-r0/Quanta-IX8-56X) — 48 native 25G ports plus eight 100G groups. Ethernet0–7 map to 60,59,58,57,64,63,62,61. Port and ASIC definitions agree. Check the rglbmc platform identity, damaged cages and connector grounds before relying on this SKU.
* [Dell Z9100](https://github.com/sonic-net/sonic-buildimage/blob/cbd805516d447590cbfaa934ee0a444a66673b2f/device/dell/x86_64-dell_z9100_c2538-r0/platform.json) — all 32 cages advertise 4×25 in the platform data. The [sample](https://www.ebay.com/itm/128266857088) at $299.99 cannot absorb tax or freight. [Dell](https://i.dell.com/sites/doccontent/shared-content/data-sheets/en/Documents/Dell-Networking-Z9100-spec-sheet.pdf#page=3) specifies 605 W maximum.

These checks verify configuration consistency. No software test here measures physical media, damaged connectors, boot success, wall input or closet acoustics. Neither a high PSU rating nor high typical power proves the minimum. There is no supporting evidence for a sub-60 W conversion. Fan swaps would need thermal, tachometer, startup and new cost validation.

## Low-power and other complete-switch offers

Price alone screens these examples out before acoustic qualification. Product maxima are published ratings. Prices span used listings and retail. None is a market-wide floor.

| Model | Sample price | Relevant evidence |
|---|---:|---|
| [MikroTik CRS504](https://www.ebay.com/itm/168935662408) | $675 | [RouterOS, 16 possible fanout endpoints, 41 W maximum](https://mikrotik.com/product/crs504_4xq_in). Best compact breakout reference in this screen. |
| [MikroTik CRS510](https://mikrotik.com/product/crs510_8xs_2xq_in) | $999 suggested | [Eight native SFP28, 51 W maximum](https://cdn.mikrotik.com/web-assets/product_files/CRS510-8XS-2XQ-IN_230826.pdf). |
| [QNAP QSW-M5216-1T](https://store.qnap.com/qsw-m5216-1t-us.html) | $1,299 | [16 native, 32.602 W maximum](https://www.qnap.com/en/product/qsw-m5216-1t/specs/hardware/QSW-M5216-1T.pdf). Attractive power if sourced surplus. |
| [QNAP QSW-M7308R-4X](https://store.qnap.com/qsw-m7308r-4x-us.html) | $1,299 | [Eight native, 55.153 W maximum](https://www.qnap.com/en-us/product/qsw-m7308r-4x/specs/hardware/QSW-M7308R-4X.pdf). |
| [Mellanox SN2010](https://www.ebay.com/sch/i.html?_nkw=mellanox+sn2010) | $1,995 observed | [18 native, 57 W typical](https://network.nvidia.com/sites/default/files/doc-2020/pb-sn2010.pdf), peak unresolved. |
| [Cisco 93180YC-EX](https://www.ebay.com/itm/127814042514), [Dell S5148F](https://www.ebay.com/itm/186643600827), [S5212F](https://www.ebay.com/itm/206188137166) | $569 / $750 / $999.99 | Native SFP28 offers. |
| [Juniper QFX5200](https://www.ebay.com/itm/800264454328), [Quanta T7032](https://www.ebay.com/itm/267603235474), [Edgecore AS7712](https://www.ebay.com/itm/296642057885) | $649.99 / $799.95 / $1,795 | 100G breakout leads. |
| [Mellanox SN2700](https://www.ebay.com/itm/397156319127), [Arista 7060CX](https://www.ebay.com/itm/377177280521), [Ubiquiti Pro XG Aggregation](https://store.ui.com/us/en/products/usw-pro-xg-aggregation) | $1,450 / $1,995 / $2,499 | Price fails before accessories. |

## NIC, FPGA and multi-device alternatives

* [ConnectX-5 MCX516A-CDAT](https://forums.developer.nvidia.com/t/port-splitting-100g-to-4x25g-support-on-connectx-5-mcx516a-cdat/360776) lacks supported adapter split mode. Two cages alone do not provide eight MACs.
* [Intel E810-CQDA2](https://www.ebay.com/itm/267644244048) at $219 has [reported EPCT options](https://community.intel.com/t5/Ethernet-Products/E810-Certain-port-breakout-options-not-available/m-p/1566549) with four 25G endpoints on one cage or two per cage. This evidence applies to that firmware configuration. The [Linux driver](https://github.com/torvalds/linux/blob/a79543c10b2022bbe6bc557a4c2f945f3b959e9e/drivers/net/ethernet/intel/ice/ice_eswitch_br.c#L1102-L1140) handles representors and PF uplinks. No evidence here for eight independent physical ports with cross-PF hardware learning. [E830-CQDA2](https://www.ebay.com/itm/336916517436) at $469.96 fails cost outright.
* [FPGA PAC N3000](https://www.ebay.com/itm/358019321916) at $249 supports [two 25G per cage or four on A with B disabled](https://www.intel.com/programmable/technical-pdfs/683260.pdf#page=10). A different bitstream alone cannot be assumed to provide eight supported external links. The [$60 VCU1525](https://www.ebay.com/itm/146864929375) sold out. A [replacement listing](https://www.ebay.com/itm/117017468300) was $2,499.99. No qualifying dual-cage programmable board and toolchain found within the full budget.
* A connected tree of n devices with p usable ports each exposes at most np−2(n−1) endpoints if it uses only those ports for interconnect. Four dual-port cards yield two. Two four-port devices yield six. Three four-port devices yield eight but have a 25G inter-device bottleneck and cost $657 using the sampled E810 or $747 using the PAC. A distinct internal switching fabric could change the bound. CPU bridging violates the forwarding requirement.

For a new offer, first check delivered price, port topology and management software. Then require [matched acoustics and thermals](atom.md#closet-test) and the [full forwarding tests](../README.md#verification-before-recommending-a-build). Unobserved surplus lots and future hardware remain outside this sample.
