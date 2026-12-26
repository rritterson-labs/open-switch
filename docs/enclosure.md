# Dedicated 2U switch enclosure

[Dimensioned concept and priced parts](enclosure-plan.pdf) · [Editable cost model](enclosure-bom.xlsx) · [Board and controller evidence](atom.md)

Revision A assumes one Dell R2T7N with the onboard Atom, one SATA drive and fixed optical engines. No separate management computer, host riser or internal mains supply. Both optical connectors remain accessible. Qualify eight 25G links first. A second fanout needs no enclosure change if both harnesses clear the door, but raises the testing requirement. Verify twelve or twenty-four simultaneous links, heat, power and noise independently before claiming those configurations.

## Spend in stages

| Phase | Pre-tax USD | Scope |
|---|---:|---|
| Already spent if proof succeeds | 71.94 | $49.95 card, $6.99 drive and $15 test allowance |
| Rack and housing | 48.97 | 1U steel shelf, folded cover, front and rear plates, supports |
| Cooling | 44.72 | Two fans, exhaust guards, screened intake and duct |
| Power and protection | 72.46 | External supply, DC jack, AC cord, harness, monitoring and cutoff |
| All freight | 30.00 | Conservative allocation to the remaining stage |
| **Additional after proof** | **196.15** | **$213.56 with illustrative NYC tax** |
| **Complete unit** | **268.09** | **$291.88 with illustrative NYC tax** |

The proof stage here means hosted testing in the R740xd. Reuse the final fans and supply for the slot-free trial, counting them once.

