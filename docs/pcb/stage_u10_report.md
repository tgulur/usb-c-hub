# Stage U10 review candidate (2026-11-05)

Status: provisional routing candidate for review. **Not promoted to the canonical board.** Not electrical, high-speed, manufacturing or full-board sign-off.
Candidate files: `build/review/`, git branch `review/stage-u10-cleanup`. Hand figures are estimates; CAD lengths are measured from tracks and exclude package and pad interiors.

## Checks on the candidate
| Check | Result |
|---|---|
| Netlist | 415 parts, 489 nets. Two no-connect nets are gone because U25 lands 6 and 7 joined RX_N and RX_P |
| ERC | 0 errors, 977 library warnings |
| DRC, zones filled | 0 errors, 0 parity, 2 warnings (`L3 1V15`, `L3 1V2`) |
| Missing links, from copper | 1,076. Method: `connectivity.py` joins pads, tracks, vias and filled zones net by net. A track connects to a pad if its end is in the pad or it crosses the pad centre. Scope: whole board. It replaces KiCad's list, which stops at 499 |
| Project rules | 0 differences |
| U10 block, `check_u10_block.py` | 0 failures: single AGND tie, sense vias clear of same-net pours, four via-in-pad holes |

## Routing-quality gate
The screenshot you mentioned did not reach this thread, so this review used native board coordinates and per-net data. `route_quality.py`, over all routed copper:
| Measure | Before | After |
|---|---|---|
| Segments off the 45-degree grid | 41 | 4 |
| Bends other than 45 or 90 degrees | 32 | 0 |
| Hairpins | 2 | 0 |
| Vias | 118 | 118 |

Segments rose from 131 to 145 only because the RX pair was extended. Before/after views: `build/renders/stage_u10/before_*.png`, `after_*.png`.
Neither power necks nor loops changed: pours are the same, gate lengths stayed Q3 25.4 mm and Q4 10.4 mm, and sense taps stayed on the pads. Control row and C323 moved 0.2 mm or less to fit direct 45-degree exits for ILIM, MODE and FB.

### Odd routes that remain
| Route | Why it stays |
|---|---|
| BB_SW2, (20.4, 47.75) to (21.4, 48.0), 0.25 mm | Bridges pin 21 to bar 25, whose centres differ by 0.25 mm. A 45-degree version comes too close to pin 22 |
| ISN stub, (23.95, 46.33) to (24.3, 45.95) | Fixed by pin 13 and its sense via; sits beside C309 |
| ISP stub, (23.95, 46.88) to (24.2, 46.9) | Pin 12 to its sense via, which must stay clear of the PORT_RAW pour |
| Q3 gate stub, (4.75, 62.2) to Q3.4 | 0.06 mm offset from via to pad centre |
| RX_N short jogs at U7 and U25 | Pair goes from 0.4 and 0.5 mm pad pitch to its 0.3175 mm pitch |

## ESD straight-through, U25 only
- New symbol `usb-c-hub-ports:TPD4E02B04_FT`, in the project library and sheet. Pins 6, 7, 9, 10 are passive rather than no_connect. Other ESD parts keep the original symbol.
- Map, checked against TI's top-view pinout and the board's land coordinates: 1 and 10, 2 and 9, 4 and 7, 5 and 6 sit opposite each other at the same X. No internal link is assumed.
- Only lands crossed by a signal are tied: 7 to RX_P, 6 to RX_N. Lands 9 and 10 stay flagged no-connect. TX is not routed through U25 yet.
- TI land dimensions were not compared with the footprint.
- Copper proof: P net one group, U7.39, J4.6, U25.4, U25.7. N net one group, U7.40, J4.5, U25.5, U25.6.

## Placement blockers
- U20, U23 rotated 180 degrees. Their reversal is gone: C1 and C2 RX2 and TX2 lanes now read OK.
- TX AC caps pulled into side-by-side pairs at their U7 pins: C724/5, C726/7, C728/9, C730/1, C732/3, pad 1 toward U7, 1.02 mm pitch. Before, C726 and C727 were about 10 mm apart. Whether the hub maker wants these near the transmitter was not confirmed; no USB7206 layout guide was found.
- Side effect: 29 auto-placed parts moved. Largest increases to their nearest pin: D701 3.99 to 5.76 mm, R330 2.42 to 3.97 mm. These are unreviewed and need a look when that block routes.
- Worst ESD straight-line distances are unchanged and still need review by exposed path: U27 to J5 9.0 mm, U41 to J6 8.9, U33 to J6 8.6, U40 to J6 8.2.

