# PoE and an integrated optical panel • revision B

[Five dimensioned layouts](poe-layouts.pdf) · [Six editable bills](poe-bom.xlsx) · [Faceplate fit sheet](poe-faceplates.svg) · [OpenSCAD envelopes](poe-fit.scad)

**No configuration has passed every requirement.** For an R2T7N already under test, start with the short 2U layout. It is the closest priced R2T7N build. For a new purchase, the lower-cost 0891G5 deserves an identity check first. The [previous AC enclosure](enclosure.md) remains an alternative if PoE is optional. These are preliminary mechanical designs, with no fabricated parts or physical measurements.

## Choice of unit

| Configuration | Before tax | Delivered estimate | Wall W | Fan-only dBA | Working space W × D × H in mm |
|---|---:|---:|---:|---:|---|
| Short 2U, R2T7N | $296.80 | $323.14 | 50.94 | 22.0 | 420 × 244 × 80 |
| Same geometry, 0891G5 | $268.45 | $292.27 | 50.94 | 22.0 | 420 × 244 × 80 |
| 1U, one | $365.86 | $398.33 | 51.98 | 19.7 | 420 × 396 × 40.5 |
| 1U, two | $687.13 | $748.11 | 103.96 | 22.7 | 420 × 396 × 40.5 |
| 2U, one, straight airflow | $350.92 | $382.06 | 52.14 | 22.3 | 420 × 396 × 80 |
| 2U, two | $657.25 | $715.58 | 104.28 | 25.3 | 420 × 396 × 80 |