The [8.875% scenario](https://portal.311.nyc.gov/article/?kanumber=KA-01675) leaves $7.45 of additional pre-tax spend or $8.11 including tax. The earlier rough estimate grouped several small items into allowances. This revision explicitly prices the sheet, fan guards and jack, and budgets separately for monitoring. The [taxed ceiling](market.md) is $275.54 before tax. A [complete $103.94 chassis](https://www.ebay.com/itm/112252289928) in place of the entire $48.97 rack group would push the bill to $323.06 before tax. The folded cover also keeps the original bracket accessible from the front.

Prices are snapshots. In the workbook, replace blue cells with actual costs, including any R740xd auxiliary cable, SSD preparation adapter, runtime fees, minimum lots, shop work and measurement fixtures. Count freight only once. The budget assumes owner labor, access to snips, clamps, bending blocks, drill, file, punch or nibbler, crimp and solder equipment, and borrowed test equipment. The harness, monitor, hardware and fabrication allowances are unquoted. If they cannot cover all required parts, pause before ordering. Exclude external breakouts as requested. Server-side optics remain a separate deployment expense for DAC users.

## Build sequence

1. **Prove slot-free operation first.** After the hosted test, move the unpowered card to an insulated bench support, install the final fans and a temporary air guide, and test with the verified standalone power arrangement under supervision. Require cold starts, management access, saved policy and learned forwarding with the server physically disconnected. If it needs host clocks or reset, stop before buying the enclosure materials.
2. **Mark up the actual hardware.** Measure bracket retention tabs, PCB underside clearance, heatsink height and fin direction, power lead exit, rear plug depth and fiber bend clearance. Make a paper or cardboard fit template with the card unpowered. The [Silicom specification](https://www.silicom-usa.com/pr/server-adapters/switch-on-nic-server-adapters/pe31625g24dira-server-adapter/) supplies nominal dimensions. The OEM revision controls the final fit.
3. **Build the base and hood.** Use the [shelf](https://www.bhphotovideo.com/c/product/1261093-REG/auray_rs_v_1u_one_space_vented_rack.html) within two contiguous units. Require 240 mm of flat shelf depth plus any protruding hardware and 224 mm width for feet. Leave 14.9 mm of the nominal 88.9 mm height for tray, tolerances, protrusions and clearance. Confirm the door closes without touching the fiber. Put the enclosed external brick beside the hood on the shelf with a retaining strap and clear ventilation. It occupies 125 × 50 × 31.5 mm before leads. Keep mains wiring outside the hood.
4. **Fabricate off the electronics.** Fold the [single sheet](https://www.homedepot.com/p/202091748) into a removable inverted U with outward feet. Form end plates from the remaining blanks, use bent returns or angle to stiffen them and isolate the card from sheet edges. Use the actual bracket as a template and the factory fan holes for marking. Deburr, trim sharp edges and clean out every chip before fitting hardware. Anchor supports and cable restraints to the steel shelf. Never carry the board by its jacks. Cover loose contacts and keep fasteners clear of both PCB surfaces.
5. **Control the air path.** Allow a screened 180 × 25 mm front inlet with at least 60% open area, yielding 2,700 mm² clear. Use a removable insulating air guide sealed to the rear exhaust fans and baffles around the optics and ASIC. Carry the local 100 × 25 mm air passage to the heatsink or recompute for its measured section. Seal bypass paths along the entire perforated base and partition the wiring bay. Verify cooling of secondary components. Match the flow to the actual fins. Fans should exhaust away from the rack inlet. Verify adequate closet exhaust.
6. **Commission under load.** Start with disconnected optics and verify both fans and the thermal trip. With the lid installed, check measured airflow over the heatsink, inlet and device temperatures, power and noise at the closet door. Check the metalwork for vibration. Repeat after thermal equilibrium with the intended active links and representative traffic. Recheck all 56 directions for eight ports, VLAN isolation, error counters, restart behavior and hardware forwarding.

## Electrical boundary

Use a [Mean Well GST60A12-P1J](https://www.meanwell.com/Upload/PDF/GST60A/GST60A-SPEC.PDF) outside the metal hood. The proposed [Switchcraft 721A](https://www.switchcraft.com/dc-power-jack-0-084-2-1mm-pin-solder-lugs-termination/721a/) is rated 5 A. Verify plug depth and retention, center polarity, switched contact, insulation and chassis bonding. If it cannot seat safely, revise the connector and price. Verify the OEM six-pin mating part, pinout and current limits from the actual assembly and vendor documentation. A Dell EPS lead cannot be assumed compatible. No pin-to-pin wiring is approved here.

The proposed 12 V distribution has a protected card branch and a separate protected fan and monitor branch. Use two independent tach inputs and a DC-rated cutoff that removes board power on cooling failure while maintaining airflow. Use a manual reset after a trip. Select cable, contacts and protective devices against actual load, inrush, supply fault behavior and the lowest component rating. Verify overtemperature limits against the exact board revision. Validate fault response with a dummy load before relying on it. Monitor and cutoff selection remains a purchase gate.

Budget 1 W provisionally for control electronics and DC losses. With 37.2 W typical card input, two [0.96 W fans](https://www.noctua.at/en/products/nf-a6x25-flx/specifications) and 85% assumed efficiency, the model gives 40.12 W DC, 3.34 A and **47.2 W at the wall**. At that efficiency the card including storage must remain at or below 48.08 W DC. Verify peak input including startup. The external supply's 60 W output rating cannot enforce the 60 W wall limit.

At 200 LFM the 100 × 25 mm modeled air passage needs 5.38 CFM. With 25% of the pair's free-air flow it delivers about 220 LFM and 12.1 °C bulk air rise. At 20% it fails. Verify local flow and the vendor inlet ceiling of 35 °C. The fan-only estimate is 22.3 dBA. Require the [matched R740 HP-fan comparison](atom.md#closet-test) at 30% before accepting the finished unit. If cooling or sound fails, revise the duct and repeat under the same load.

## Reproduce

Run `python3 -B -m tools.enclosure` with XlsxWriter installed, and `python3 -B -m tools.enclosure_drawing` with ReportLab installed. The workbook and PDF share the same item list. The unit tests use the standard library.
