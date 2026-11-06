# Sheet 4: upstream_port notes

Tables: [tables_sheet4.md](tables_sheet4.md). Machine-readable: [sheet4_upstream_port.csv](sheet4_upstream_port.csv). KiCad's export of Sheets 1-4: [usb-c-hub_sheets1-4.net](usb-c-hub_sheets1-4.net). Generators: `docs/schematic/gen_sheet4.py`, `gen_lib_ports.py`.

Drawn in KiCad, not built. EQ settings need a bench check with real cables.

## Results

| Check | Result |
|---|---|
| KiCad export against expected nets, Sheets 1-4 | 200 of 200 parts, 225 of 225 nets |
| Footprint pads against netlist pins | All Sheet 4 parts match |
| ESD nets | Every U44, U45, U17 and U18 signal net touches J1 (checked in the generator) |
| ERC with all libraries loaded | 3 errors, 4 warnings |

ERC errors: `PORT_RAIL_PG`, `USB2_UP_P`, `USB2_UP_N`, all waiting on sheets not drawn. Warnings: the 4 DRAIN labels. `VBUS_HOST`, `HOST_CC1` and `HOST_CC2` now resolve to U2.

## Choices that differ from the request

| Asked | Used | Why |
|---|---|---|
| J1 GCT USB4105 or equivalent | Molex 1054500101, same as J8 | USB4105 is a USB 2.0 connector with no SuperSpeed contacts. The Molex 5 A rating is still unconfirmed |
| TPD4E02B04 on SuperSpeed and CC | TPD4E02B04 on SuperSpeed only; TPD4E05U06 on CC, SBU, D+/D- | TPD4E02B04 works to 3.6 V and CC carries VCONN up to 5.5 V |
| TPD4E012DRYR option | Not used | Not in the fab's stock |
| 100 nF on DP and USB TX | Those, plus SSRX and AUX | TI's figure 27: U13's outputs are all AC coupled |

## Lane routing (TI table 4)

MUX_CTL1 = H, MUX_CTL0 = H selects USB 3.2 + 2 DP lanes.

| MUX_FLIP | USB on J1 | DP0 from | DP1 from |
|---|---|---|---|
| L | TX1, RX1 | TX2 | RX2 |
| H | TX2, RX2 | TX1 | RX1 |

DP2 and DP3 are open. AC caps: C401-C404 connector TX, C405-C408 hub, C409-C412 DP, C413-C414 AUX. Connector RX lines have none because the laptop's transmitter has them. **Sheets 5 and 7 must not add caps on these lines.**

## Straps

| Pin | Level | Setting |
|---|---|---|
| I2C_EN | Tied low | GPIO mode |
| EQ1, EQ0 | R, open | 6.6 dB, laptop to U13 |
| SSEQ1, SSEQ0 | R, open | 5.1 dB, hub to U13 |
| DPEQ1, DPEQ0 | R, R | 6.5 dB |
| EN | R409 100k, C419 100 nF | Rises about 10 ms after 3V3; levels are sampled on this edge |

R is 20k to ground. These are TI's example values, whose channel has longer traces than this board will.

## Open issues

1. **U2 firmware must drive the mux.** U13 starts in USB mode, and TI asks for CTL0 to pulse high then low to leave it when nothing is attached. MUX_* must follow TI's table 2. The 4-lane setting (CTL1 = H, CTL0 = L) drops USB, so advertise pin assignment D only.
2. **`DP_HPD` has no driver yet.** U13 pin 32 and U2 pin 30 are both inputs for it. Sheet 5 must drive it from the bridge.
3. **VBUS shorted to CC or SBU.** A 5.5 V ESD array will conduct if a damaged cable puts 20 V on these lines. The owner chose not to add a short-to-VBUS protector.
4. **`USB2_UP_P/N` go to Sheet 7.** They were not in the request but J1 needs them.
5. **Layout:** ESD right at J1, with U44 and U45 flow-through; 90 ohm pairs; symmetric cap placement; 0402 caps on 10 Gbps lines add a small impedance dip, so check it in the stackup.
6. **R403, R404 2 MOhm** is an extended part in the fab's stock, with no basic option. Value tolerance is not critical.
