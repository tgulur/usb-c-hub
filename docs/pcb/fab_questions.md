# Questions for the fab and assembler

Send these and keep the written replies. Nothing here is confirmed yet. Board: 130 x 100 mm, 6 layers, 1.6 mm, ENIG, quantity up to 5.

## U10 via-in-pad
Four vias sit in U10's exposed bars (0.45 mm pad, 0.3 mm drill, through, top to bottom). Coordinates are in `usb-c-hub.kicad_pcb` with its 50 mm origin offset removed:
| Via | Net | X (mm) | Y (mm) | Pad |
|---|---|---|---|---|
| V1 | GND | 21.6 | 48.625 | U10.24 |
| V2 | GND | 22.4 | 48.625 | U10.24 |
| V3 | PORT_RAW | 21.6 | 47.375 | U10.26 |
| V4 | PORT_RAW | 22.4 | 47.375 | U10.26 |

Requested: filled and copper-capped (plated over), flush on both sides.
1. Can you do this on this six-layer build, and on only these four vias? What does it add to cost and lead time?
2. Assembler: is it acceptable under a QFN-style land of 1.43 x 0.38 mm with this pitch? What flatness or dimple limit applies?
3. If you cannot, say so. We will move the vias off-pad and reroute before assembly rather than leave open holes.

## Stackup and impedance
Current KiCad model:
| Layer | Copper | Dielectric below | Dk in model |
|---|---|---|---|
| L1 F.Cu | 35 um | 0.0994 mm prepreg | 4.1 |
| L2 GND | 15.2 um | 0.55 mm core | 4.6 |
| L3 logic rails | 15.2 um | 0.15 mm prepreg | 4.2 |
| L4 power | 15.2 um | 0.55 mm core | 4.6 |
| L5 GND | 15.2 um | 0.0994 mm prepreg | 4.1 |
| L6 B.Cu | 35 um | | |

4. Which of your standard six-layer stackups is closest? Please give finished thicknesses, Dk at about 5 GHz, and copper weights.
5. Can inner layers be 1 oz, especially L4, which carries up to 5 A? Cost and lead-time change?
6. For L1 over L2 and L6 over L5 at your finished stackup, what width and gap give 90 ohm and 100 ohm differential? Our current values: 0.1524/0.1651 mm and 0.127/0.2159 mm.
7. Do you offer controlled-impedance with test coupons at this quantity, and at what tolerance?

## Narrow copper
8. Please review these at 1 oz finished outer copper: pin 11 stub 0.25 x 0.65 mm, SW2 neck 0.38 x 1.0 mm, sense tracks 0.15 mm with 0.127 mm clearance, and sense vias about 0.1 mm from same-net pours.
