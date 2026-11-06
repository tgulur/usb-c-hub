# Fab checklist and open questions

The fab is chosen. Nothing below is confirmed by written reply or by a DFM review yet. No order has been started and no file has been uploaded.

## Order configuration to use
| Setting | Value | Status |
|---|---|---|
| Layers, thickness | 6, 1.6 mm order thickness | Design input |
| Stackup code | 06161H-3313 in the fab's list | Selected from its published table; not yet checked in its calculator |
| Published build | 35 um outer; 0.0994 mm 3313 (Dk 4.1); 0.55 mm core (4.6); 0.1088 mm 2116 (4.16); 0.55 mm core; 0.0994 mm 3313; 35 um outer; 15.2 um inner copper | KiCad stackup updated to match. About 1.54 mm by layer sum |
| Copper | 1 oz outer, 0.5 oz inner | Default. 1 oz inner may need a different stackup code |
| Controlled impedance | To be turned on | Not priced |
| Finish | ENIG | From `usb-c-hub.fab.json` |
| Assembly | To be decided | Open |
| Filled, capped vias | Published as the free default for 6 to 20 layers | Must be confirmed on the actual order screen |

## Calculator run still to do
Not run. The Backplane browser is still closed to this thread, and no other session has produced an output. Impedance gate open. The pair stays at a provisional 0.1524 / 0.1651 mm.

Use the fab's current calculator and save the result page or screenshots with the date and full configuration. Settings: Rigid, 6 layers, 1.6 mm, inner 0.5 oz, outer 1 oz, mil, Differential Pair (Non coplanar).

| Case | Target | Signal / ref | Spacing | Returned stackup | Width | Gap | Date |
|---|---|---|---|---|---|---|---|
| 1 | 90 ohm | L1 / L2 | 6.5 mil (0.1651 mm) | | | | |
| 2 | 90 ohm | L6 / L5 | 6.5 mil (0.1651 mm) | | | | |
| 3 | 100 ohm | L1 / L2 | 8.5 mil (0.2159 mm) | | | | |
| 4 | 100 ohm | L6 / L5 | 8.5 mil (0.2159 mm) | | | | |

Rules for the result:
- If the returned code is not 06161H-3313, do not copy widths into KiCad. First compare dielectric thickness, material and copper.
- A calculator output is a design input, not a measurement. The stackup and geometry still need the fab's DFM and order confirmation.
- After it arrives: assess the J4 breakout as well as the constant-gap run, update impedance rules deliberately, rerun DRC. Fabrication release stays separate from staged promotion.

### Coplanar or not, for the routed pair
From `pair_lateral.py`, on the candidate board. The non-coplanar case assumes no close same-layer ground. No top-layer GND pour is near this pair today, but that does not cover the J4 breakout, where lands and the U25 GND lands sit close. See `stage_u10_report.md`.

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