## Pair order, reconciled
The earlier 15 of 33 (end to end) and 36 of 75 (part to part) were different counts. The 75 spans treated ESD parts as ends, which double-counted and misread them. `audit_pair_order.py` now works per lane and treats ESD parts as crossed. Current result, `build/review/pair_order_audit.txt`, 33 lanes:
| Verdict | Count | Lanes |
|---|---|---|
| OK | 14 | Includes USB3_A1_RX, C1 and C2 RX2 and TX2, TMDS, MDI0, MDI2 |
| ESD order | 2 | J1_RX1 at U44, USB3_A2_RX at U27 |
| Reversal | 13 | C1 and C2 RX1, TX1; USB3_C1_RX, USB3_C2_RX; MDI1, MDI3; USB 2.0 five lanes |
| Not two ends | 4 | J1_TX1, J1_TX2, USB3_A1_TX, USB3_A2_TX; their other end is past caps |

P/N labels: J2 and J4 pin names match the USB-C and USB-A pin functions in the netlist. Footprint order was not compared with the connector makers' drawings. Lanes through AC caps have different net names, so the audit does not follow them. By hand: USB3_C1_TX and USB3_C2_TX are reversals; USB3_A1_TX is OK.
Nothing has been swapped. TI SLLA414A lists polarity reversal allowed on USB SS TX and RX and not allowed on USB 2.0 or HDMI. Each swap would still need verifying at the receiver.

## Representative path, USB3_A1_RX, J4 to U25 to U7
- F.Cu over L2, no layer change, no vias, so no return vias are needed.
- CAD length: P 24.44 mm, N 26.05 mm, skew **1.62 mm, about 9.6 ps** at an estimated 5.94 ps/mm. J4 to U25 is the source; U25 to U7 is 18.41 and 18.52 mm. Package and pad interiors are not included.
- Geometry: 0.1524 mm width, 0.1651 mm gap, not yet from the fab's calculator.
- Reference: 2,537 samples along both tracks, no L2 void. L3 is 3V3 and L4 is 5V_PORT beneath L2; L2 is the reference, so their boundaries do not matter here.
- No serpentine was added. Budget found: TI SLLA414A recommends 5 mil (0.127 mm), so this exceeds that guidance by about 13 times. That is a generic figure. No USB7206 number was found.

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

## J7 band, `audit_j7_band.py`
Boundary now comes from the board's own keepouts, with exact track, via and pad geometry. 131 tracks and 118 vias: 0 crossings. Pads in band: C1026 and R1008 only. Named future crossings: 3V3, J7_YEL, J7_ORN, J7_GRN, each with a return and 0.5 mm clearance rule. Plug access remains provisional. No L2/L5 CHASSIS pour, no chassis or enclosure assumed.

## Ignored DRC checks
| Check | Count | Disposition needed |
|---|---|---|
| `lib_footprint_issues` | 199 at last count | Library table; fix configuration, re-run |
| `lib_footprint_mismatch` | Not reached | Runs after the line above |
| `silk_over_copper`, `silk_overlap` | 62, 41 at last count | Silkscreen pass |
| `silk_edge_clearance`, `text_height`, `text_thickness` | 0 each at last count | Enable at silkscreen pass |
| `missing_courtyard`, `track_not_centered_on_via`, `tuning_profile_track_geometries`, `footprint_filters_mismatch`, `footprint_type_mismatch` | Not counted | Review each at sign-off |

## Stackup
The fab's code 06161H-3313 is selected from its published table. KiCad's L3-L4 prepreg was wrong at 0.15 mm, and is now 0.1088 mm (Dk 4.16). L1-L2 is unchanged. `fab_questions.md` holds the configuration, via review, calculator inputs and open questions. Calculator output is still missing, and net class widths are unchanged until it exists.

## Not done
Calculator run. Fab replies. C325 capacitance data. Library configuration. Other pairs and rails. Tracker: `open_gates.md`.

Sources: [TI SLLA414A](https://www.ti.com/lit/an/slla414a/slla414a.pdf), [TI TPD4E02B04](https://www.ti.com/lit/ds/symlink/tpd4e02b04.pdf), the fab's published impedance and via-in-pad pages.
