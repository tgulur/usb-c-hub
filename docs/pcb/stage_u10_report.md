# Stage U10 layout report (updated 2026-11-05)

Status: U10 block is a provisional routed block. This is not power-stage electrical sign-off, board sign-off or fabrication approval.
Copper, inductance and impedance figures are hand estimates from board geometry. None is a measurement.
Views: `build/renders/stage_u10/`. Generator: `docs/pcb/gen_board.py`. Staged build: `docs/pcb/build_stage.sh`.

## Correction to the previous report
The earlier report said 499 unconnected items with none on a U10-stage signal net. That list is cut short by KiCad, so it proved nothing. `docs/pcb/connectivity.py`, which works from the copper itself, finds **1,078 missing links**, not 499. Use its count from now on.

## Review decisions applied
- C325 added to the schematic and generator: 100 nF, 50 V, X7R, 0402, CL05B104KB54PNC, a basic part in the fab's stock. It sits between U10 pin 3 and the V_HV via to L4, with two GND vias straight to L2 and no AGND path. C305 stays at the FETs. Moved to fit: R304, R305, the Q3 gate via. DC-bias derating at 20 V is not checked against the maker's curve.
- Via-in-pad: four vias are listed in `docs/pcb/fab_questions.md`. Awaiting the fab's written reply. Fallback is off-pad and reroute.
- R1007: stays on the shield side as a named component exception. Its pad is 0.68 mm and its courtyard 0.53 mm from the band.

## Acceptance runs
| Check | Result |
|---|---|
| Netlist | 415 parts, 491 nets |
| ERC | 0 errors; 977 library warnings (571 symbol, 406 footprint) |
| DRC, zones filled | 0 errors, 0 parity issues, 2 warnings |
| Isolated copper, open | `L3 1V15`, `L3 1V2` (`L3 3V3` now has its first via) |
| Missing links, from copper | 1,078 (GND 328, 3V3 97, 5V_PORT 32, others) |
| Project rules, `check_project_rules.py` | 19 rules, 8 severities, 4 classes, 22 patterns, 0 differences |
| Regeneration, `compare_boards.py` | 419 footprints, 131 tracks, 118 vias, 22 zones, 0 differences |

The 977 ERC warnings and the 12 ignored DRC checks (table below) stay open until the library configuration is restored.

## U10 block closure, `check_u10_block.py`, 0 failures
- All listed PGND and AGND pads are joined. Removing the C306 via splits AGND from PGND into two islands with no PGND pad, so that via is the only tie.
- All four sense vias touch no same-net pour on any layer, including the L4 ISN antipads. No sense track ends in a same-net pour.
- R301: load copper now covers only the outer half of each pad. Previously PORT_RAW covered all of pad 1 and the tap sat in the pour.
- Open stage connections, by design until their rails are routed: 3V3 group U36.5, C351.1, C334.1 joins U11's output later; R310.1 is on the L3 3V3 plane, which has no other pads yet; PORT_CURRENT_SENSE to U39.
- U10 pins 6 and 16: no-connect flags confirmed at the symbol pins on the sheet. CC (pin 6) is the constant-current indication output, unused. CDC (pin 16): the datasheet gives floating as a specified condition, with the indication and compensation features unused.

## Loops and copper
| Loop | Path length | Enclosed area |
|---|---|---|
| Buck switching | about 20 mm | about 28 mm2 |
| Boost/output | about 10 mm | about 5 mm2 |
| BOOT2, BOOT1 | about 4.5 and 5 mm | about 1.1 and 1.3 mm2 |

Gates: Q4 10.4 mm on F.Cu, Q3 25.4 mm mostly on B.Cu with its SW1 return alongside. Both stay bench gates. C325 changes the input bypass, not the buck loop's path, so its figures stand. The zone change to R301 was not re-measured for drop; the estimates below use the earlier geometry.

## Power path at worst simultaneous load
Assumed: 4.8 A in ports (1.5, 1.5, 0.9, 0.9 A). `plane_drop.py` solves L4 as a resistor grid.
| Element | Drop, USB-C at 1.5 A | Note |
|---|---|---|
| R301 | Inside the loop | FB reads after the shunt, so its 50 mV at 5 A does not reduce the plane |
| L4 plane, 15.2 um | about 9 mV | About 4 mV at 35 um. Antipads are not modelled, so this leans optimistic |
| TPS2553 DBV | 128 mV at 85 mOhm typical; 203 mV at 135 mOhm maximum over temperature | Dominant term |
| Switch output, connector VBUS, return copper | Not routed | Budget left, below |

From 5.15 V at the plane, worst case gives about 4.94 V at the switch output. That leaves about 190 mV to 4.75 V before setpoint tolerance (about 0.08 V), so about 110 mV for output copper, connector, cable-side contact and transients. This is an estimate, and FRS dip is a separate, larger problem.

L4 is 15.2 um in KiCad, though described as heavy. Its DC drop is not the main problem, but its heating and via current should be judged on the fab's real copper.

