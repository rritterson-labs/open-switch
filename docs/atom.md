# Integrated Silicom switch with closet cooling

[Dedicated 2U enclosure plan and revised budget](enclosure.md) · [Drawing](enclosure-plan.pdf) · [Editable BOM](enclosure-bom.xlsx)

**Best engineering lead, conditional on optical peers. No order recommendation.** Dell [R2T7N](https://www.ebay.com/itm/133528614500) and [0891G5](https://www.ebay.com/itm/136290231644) appear on the [community identity list](https://github.com/Sakana-bot/pe31625g24dira-switch-stack/blob/8148bae688158f3173cdd03b474835c289f96f90/HARDWARE_IDENTITY.md). Labels alone cannot confirm the board revision. Favor the returnable R2T7N. The cheaper listing lacks a bracket and returns. Secure a VPD dump, optical connector and power header photos, SSD mounting dimensions and proof of independent startup before buying.

[Silicom](https://www.silicom-usa.com/pr/server-adapters/switch-on-nic-server-adapters/pe31625g24dira-server-adapter/) lists the PE31625G24DIRA-MPS with FM10840, Atom E3826, 2 GB, SATA M.2, dual RJ45, fixed 850 nm optics and two MPO24 connectors. A separate six-pin 12 V input supplies the board. This removes the proposed Pi connection **if** it can start outside a host. Verify cold starts with no slot, including clocks, reset, management Ethernet, boot media and recovery after AC loss. Confirm the exact pinout and current rating with the OEM before selecting a harness. Do not infer wiring from the plug shape. A required host would invalidate this bill.

## Optical and software path

Use one [MTP-24 to 12 duplex LC OM4 harness](https://resource.fs.com/mall/resource/mtpmpo-harnesses-datasheet.pdf#page=9) on MPO1. Target channel groups EPL0 and EPL1. Confirm connector gender, polish, keying and fiber map before specifying the assembly. [Hardware notes](https://github.com/KiritakeKumi/fm10k-tools/blob/85c5053358a66ed8c0ffa4896c8c777730763cfe/docs/01-hardware.md) explicitly mark channel order as assumed. Map branches by individual link and counter changes. Check fixed speed and mutual FEC support with [25GBASE-SR peers](https://resource.fs.com/mall/file/datasheet/25g-sfp28-sr.pdf), then check errors and loss with all links active. This design cannot accept passive copper DACs.

All switch optics are included on the card. The external harness is excluded as requested. Endpoint transceivers belong in servers and are separate from switch cost. Eight [sample $30 modules](https://www.ebay.com/itm/376932728797) would add $240 before delivery to a deployment lacking compatible optics. Counting them would disqualify this example. Check NIC coding and quantity.

Use Debian 13 on the Atom with local management through I211, the community fm10k UIO driver and an authorized matching Intel IES runtime. The [stack](https://github.com/Sakana-bot/pe31625g24dira-switch-stack/tree/8148bae688158f3173cdd03b474835c289f96f90) reports Debian validation on profile sil001-hw4-b0, PCI subsystem 1374:01d0. Verify exact VPD, revision, tuning, firmware, redistribution and use rights. Public runtime availability alone does not settle licensing. The [independent A11h report](https://github.com/KiritakeKumi/fm10k-tools/blob/85c5053358a66ed8c0ffa4896c8c777730763cfe/README.md) reports 10G and 100G hardware operation, leaving 25G untested. Never transplant B0 settings to an unidentified card.

### Reproduced controller behavior

Run `python3 -IB tools/atom_profile.py PATH_TO_REVIEWED_CHECKOUT/webui` with the pinned stack above. This imports third-party Python locally after checking five file hashes. It generates configuration in memory. CI runs our own simulation and reads vendor data only. No installer, runtime, driver, live device or remote commands were used in the integration test.

* Feeding the partially split switch_service/fm_platform_attributes_pe31625g24dira.cfg directly to generate_platform failed on missing EPL0 lane 0 polarity. The generator accepts webui/reference_original_6x100.cfg. These files serve different purposes.
* The generator emitted logical ports 1–8, physical lanes 0–7, all 25GBase-SR. It places the CPU on 27, PEP4. Four unused groups are modeled bonded at 40G then administratively down on 9, 13, 17 and 21. The optical enable masks are 0x0ff and 0. Require readback on both banks after every restart, as the [maintainer](https://github.com/Sakana-bot/pe31625g24dira-switch-stack/blob/8148bae688158f3173cdd03b474835c289f96f90/FAN_AND_OPTICAL_CONTROL_HANDOFF.md) reports a write that initially failed to latch.
* Default policy enables ports and bridges them all. Our test explicitly validates VLAN 100 on 1–8 and singleton quarantine VLANs 209, 213, 217 and 221. VLAN 1 has no explicitly added external members. Keep optics disconnected during provisioning. Require verified blocking before policy, on failed readback and during daemon restart. The generated administrative commands enable desired ports before disabling others. Live startup isolation remains unproven.
* Parsed nominal demand is 380 Gb/s including inactive groups and internal reservations. The generator sets each split group's first speed field to 100G for future aggregation. Summing those active-mode fields conservatively gives 530 Gb/s including internal traffic, below its 600 Gb/s design budget. Including all disabled placeholders gives 830 Gb/s, exceeding even the application’s 647.5 Gb/s hard threshold if fully reserved. Inspect the real scheduler before acceptance. Vendor materials mention 400 Gb/s total in places, so claim only eight links targeting 200 Gb/s per direction.
* The alternative static profile models all groups split, overrides the speed fields to 25G on 1–8 and 10G elsewhere, and powers down 9–24. Its raw speed fields and parsed total both equal 380 Gb/s, with identical optical masks. It passes the upstream parser. This variant assumes no dynamic resizing and individual quarantine VLANs for all 16 unused endpoints. The SDK must still accept the profile.
* The independent eight-lane scheduler at 600 and 675 MHz tested all 16 phases with 100 repetitions of 64, 193, 1518 and 9216-byte frames per lane. The 9216-byte case stresses the scheduler only. The tested access policy caps frames at 1536. Peak queue was two modeled segments. All 56 learned directions passed in the reference bridge. This models active traffic only. It cannot establish proprietary SDK behavior, physical signal quality, real buffering, or offload.

## Preliminary one-unit estimate (superseded by the enclosure BOM)

| Item | USD |
|---|---:|
| R2T7N | 49.95 |
| [16 GB LiteOn SATA 2242](https://www.ebay.com/itm/187749001490), verify length, key and Debian storage headroom | 6.99 |
| [Mean Well GST60A12-P1J](https://www.digikey.com/en/products/detail/mean-well-usa-inc/GST60A12-P1J/7703712), 12 V 5 A | 19.40 |
| Two [Noctua NF-A6x25 FLX](https://www.quietpcusa.com/Noctua-NF-A6x25-FLX-Quiet-Computer-Cooling-Fan-60mm) | 33.90 |
| [Auray tray](https://www.bhphotovideo.com/c/product/1261093-REG/auray_rs_v_1u_one_space_vented_rack.html) | 17.99 |
| AC cord, protected 12 V harness, fan connections, allowance | 25.00 |
| Cover, guard, duct, supports, fasteners, allowance | 35.00 |
| Storage preparation and installation tooling allowance | 15.00 |
| Freight allowance across orders | 30.00 |
| **Before tax** | **233.23** |
| **NYC scenario with tax** | **253.93** |

Self-assembly assumed. Only $42.31 additional taxable spend fits including any license, prototype, test hardware or rework. No delivered quote. At the cheaper OEM price the same assumptions give $204.88 before tax and $223.06 after tax, assuming bracket replacement fits existing allowances. Run `python3 -B -m tools.market`.

## Closet test

Use 2U with the 167.64 × 111.15 mm card horizontal, ports facing forward. Two 60 mm fans (26 mm deep including pads) side by side behind the card plus a 35 mm tapered duct use 228.64 mm of the 250 mm tray depth, leaving 21.36 mm for clearance. Reserve 120 mm width and route harnesses to the side. Confirm actual obstructions, wire bends, insulation, lid, tray lip, heatsink and front fiber clearance. Keep the power brick outside the airflow path. Give the closet a fresh air path and segregate exhaust. Silicom specifies 0–35 °C inlet and estimated 200 linear feet/minute. A sealed closet has no demonstrated steady state.

Run both three-pin FLX fans at fixed 12 V without low-noise adapters. They cannot follow the community four-pin PWM curve. Verify each fan independently and include a monitor and thermal cutoff in the harness allowance. A single tachometer cannot confirm both fans. Cool the ASIC and both optical engines.

At 37.2 W OEM typical and two 0.96 W fans, 85% assumed conversion gives 46.02 W AC. The board including SSD must stay at or below 49.08 W DC at that efficiency. Log peak one-cycle real input watts through cold start and hot sustained traffic, plus instantaneous inrush separately. The [adapter specification](https://www.meanwell.com/Upload/PDF/GST60A/GST60A-SPEC.PDF#page=2) lists substantial cold inrush. Flag any excursion and report the averaging interval. PSU output capacity cannot guarantee input power. A 100 × 25 mm clear duct needs 5.38 CFM for 200 LFM. The [fan pair](https://www.noctua.at/en/products/nf-a6x25-flx/specifications) provides 23.66 CFM at zero restriction. At 25% delivered flow, the model gives 220 LFM and 11.8 °C bulk air rise. At 20% it fails with 176 LFM. Measure velocity across the heatsink and temperatures under the lid. Do not infer loaded flow from free-air ratings or reduce fan speed to force a pass.

The two independent 19.3 dB(A) fan ratings combine to 22.3 dB(A) under identical test geometry. This excludes turbulence, resonance, PSU and board noise. [Dell's acoustic guide](https://dl.dell.com/manuals/common/dell_emc_poweredge_14g_acoustical_performance_and_dependencies_22nov2018.pdf) does not establish the user's R740 HP-fan pressure level at 30%. Fan PWM is not a sound level. Use the actual R740 with its HP fans fixed at 30% as the reference.

1. Compare one system at a time in the same rack position, with the same door and ventilation settings. Record background, inlet temperature, RPM, microphone position and meter uncertainty. Use a fixed microphone 1 m in front and repeat at the occupied side of the closet door.
2. Compare five-minute A-weighted equivalent levels at idle and all-link thermal equilibrium. Record startup and maximum fast-weighted levels separately. Repeat with matching ambient conditions. Check tonal whine and cycling. If background obscures a reading, repeat under quieter conditions.
3. Require the candidate upper uncertainty bound below the reference lower bound. Compare startup LAFmax against steady 30% R740 LAFmax, excluding the server boot ramp. Flag startup separately and require it to pass for an unconditional recommendation. Repeat after any cooling change. Prove power, airflow and sound together.
