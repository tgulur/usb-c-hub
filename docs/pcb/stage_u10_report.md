# Stage U10 layout report (2026-11-05)

Status: U10 power stage routed for review. Not layout sign-off, and not fabrication approval. Only this block is routed.
Copper figures are hand estimates at 20 C from the board geometry. None is a measurement.
Views: `build/renders/stage_u10/`. Generator: `docs/pcb/gen_board.py`. Audits: `docs/pcb/audit_j7_band.py`, `docs/pcb/audit_passives.py`.

## Acceptance runs
| Check | Result |
|---|---|
| Netlist | 414 parts, 491 nets |
| ERC | 0 errors; 975 warnings, all "library not in this configuration" (570 symbol, 405 footprint) |
| DRC, zones filled, `build/drc_stage_u10.json` | 0 errors, 0 parity issues, 3 warnings |
| Unconnected items | 499, none on a U10-stage signal net; the rest are later-stage GND, 3V3, 5V_PORT and signal links |

### Isolated-copper warnings (3, unresolved)
`L3 3V3`, `L3 1V15` and `L3 1V2` have no vias yet, because their regulators and loads are not routed. Each must clear when its rail is routed.

### The 12 ignored checks
Counts come from a scratch re-run with the seven project-set ignores switched to warnings.
| Check | Count | Disposition needed before fabrication |
|---|---|---|
| `lib_footprint_issues` | 199 | Library table in this runtime; fix the configuration, then re-run |
| `lib_footprint_mismatch` | not reached | Cannot run until the line above is fixed |
| `silk_over_copper` | 62 | Clean up silkscreen |
| `silk_overlap` | 41 | Clean up silkscreen (44 of the items are references) |
| `silk_edge_clearance` | 0 | Keep enabled at the silkscreen pass |
| `text_height`, `text_thickness` | 0 each | Keep enabled at the silkscreen pass |
| `missing_courtyard`, `track_not_centered_on_via`, `tuning_profile_track_geometries`, `footprint_filters_mismatch`, `footprint_type_mismatch` | not counted | KiCad defaults; review each at sign-off |

## U10 routability and the pins not routed
The top-layer test reported NO, with 25 failed links; only pin 3 to D103 (`V_HV`) touched U10. That link now uses a via to L4. Real routing replaced the test: no U10 pin is left unconnected.
| Pin | Function | Status |
|---|---|---|
| 6 | CC, status output | Unused, no-connect marked on the sheet |
| 16 | CDC, cable-drop compensation | Unused. Floating is a condition the datasheet specifies |

## Copper paths
| Loop | Path | Path length | Enclosed area |
|---|---|---|---|
| Buck switching | C305/C301 V_HV pad > F V_HV pour > Q3 > SW1 pour > Q4 > F PGND pour > C305/C301 GND pad | about 20 mm | about 28 mm2 |
| Boost/output | pad 25 > pad 26 > pin 11 > F PORT_RAW > C309 > F PGND > pin 9 > pad 24 | about 10 mm | about 5 mm2 |
| BOOT2 | pin 20 > C308 > SW2 pour > pin 21 | about 4.5 mm | about 1.1 mm2 |
| BOOT1 | pin 22 > C307 > SW1 track > pin 23 | about 5 mm | about 1.3 mm2 |

- Switch copper on F.Cu: SW1 53.7 mm2 (L1 pad and Q4 tab included), SW2 7.2 mm2 plus the L1 pad.
- L2 return: 97.6 % copper under the buck loop and 87.9 % around U10 and the output loop. Largest stage voids are via antipads, the biggest about 1.4 x 1.6 mm. No track cuts L2 or L5 here.
- The buck loop is set by the two 5 x 6 mm FETs sitting side by side. It is the largest loop here, so it needs a switch-node ringing measurement.

## Gates (TI SLVSFC5 section 10)
| Gate | Length | Layer | Return | Estimated inductance |
|---|---|---|---|---|
| Q4 | 10.4 mm | F.Cu | PGND pour and L2 | about 2 nH |
| Q3 | 25.6 mm | B.Cu, 23.8 mm of it | SW1 pair on B.Cu, 17.8 mm | about 6 nH |

Q3's length exceeds the earlier 20 mm figure. TI's example also runs gates on the bottom layer, but that does not prove this length is acceptable. Gate ringing and dead-time behaviour stay a bench gate.

Separation from sensitive routes: COMP 1.78, ILIM 1.96, MODE 2.29, FB 2.56, ISP 2.66, ISN 2.93 mm to the nearest switch copper on the same layer.

## R301 Kelvin
- Load current: F PORT_RAW pour covers pad 1 and feeds it from below. F 5V_PORT pour joins pad 2 along its outer edge.
- INA pair: taps on the inner pad edges at y = 44.1 > R340/R341 > C350 > U36, all F.Cu at 0.15 mm.
- U10 pair: taps on the inner edges at y = 42.9 and 43.35 > vias RP and RN > parallel 0.15 mm pair on L3 > vias ISPV and ISNV > pins 12 and 13.
- Fixed in this pass: both ISN vias passed through L4 `5V_PORT` and would have shared load current with the sense path. Both now have L4 antipads.
- Pin 12 stays separate from pins 11 and 26, and from the F and B PORT_RAW pours.
- Rules: 0.15 mm tracks with 0.127 mm clearance pass DRC and the fab's 0.09 mm limit for 4+ layers.
- Limit: this is a two-terminal shunt, so the taps sit near the current path. Pad-spreading error is not quantified; calibrate ISP/ISN and INA readings on the bench.