Modeled input includes upstream conversion. The second card alone puts typical combined board draw at 74.4 W before cooling and conversion. Two in one chassis is a packaging option outside the stated power and price limits. Actual operation with unused ports down is unmeasured. Price assumes [NYC 8.875% tax](https://portal.311.nyc.gov/article/?kanumber=KA-01675), existing compatible PoE source, self-assembly, access to shop and measurement tools, and $30 combined freight. The equipment columns exclude the requested breakout cables even when routed inside. Because those harnesses are mandatory, each workbook tab also has an all-in line. It stays unquoted until a real price is entered. Under the stricter internal-cabling interpretation even the cheaper board leaves just **$7.09 before tax** for its harness and all other increases. Server optics are separate. Existing DACs cannot connect to the optical panel.

### Short 2U bill for the R2T7N

| Component | USD |
|---|---:|
| [R2T7N](https://www.ebay.com/itm/133528614500), [SATA SSD](https://www.ebay.com/itm/187749001490), proof tooling allowance | 49.95 + 6.99 + 15.00 |
| [Auray tray](https://www.bhphotovideo.com/c/product/1261093-REG/auray_rs_v_1u_one_space_vented_rack.html), [Master Flow galvanized cover stock](https://www.homedepot.com/p/202191776), fixture allowance | 17.99 + 19.98 + 15.00 |
| [60 mm tach fan](https://www.digikey.com/en/products/detail/same-sky-formerly-cui-devices/CFM-6025V-138-220-20/7605549), guard, baffles and mesh | 10.19 + 1.41 + 8.00 |
| [Open-box 5721-23 splitter](https://www.ebay.com/itm/287807232235) | 55.00 |
| DC branch protection and harness, tach and thermal cutoff, Ethernet leads (allowances) | 15.00 + 25.00 + 6.00 |
| [Ten duplex LC couplers](https://www.ebay.com/itm/267868680440), [one MPO coupler](https://www.umlink.com/mpo-mtp/mpo_mtp-adapter/mpo-adapter-mtp-adapter) | 17.99 + 3.30 |
| Freight allowance | 30.00 |
| **Equipment plus freight** | **296.80** |

After $71.94 of proof-stage purchases the additional amount is $224.86 before tax. To bring this R2T7N build below $300, save at least $21.26 pre-tax. For example, combined freight would have to be $8.74 or less with everything else unchanged. The [$21.60 0891G5](https://www.ebay.com/itm/136290231644) substitutes for the $49.95 card only if the original card hasn't already been charged to the build. The listing lacks a bracket. Require revision and mounting verification under the same hardware allowance. See [identity and management risks](atom.md).

The second splitter in dual estimates is priced at [new list $117.38](https://www.fastcabling.com/product/industrial-95w-poe-splitter/) because only one $55 example was confirmed. Losing that offer takes the short R2T7N to $391.06 with tax. Budget actual shipping, tool minimums, licenses, monitoring, rework and any new injector before purchase. Replacing the previous power system removes the Mean Well supply, AC cord and barrel inlet. A dedicated [5720-74 injector](https://www.fastcabling.com/product/90-95-w-poe-injector/) adds a sampled $128.85 per card before tax and shipping if required.

## Power and Ethernet

[Silicom](https://www.silicom-usa.com/pr/server-adapters/switch-on-nic-server-adapters/pe31625g24dira-server-adapter/) specifies a separate six-pin 12 V input, two RJ45 management connectors and no native PoE receiving function. Do not feed passive PoE into the card. Use one isolated, protected supply path per board. Do not combine splitter outputs.

1. Bring a four-pair PoE feed through a rear strain-relieved opening to the splitter's PoE input. Connect its unpowered data output to one I211 management port. Configure the upstream port for the management VLAN. Keep the second RJ45 for service. No user traffic needs to traverse management Ethernet.
2. The [5721-23 datasheet](https://www.fastcabling.com/wp-content/uploads/2021/04/ds-5721-23-Industrial-95W-PoE-Splitter.pdf) describes dual-signature negotiation, 38–55 V input and 12 V / 6 A maximum output with the paired injector. Verify the exact revision, isolation, cable, voltage range, two independent pairset grants and available budget. Prefer a confirmed compatible 802.3bt Type 4 source. [Microchip](https://developerhelp.microchip.com/xwiki/bin/view/applications/ethernet/poe/dspd-classification/) explains dual-signature classification. A single Class 8 label does not prove interoperability. [Cisco](https://www.cisco.com/c/en/us/products/collateral/networking/industrial-switches/poe-ind-data-control-single-cable-so.html) lists about 51 W and 71 W available to a powered device from 60 W and 90 W sources respectively, before the splitter's own losses. Do not count on 72 W DC from a generic 90 W port. A 60 W PSE may support nominal load if negotiated and tested, with limited headroom.
3. Feed protected card and fan branches from the 12 V output. Preserve the separate fan supply during a board thermal trip. Verify OEM mating connector, pinout, ratings, clearances, fuse coordination, startup transients and under-load voltage at the card. No Dell EPS pinout assumed. Select actual monitor and cutoff electronics before unattended use.
4. For the short chassis, 37.2 W OEM typical + 1 W fan + 1 W monitor allowance gives 39.2 W DC. Assuming 90% splitter, 95% cable and 90% incremental PSE efficiency gives 43.56 W at the splitter input, 45.85 W at the PSE output and 50.94 W at the wall. Card allowance at 60 W is 44.17 W. At 46 W board load all variants exceed budget. Measure upstream AC delta with a stable baseline or the whole dedicated injector, including idle overhead and cold start. Log negotiation, brownouts and port resets. No hard peak or quiet guarantee.

## Optical wiring and panel

Use eight LC duplex UPC ports and one MPO-12 SR4 port per independent switch. The panel is passive. The onboard optical engines supply 850 nm light. Use compatible 25GBASE-SR peer optics and a matching [100GBASE-SR4 peer](https://resource.fs.com/mall/resource/qsfp-sr4-100g-datasheet.pdf). No cages, media converters or DACs at the panel. Each MPO24 comprises three groups of four duplex lanes.

| First MPO24 group | Proposed logical ports | Internal fanout destination |
|---|---|---|
| EPL0 | 1–4 | A1–A4, one LC duplex per lane |
| EPL1 | 5–8 | A5–A8, one LC duplex per lane |
| EPL2 | 9, bonded across four lanes | UA, one MPO-12 with eight active fibers |
| Second MPO24 | 13, 17, 21 in parked mode | Disabled, masked and dust-capped |

**Procurement.** I could verify modular parts and a custom assembly route. I did not find an exact stocked one-piece mixed harness with verified Silicom polarity. Request a short, staggered OM4 MPO24 to eight duplex LC/UPC plus one SR4 MPO-12 harness from a [custom assembler](https://www.fibertronics.com/mpomtp-cable-assemblies). Include a per-fiber continuity and loss report and the measured key, polish and pin genders. For an alternative use [one 24-to-three 8-fiber conversion](https://resource.fs.com/mall/resource/mtpmpo-conversion-cable-datasheet.pdf#page=5), two [four-duplex-LC fanouts](https://resource.fs.com/mall/resource/mtpmpo-harnesses-datasheet.pdf) and appropriate mating sleeves. Keep the third SR4 leg intact. A second option is a [24-to-12 LC breakout](https://proficium.com/collections/om4-multi-mode-mtp-to-lc-breakout-fiber-cables/products/24-fiber-mtp-to-12-x-lc-om4-50-125%C2%B5m-multimode-breakout-cable) with four duplex pairs recombined into SR4. Both modular alternatives add junctions, loss, cost and slack. Neither is priced or proven to fit the small box. Standard half-meter branches need extra storage. Do not stuff them into a short duct.

**Mapping.** The [community board notes](https://github.com/KiritakeKumi/fm10k-tools/blob/85c5053358a66ed8c0ffa4896c8c777730763cfe/docs/01-hardware.md) leave physical channel order provisional. The spreadsheet's opposed-key adapter is a price example. Pick [key orientation](https://resource.fs.com/mall/resource/mtp-fiber-optic-adapter-datasheet.pdf#page=2) only after mapping transmit to receive in both directions. Validate the eight LC branches individually, then all eight simultaneously with the bonded port carrying independent traffic. Check the complete link loss against both optical budgets. [Intel §7.7.1, p.311](https://cdrdv2-public.intel.com/333497/ethernet-multi-host-controller-fm10000-family-datasheet.pdf) says this receiver checks SR4 RS-FEC without correcting errors. Check raw errors and CRCs. Verify peer support for the nonstandard 25G single-lane mode and matching FEC. Optical compatibility is a purchase gate.

**Two cards.** Terminate both SR4 tails on internal brackets and patch them to each other inside the chassis. Leave the U faceplate sites blank. Route the jumper in the forward bay with service loops and verified polarity. The estimate includes a $15 jumper allowance. A and B expose sixteen LC ports in all, with each card retaining its own management and learned tables. Configure identical VLAN policy across the internal trunk, including tagged membership and no unintended native VLAN. Test forwarding across the cut. A full 200 Gb/s in one direction across a 100 Gb/s link is 2:1 oversubscribed. No single control plane or stacking protocol assumed. Exposing both SR4 ports instead creates two isolated switches unless another link is provided.

## Physical checks

* On the [440 × 400 mm StarTech shelf](https://sgcdn.startech.com/005329/media/sets/CABSHELF116V/Diagram/CABSHELF116V_Diagram.PDF) use side cleats or ≤6 mm outward returns, clear of the fans. The 420 mm working width excludes rack ears. Measure the usable flat area of the shorter Auray tray separately. The [24 × 36 inch steel sheet](https://www.homedepot.com/p/202191776) provides a removable hood and plates. Reserve up to 600 × 396 mm for the hood and two 440 × 100 mm end blanks. Stiffen the thin steel face with returns and adapter backing strips. Allow for bends, trim, edge protection and fastener heads. Secure the bracket and far PCB edge on insulated supports.
* Use the SVG as a scale check. LC centers start at x = 9 mm from the insert edge, with 13 mm pitch, and a 290 mm offset for B. The ninth site is x = 113 mm on A. [Rotated LC reference flanges](https://resource.fs.com/mall/doc/20230705150602pp1gbq.pdf#page=3) are nominally 9.3 × 22 mm. Measure the actual purchased parts and sample-fit one before cutting. Verify all latch clearances, door clearance and lid serviceability.
* The 1U model uses 40.5 mm inside plus 2.5 mm total floor and lid, against 43.22 mm shelf height. [Noctua NF-A4x20 FLX](https://www.noctua.at/en/products/nf-a4x20-flx/specifications) measures 40 × 40 × 22 mm with pads. This leaves only 0.5 mm fan clearance. Each card has 130 mm width, including its bracket. Measure total board thickness including underside parts, power plug, retention and cable bend. Above **33.5 mm** it fails with 7 mm reserved for supports and clearance. Long 2U allows 73 mm. Short 2U allows 53 mm to leave a 20 mm overhead air path. Check heatsink direction.
* Allow 38 mm installed height for each 35 mm splitter and retention. Confirm the DIN clip can clear or be removed as allowed by the manufacturer. Per the [end view](https://www.fastcabling.com/wp-content/uploads/2021/06/%EF%BC%885721-23%EF%BC%89Industrial-95W-PoE-Splitter.jpg), face the short splitter left, long first splitter forward, and second splitter rearward. Use a rear opening for the second set of plugs. Never aim connectors into the 6 mm gap. The models omit terminal and RJ45 plug volumes. Route the PoE lead away from the fan blades and fiber bundles.
* The card's optical interface is assumed at (192,110) in the short layout or (65,180) in each long bay, measured from front left in mm. Reserve 45 mm for the card boot and fanout, 55 mm at the panel. A 30 mm bend-radius model gives 176–280 mm paths for the short variant and 181–210 mm long, before service slack. The short turn fails at 35 mm radius for the far branch. These are routing estimates, not ordering lengths. Mock up with the supplier's actual boot, strain relief, fanout size and minimum radius. Allow larger radii where required. Keep fiber restrained in smooth channels outside airflow and away from fasteners.
* Maintain a sealed 100 × 25 mm local air path per card and target 200 LFM minimum at the heatsink. The [short fan](https://www2.sameskydevices.com/product/thermal-management/dc-fans/axial-fans/cfm-6025v-138-220-20) needs 27.9% of its free delivery, the three 1U fans need 32.4%, and each pair of [2U fans](https://www.noctua.at/en/products/nf-a6x25-flx/specifications) needs 22.8%. All fail at 20%. In dual 1U the center 160 × 36 mm intake needs at least 86.8% open area just to match both duct areas. Use 90% open wire protection or additional screened vents. Verify actual pressure drop and local velocity with the lid on. Keep the splitter and both optical engines cooled. Use a tach input for every fan, independent thermal shutdown and the [closet comparison](atom.md#closet-test) against the R740 HP fans at 30%. Fan ratings alone cannot satisfy it.

## Reproduction and limits

Run `python3 -B -m unittest discover -s tests` and `python3 -B -m tools.poe`. Generate the files with `python3 -B -m tools.panel_files` using ReportLab and XlsxWriter. The OpenSCAD file shows component envelopes. Set single_view true and select layout 0–4. The tests cover nominal box interference, failure dimensions, fiber centerline geometry, budget, spreadsheet caches, power and a 16-cycle external probe schedule. They sweep all frame sizes from 64 to 9,216 bytes at 600 and 675 MHz. Dual reference forwarding checks all 240 ordered pairs including 128 crossing the link using assumed learned entries. No physical traffic or proprietary runtime was exercised.

I ran the [pinned controller test](atom.md#reproduced-controller-behavior) locally using `python3 -IB tools/atom_profile.py .research` with the reviewed files. It verified generated and fixed-rate alternatives, VLAN membership and both optical masks. A split group is four 25G lanes. Each unused group is modeled at 40G then powered down. The parsed totals include a further 20G of internal demand.

| Active topology | Optical masks | Parsed Gbps | Result |
|---|---|---:|---|
| 8 × 25G + 1 × 100G | 0xfff / 0 | 440 | Accepted, nine external logical ports |
| 4 × 25G + 2 × 100G | 0xfff / 0 | 440 | Accepted, below required 25G count |
| 12 × 25G + 1 × 100G | 0xfff / 0x00f | 500 | Accepted, second MPO24 needed |
| 12 × 25G + 3 × 100G | 0xfff / 0xfff | 620 | Default validator rejects over-budget request |

For the target, the upstream dynamic generator's raw speed fields sum to 890G including future resizing and disabled placeholders. A static no-resize experiment reduces those to 440G and preserves parser results. The real SDK must verify reservation semantics and actual clock. Silicom also quotes 400G total in places. Claim no line-rate guarantee from the parser. Keep peer fibers disconnected until startup policy, isolation, legal runtime access and slot-free cold boot are verified.
