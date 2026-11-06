# Stage U10 review candidate, revision 2 (2026-11-05)

Status: **not promoted.** Isolated in `build/review/` and git branch `review/stage-u10-cleanup`. Canonical board and schematic unchanged. Not high-speed, power or fabrication sign-off.

## Checks on this revision
| Check | Result |
|---|---|
| Netlist | 415 parts, 489 nets |
| ERC | 0 errors, 976 library warnings (571 symbol, 405 footprint) |
| Schematic-to-board parity | 0 issues |
| DRC, zones filled | 0 errors; warnings: `L3 1V15`, `L3 1V2` isolated |
| Copper connectivity | 1,076 missing links, a progress metric only, not a replacement for final KiCad connectivity and DRC |
| U10 block check | 0 failures |
| J7 band | 0 crossings; pads in band C1026, R1008 only |
| Route quality | Off-grid segments 4; odd bends 0; hairpins 0; 13 short jogs, all pair fans and pad entries |

The 12 ignored DRC checks stay ignored and open, with the same counts as before.

## Before and after
`canonical` is the current board. It only routed J4 to U25, so its pair figures are not comparable with the full path. `previous` is the first candidate. `revised` is this one.

| Measure | canonical | previous | revised |
|---|---|---|---|
| Buck loop area, mm2 | 27.8 | 27.8 | 27.8 |
| Buck loop path, mm | 20.2 | 20.2 | 20.2 |
| Output loop area, mm2 | 5.0 | 5.0 | 5.0 |
| Output loop path, mm | 9.6 | 9.6 | 9.6 |
| Q3 gate length, mm | 25.4 | 25.43 | 25.43 |
| Q4 gate length, mm | 10.37 | 10.38 | 10.38 |
| SW2 bridge track width, mm | [0.25] | [0.25] | [0.25] |
| SW1 top copper, mm2 | 53.7 | 53.7 | 53.7 |
| SW2 top copper, mm2 | 7.2 | 7.2 | 7.2 |
| Pin 11 stub width, mm | [0.25] | [0.25] | [0.25] |
| R301 pad 1 sense taps | [(26.3, 42.9), (26.3, 44.1)] | [(26.3, 42.9), (26.3, 44.1)] | [(26.3, 42.9), (26.3, 44.1)] |
| R301 pad 2 sense taps | [(31.1, 43.35), (31.1, 44.1)] | [(31.1, 43.35), (31.1, 44.1)] | [(31.1, 43.35), (31.1, 44.1)] |
| L2 copper around U10 stage, % | 96.2 | 96.2 | 96.2 |
| Pair: P, N CAD length, mm | (6.03, 7.54) | (24.44, 26.05) | (24.92, 24.92) |
| Pair: N minus P, mm | 1.506 | 1.616 | 0.0 |
| Pair: estimated skew, ps | 8.9 | 9.6 | 0.0 |
| Pair: widths, mm | [0.1524] | [0.1524] | [0.1524] |
| Pair: gap at design pitch, % of P | 63 | 80 | 82 |
| Pair: gap min, median, max, mm | (0.168, 0.168, 0.918) | (0.165, 0.165, 0.918) | (0.165, 0.165, 1.445) |
| Pair: L2 samples, voids | (683, 0) | (2537, 0) | (2502, 0) |
| Pair: unintended stub ends, P and N | {'P': 0, 'N': 0} | {'P': 0, 'N': 0} | {'P': 0, 'N': 0} |

The pair is 2,502 samples on continuous L2. The gap is at the design value for 82% of P's length; the rest is the deliberate fan at J4, U25 and U7. No power pour, power track width or Kelvin tap changed.

## Skew
Breakout rework fixed it, with no meander. J4's lands now converge symmetrically to x = 87, and the pair turns coupled. U25 and U26 moved up 1 mm to make room for that.
- CAD length, corresponding J4 land to U7 land: P 24.92 mm, N 24.92 mm.
- This excludes delay inside J4's contacts, U25's capacitance and U7's package and die. None of those was found published, and U25's and U7's are equal or unknown, not measured. The residual electrical skew is unknown.
- The gate stays open for signal-integrity review. TI's 5 mil is a recommendation, not a USB7206 limit. No USB7206 figure was found: the hub maker's AN26.2 download was refused, and the 58-page datasheet copy has no skew or polarity guidance.
- Trade-off: exposed J4-to-U25 trace is 8.18 mm on each line, up from about 6 to 7.5 mm. TX should improve because U25's TX lands are now centred on J4.8 and J4.9, but TX is not routed.

## U25 land pattern, against TI DQA0010A (drawing 4220328/A)
**The previous footprint did not match TI's.** U25 now uses `usb-c-hub-out:USON-10_TI_DQA0010A`.
| Item | TI | KiCad USON-10 used before | New footprint |
|---|---|---|---|
| Pitch | 0.5 mm | 0.5 | 0.5 |
| Row centres | 0.835 mm | 0.77 | 0.835 |
| I/O and NC land | 0.565 x 0.2 mm | 0.55 x 0.3 | 0.565 x 0.2 |
| GND lands 3, 8 | 0.565 x 0.4 mm | 0.55 x 0.3 | 0.565 x 0.4 |
| Corner radius | 0.05 mm | Library ratio | 0.05 |
| Numbering, top view | 1 to 5 one side, 6 to 10 opposite | Same | Same |
| Mask | Non-mask-defined preferred, opening 0.07 max | Board mask expansion 0 | Same |
| Paste, 0.1 mm stencil | Lands 1:1; lands 3, 8 at 0.36 tall | 1:1 all | Matches TI |
| Body | 2.5 x 1.0 mm nominal | Same | Same |