## Power estimates at 5 A
| Element | Resistance | Drop | Heat |
|---|---|---|---|
| R301 | 10 mOhm | 50 mV | 250 mW |
| PORT_RAW band | 0.6 mOhm | 3 mV | 15 mW |
| F 5V_PORT pour | 0.22 mOhm | 1 mV | 5 mW |
| 7 vias to L4 (about 0.71 A each) | 0.14 mOhm | 0.7 mV | 4 mW |
| Pin 11 stub, 0.25 x 0.65 mm, if it carried all 5 A | 1.27 mOhm | 6 mV | 32 mW |
| SW2 neck, 0.38 x 1.0 mm, at 5 A DC | 1.29 mOhm | 6 mV | 32 mW |

Via counts: V_HV 12, PGND input 10, PGND output 14, VOUT 5 (2 of them via-in-pad), PGND bar 2 via-in-pad.
Watch: the pin 11 stub and SW2 neck are short and narrow. IPC-2221 width charts do not fit lengths this short, and inductor RMS current exceeds 5 A, so check them with a thermal camera.
Inner copper is only 15.2 um. The L4 path, port switches and connector VBUS are not routed, so full-load drop and heating are still unverified.

## System gates still open (`docs/netlists/sheet-3.md`)
Layout resolves none of these: 5 A limit margin, startup from a 3 A laptop source into 2640 uF, FRS dip at the connector, and longer sink-path intervals. FRS is not validated.

## J7 and H3 (provisional PCB placement, no enclosure claim)
See `J7_H3_edge_dimensions.png`. These are inputs to a future enclosure.
- J7 centre 20.0 mm from the left edge, courtyard 9.5 to 30.5 mm, reaching the bottom edge.
- H3 at (4.5, 95.5), pad edge 2.5 mm from the J7 courtyard. H3 was not moved. Next connector, J2, starts at x = 38.7.
- Plug and cable access are not checked against a real plug or housing.

## J7 band audit
`audit_j7_band.py`: 219 tracks and vias, 0 crossings today. Only C1026 and R1008 have pads in the band, CHASSIS on the inside and GND on the outside as intended. Named future exceptions: `3V3`, `J7_YEL`, `J7_ORN`, `J7_GRN`. The LED cathode nets are on that list as well as 3V3, because pins 13, 15 and 17 sit inside the band. Their return path and clearances get specified when they are routed. No L2/L5 CHASSIS pour was added. J7 shield routing is not done.

## Passive distance audit
`build/passive_distance_audit.csv`: 341 two-pad parts. This is straight-line distance, a placement metric only, and not a completed pin-by-pin electrical audit.
- Decouplers: 66 of 125 are over 3 mm from the nearest pin on their rail. Many are bulk parts; each needs review. Clearest: C342 17.8 mm (U7, 1V15), C345 17.5 mm (U9, 1V2), C305 12 mm (U10 pin 3).
- Feedback: R323 8.3 mm (U11), others 3.4 to 3.8 mm. R321 is flagged only by a net-name match.
- ESD ICs: worst pin 9.0 mm (U27 to J5), 8.9 (U41 to J6), 8.6 (U33 to J6), 8.2 (U40 to J6).
- Crystals: worst pin 5.4 mm (Y1 to U7), then 5.14 (Y2) and 5.12 (Y3).
- Termination and straps: not separately assessed; see the CSV.

## Not done in this stage
USB 10 Gbps, DisplayPort, HDMI and Ethernet escapes and their reference-plane continuity; connector VBUS; L3 rails; CHASSIS routing; other regulators; silkscreen.

## Decisions needed
1. U10 pin 3 has no local capacitor. The nearest, C305, is 12 mm away, while TI asks for the input capacitor close to VIN and PGND. Recommended: add a 100 nF at pin 3, which takes the schematic to 415 parts.
2. Via-in-pad in U10's bars (4 vias, 0.3 mm drill). Recommended: order them filled and capped, or solder may wick away from the pads. This adds cost.
3. R1007 sits inside the J7 barrier on an LED net. Keep it there as a named exception, or move it out?

## Project-file incident
At 20:43 on 2026-11-04 `usb-c-hub.kicad_pro` was overwritten by a default file with no design rules and no net classes, the same minute KiCad wrote its backup zip and while the headless KiCad was failing to start. The cause is likely that server, but this is not proven. Restored from `usb-c-hub-backups/usb-c-hub-2026-11-04_204327.zip`; the overwritten file is in `build/backup/pro_wiped_20261104/`. Check this file's rules after any headless KiCad start: DRC jumped to 667 violations without them.
