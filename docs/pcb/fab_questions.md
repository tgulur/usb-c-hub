# Fab checklist and open questions

The fab is chosen. Nothing below is confirmed by written reply or by a DFM review yet. No order has been started and no file has been uploaded.

## Order configuration to use
| Setting | Value | Status |
|---|---|---|
| Layers, thickness | 6, 1.6 mm order thickness | Design input |
| Stackup code | 06161H-3313 in the fab's list | Stated by the owner; order confirmation still open |
| Published build | 35 um outer; 0.0994 mm 3313 (Dk 4.1); 0.55 mm core (4.6); 0.1088 mm 2116 (4.16); 0.55 mm core; 0.0994 mm 3313; 35 um outer; 15.2 um inner copper | KiCad stackup updated to match. About 1.54 mm by layer sum |
| Copper | 1 oz outer, 0.5 oz inner | Default. 1 oz inner may need a different stackup code |
| Controlled impedance | To be turned on | Not priced; order setting not confirmed |
| Finish | ENIG | From `usb-c-hub.fab.json` |
| Assembly | To be decided | Open |
| Filled, capped vias | Published as the free default for 6 to 20 layers | Must be confirmed on the actual order screen |

## Impedance basis
Owner-provided impedance estimates accepted for staged layout; no archived calculator result from the fab or fabrication confirmation. These are not calculator output, measured impedance or independently verified results, and they do not prove every routed span meets an interface tolerance.

The layout-calculation decision is closed by the owner. The fab's process and controlled-impedance confirmation is a separate gate, still open.

Stated stackup: 06161H-3313, 6 layers, 1.6 mm, 1 oz outer, 0.5 oz inner. L1-L2 and L5-L6 3313 prepreg 0.0994 mm (3.913 mil), Dk 4.1. L3-L4 2116 prepreg 0.1088 mm, Dk 4.16. Estimates dated 2026-11-05.

| Case | Target | Layer / ref | Stated stackup | Estimated nominal width | Gap | Board rule, and its estimate | Date |
|---|---|---|---|---|---|---|---|
| 1 | 90 ohm | L1 / L2 | 06161H-3313 | 5.55 mil (0.1410 mm) | 6.50 mil (0.1651 mm) | 6.00 mil (0.1524 mm), 86.6 ohm, -3.8% | 2026-11-05 |
| 2 | 90 ohm | L6 / L5 | 06161H-3313 | 5.55 mil (0.1410 mm) | 6.50 mil (0.1651 mm) | 6.00 mil (0.1524 mm), 86.6 ohm, -3.8% | 2026-11-05 |
| 3 | 100 ohm | L1 / L2 | 06161H-3313 | 4.72 mil (0.1200 mm) | 8.50 mil (0.2159 mm) | 5.00 mil (0.1270 mm), 97.5 ohm, -2.5% | 2026-11-05 |
| 4 | 100 ohm | L6 / L5 | 06161H-3313 | 4.72 mil (0.1200 mm) | 8.50 mil (0.2159 mm) | 5.00 mil (0.1270 mm), 97.5 ohm, -2.5% | 2026-11-05 |

Width decision: the staged layout keeps 0.1524 / 0.1651 mm for the 90 ohm class (estimate 86.6 ohm) and 0.1270 / 0.2159 mm for the 100 ohm class (estimate 97.5 ohm). Widths do not change merely because the table also lists narrower nominal-target widths.

### Coplanar
Regular pair runs are treated as non-coplanar. `usb-c-hub.kicad_dru` keeps outer-layer GND pours 1.0 mm from USB_SS_90 and DP_HDMI_ETH_100 pairs. Unavoidable local pad-breakout deviations are documented; so far, 0.224 mm at U25's GND lands and U7.38.

## U10 via-in-pad review
Published requirements read from the fab's article; its table is garbled in extraction, so re-read it on the page.
| Check | Requirement read | Board | Result |
|---|---|---|---|
| Hole | 0.2 to 0.5 mm | 0.3 mm | Meets |
| Via diameter | 0.45 mm with 0.3 mm hole listed as free | 0.45 mm | Meets |
| Annular ring | 0.05 min, 0.075 preferred | 0.075 mm | Meets preferred |
| Distance to regular plated holes | More than 0.45 mm | Other vias 0.8 mm or more, centre to centre; no other plated hole nearby. If every via is filled, the rule may not apply | Likely meets; confirm |
| Land | Not stated | Via diameter 0.45 mm exceeds the 0.375 mm land by 0.0375 mm each side | **Question 2** |
| Fill | "Plugged with epoxy"; conductive fill not stated | No conductive fill is assumed | **Question 3** |

| Via | Net | X | Y | Land |
|---|---|---|---|---|
| V1 | GND | 21.6 | 48.625 | U10.24 |
| V2 | GND | 22.4 | 48.625 | U10.24 |
| V3 | PORT_RAW | 21.6 | 47.375 | U10.26 |
| V4 | PORT_RAW | 22.4 | 47.375 | U10.26 |

## Questions for the fab's support or engineering review
1. Do uploaded KiCad files on a six-layer order produce filled, copper-capped vias at these four places, and does it apply to every via on the board?
2. Via copper overhangs the 0.375 mm land by 0.0375 mm each side. Is this acceptable with the mask opening, and how should we draw it?
3. Is the fill non-conductive epoxy? What cap flatness or dimple limit applies under a 1.43 x 0.38 mm land?
4. Assembly: any issue soldering U10's bars with these capped vias?
5. Is 1 oz inner copper orderable with an impedance-controlled stackup close to 06161H-3313? Which code? What finished thickness?
6. What are finished inner and outer copper thicknesses, as built?
7. Will the fab review these features: 0.25 x 0.65 mm stub, 0.38 x 1.0 mm neck, 0.15 mm sense tracks at 0.127 mm clearance?
8. What verification of impedance is available at this quantity (coupon, report)?