- **4 to 7, 5 to 6:** opposite each other at the same X, as in TI's top view and on the board. Tied externally in copper and schematic; no link inside the part is implied. Lands 9 and 10 stay no-connect. TX is not routed through U25 yet.
- **P and N stay separate:** P is U7.39, J4.6, U25.4, U25.7. N is U7.40, J4.5, U25.5, U25.6. Copper-derived, one group each.
- **Not copied to other parts:** U19, U20, U22, U23, U27 and the rest keep the old footprint and symbol. They share the same mismatch, which needs a decision. TPD4E05U06 also uses the old footprint and its land pattern has not been compared.

## Changed footprints: all 21, against the canonical board
| Class | Parts | Why |
|---|---|---|
| Rotation | U20, U23 | 180 degrees, fixes ESD pin order against J2, J3, U4, U5 |
| TX cap pairs | C724 to C733 (10) | Side by side at U7 pins |
| Breakout | U25 (+1.25, -1.0 mm, and new footprint), U26 (+0.8, -1.0 mm) | Removes breakout skew; U25 centres TX on J4 |
| U10 nudges | R302, R303, R307, R308, R309, C323, C324 (0.2 mm or less) | Direct 45-degree exits |
| Incidental | **None** | 33 parts the auto-placer would have moved are held at canonical positions |

D701 and R330 are back at their canonical places, so their longer distances are gone. Their placement is still not specifically reviewed.
Two earlier moves were reworked: C724 to C727 moved to x = 68.4 to stay clear of C723, and C732/C733 moved to y = 51.4 to stay clear of R715.

## TX AC caps, U7 chains
| U7 pins | Caps | Goes to | Cap pair centred on pins | Exit length P, N |
|---|---|---|---|---|
| TX1, 7/8 | C724/C725 | U8, Ethernet bridge | Yes | 1.28, 1.28 mm |
| TX2, 16/17 | C726/C727 | U4, J2 | Yes | 1.28, 1.28 |
| TX3, 29/30 | C728/C729 | U5, J3 | Yes | 2.68, 2.68 |
| TX4, 36/37 | C730/C731 | U25, J4 | Yes | 2.68, 2.68 |
| TX5, 83/84 | C732/C733 | U27, J5 | Yes | 2.28, 2.28 |

All five sit on the U7 transmitter side of their link. No hub-maker text requiring a particular distance was found, so that part stays open. Figures are pad distances, not routes. Not moved: C401/C402 (8.29 mm apart), C403/C404, C405 to C414, C1020/C1021. Those pairs still need the same review, including which end transmits.

## Pair order
The audit now follows AC caps. `pair_order_audit.txt`, 42 lanes: OK 22; ESD order 4; reversal 15; not traced 1 (INA sense, which is not a lane).
Previously untraced lanes are now followed: USB3_A1_TX and J1_TX2 OK; USB3_A2_TX and J1_TX1 ESD order at U27 and U44. **No P/N swap was made and this audit authorises none.**
| Group | Lanes | Position |
|---|---|---|
| USB 2.0 | A1, A2, C1, C2, UP | Polarity must be physically correct. TI lists reversal as not allowed. A layer-swap crossing is needed; for A1, it passes under the RX run at J4, but no route has been drawn, so routability is not shown |
| SuperSpeed | C1, C2 RX1, TX1 at J2, J3; USB3_C1/C2 RX, TX at U7 | TI's general note allows SS polarity reversal. No USB7206 or HD3SS3220 statement was checked. Evidence needed per device |
| Ethernet | MDI1, MDI3 | Separate review, PHY-specific |

### Connector footprints against makers' views
- J4, J5: Hroparts U-A-39SS-W-1. Drawing's order 9, 1, 8, 2, 7, 3, 6, 4, 5 at 1.00 mm pitch and 1.60 x 0.70 mm lands matches the footprint, with the PCB edge on the same side. Pin functions are per the USB-A standard; the drawing does not name them.
- J1, J2, J3, J8: Molex 105450-0101. The drawing could not be downloaded. Still open.

## Fab and calculator
**Calculator not run: the browser is still closed to this thread.** No width was invented. The 0.1524 / 0.1651 mm geometry stays provisional and must not be copied to other lanes. Selected code and exact inputs are in `fab_questions.md`.

Lateral clearance of the routed pair, `pair_lateral.py`: no pour on F.Cu within 4 mm. Nearest same-layer ground is pad U25.3 at 0.224 mm, at the U25 lands. Nearest other net is pad U7.38 at 0.224 mm, at the U7 lands. So the constant-gap run matches a non-coplanar case today, but the pad regions do not, and a later top-layer GND pour would change this. Any such pour must keep lateral clearance or be calculated as coplanar.

## Still open
See `open_gates.md`: C325 DC-bias, J7 plug access, 5 A, startup, FRS, via-in-pad manufacture, power necks, thermal, ignored checks, library warnings.

Sources: [TI SLLA414A](https://www.ti.com/lit/an/slla414a/slla414a.pdf), [TI TPD4E02B04](https://www.ti.com/lit/ds/symlink/tpd4e02b04.pdf), Hroparts U-A-39SS-W-1 drawing through the fab's parts listing, [USB7206C datasheet copy](https://www.farnell.com/datasheets/4807606.pdf).