Still gates, not closed by this: 5 A limit margin, startup from a 3 A source into 2640 uF, FRS dip at the connector, longer sink-path intervals (`docs/netlists/sheet-3.md`), and thermal checks on the SW2 neck and pin 11 stub. None is validated.

## High-speed preparation
### Impedance, estimates only
Closed-form microstrip and IPC-2141 coupling, L1 over L2, 0.0994 mm prepreg, 35 um copper.
| Class | Width / gap | Target | Estimate across Dk 3.8 to 4.5 |
|---|---|---|---|
| USB_SS_90 | 0.1524 / 0.1651 mm | 90 ohm | 94 to 101 ohm |
| DP_HDMI_ETH_100 | 0.127 / 0.2159 mm | 100 ohm | 107 to 115 ohm |

Both land high, and this formula is weak at tight coupling, so neither should be re-widthed until the fab's calculation arrives. Questions are in `docs/pcb/fab_questions.md`.

### P/N order, `audit_pair_order.py`, new finding
A pair cannot change which side P is on while staying on one layer. Of 33 pairs checked end to end, **15 need a twist**:
- 10 Gbps paths: J2 and J3 RX1 and TX1 to U4 and U5; U4 and U5 to U7 on USB3_C1_RX and USB3_C2_RX; J1 pairs through U13, U44, U45.
- Ethernet: MDI1, MDI3. USB 2.0: all five, which tolerate a via far better.
The audit is geometric and pads on ESD parts in mid-path may be read as ends; each span needs checking when routed. See `build/pair_order_audit.txt`.

For 10 Gbps lanes a twist means two layer changes with return vias, or a P/N swap in the schematic where the link allows it. USB receivers generally tolerate polarity inversion, but that must be confirmed for each part before the schematic changes.

### ESD pin order and straight-through routing
J2 to U20 and J3 to U23 are reversed at the ESD pins, while J2 to U4 is not. Rotating U20 and U23 180 degrees fixes the order without a netlist change. TI's datasheet says TPD4E02B04's NC pins are for optional straight-through routing and may float or be grounded, but KiCad sees a track over an NC pad as a conflict. To route straight through, NC pins 6, 7, 9 and 10 need tying to the line they sit under in the schematic.

### AC-coupling caps
Some hub TX pairs have split caps, for example C726 at (67, 64.7) and C727 at (65, 55.1). They should sit together, close and symmetric, before any TX route. To be fixed before those pairs are routed.

### Representative escape: USB3_A1_RX, J4 to U25
- F.Cu over L2, 90 ohm class, no layer change, ends on J4.6, J4.5, U25.4 and U25.5, and passes DRC.
- L2 under the pair: 683 samples, no void. L3 and L4 below L2 do not affect its reference. No plane boundary is crossed.
- **Length mismatch: P 6.03 mm, N 7.54 mm, 1.51 mm or about 9 ps.** The cause is J4's 2 mm pin spacing with a GND pin between. There is no room to compensate before U25, so it must be matched just past U25.
- USB 2.0 on J4 crosses this pair, but that pair needs a layer change anyway, so a via pair under it solves both.
- The pair stops at U25. Going on to U7 needs the NC-pin decision above.

## J7 band, `audit_j7_band.py`
Boundary now comes from the board's own keepouts, with exact track, via and pad geometry. 131 tracks and 118 vias: 0 crossings. Pads in band: C1026 and R1008 only. Named future crossings: 3V3, J7_YEL, J7_ORN, J7_GRN, each with a return and 0.5 mm clearance rule. Plug access remains provisional. No L2/L5 CHASSIS pour, no chassis or enclosure assumed.

## Passive distance table
`build/passive_distance_audit.csv` is straight-line and coarse. By-pin, routed-path checks are still to do, starting with local bypass and connector ESD: worst ESD pins 9.0 mm (U27 to J5), 8.9 (U41 to J6), 8.6 (U33 to J6), 8.2 (U40 to J6). Far decouplers: C342 17.8 mm, C345 17.5 mm.

## Ignored DRC checks
| Check | Count | Disposition needed |
|---|---|---|
| `lib_footprint_issues` | 199 at last count | Library table; fix configuration, re-run |
| `lib_footprint_mismatch` | Not reached | Runs after the line above |
| `silk_over_copper`, `silk_overlap` | 62, 41 at last count | Silkscreen pass |
| `silk_edge_clearance`, `text_height`, `text_thickness` | 0 each at last count | Enable at silkscreen pass |
| `missing_courtyard`, `track_not_centered_on_via`, `tuning_profile_track_geometries`, `footprint_filters_mismatch`, `footprint_type_mismatch` | Not counted | Review each at sign-off |

## Protection in place
Git repository at the project root, branch `layout/stage-u10`. `build_stage.sh` refuses to run if the project rules differ, and changes the canonical board only with `--promote`. Cause of the earlier `.kicad_pro` overwrite is still unproven, so headless KiCad has not been started for this work.

## Not done
Fab replies. Other pair routes, L3 rails, other regulators, CHASSIS routing, silkscreen, library configuration, by-pin passive audit.
