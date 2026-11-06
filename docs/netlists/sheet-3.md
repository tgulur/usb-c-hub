# Sheet 3: power_rails notes

Tables: [tables_sheet3.md](tables_sheet3.md). Machine-readable: [sheet3_power_rails.csv](sheet3_power_rails.csv). KiCad's own export of all drawn sheets: [usb-c-hub_sheets1-4.net](usb-c-hub_sheets1-4.net).

Drawn in KiCad, not built. Compensation and FET choices below are calculations and need bench checks.

## Frozen baseline

- `gen_sheet3.py` re-runs the frozen `gen_schematic.py` and stops unless Sheets 1 and 2 come out byte-identical.
- `usb-c-hub.kicad_sch` (root) is outside the freeze because it gains a sheet each time. The temporary PWR_FLAGs are gone.
- Sheet 3 parts live in a separate library, `lib/usb-c-hub-power`.

## Results

| Check | Result |
|---|---|
| KiCad export against expected nets, Sheets 1-4 | 200 of 200 parts, 225 of 225 nets |
| Library footprint pads against netlist pins | All Sheet 3 parts match |
| ERC with all libraries loaded | 3 errors, 4 warnings, all pending sheets or thermal labels |

ERC errors: `PORT_RAIL_PG` (port sheets), `USB2_UP_P`, `USB2_UP_N` (Sheet 7). Warnings: the 4 DRAIN labels, as before.

## Port regulator: TPS552882 replaces TPS55288

TI's TPS55288 resets with `OE=0` (output off) and `FB=0` (internal feedback). It cannot start, or use an external divider, until an I2C master writes registers 04h and 06h. The MCU's I2C bus is a local net on frozen Sheet 2. The TPS552882 is the same family: external feedback, fixed 1.2 V reference, starts on EN, 4 ms soft start, no I2C. Pins 5 and 6 become PG and CC. It costs $6.57 against $2.22.

Keeping TPS55288 instead means unfreezing Sheet 2 to bring I2C out.

| Setting | Value | Result |
|---|---|---|
| FB divider from capacitor side | R302 120k, R303 36.5k | 5.145 V nominal; about 5.07-5.22 V with tolerances |
| ISP, ISN across R301 | 10 mOhm, fixed 50 mV | Output limit about 5 A |
| FSW | 49.9k | 400 kHz (TI's example) |
| ILIM | 33k | About 10 A average inductor limit |
| MODE | 24.9k | Internal VCC, PFM at light load |
| EN/UVLO divider from V_HV | 100k, 54.9k | On at 3.47 V, off at 2.97 V |
| COMP | 62k + 22 nF, 220 pF | From TI's equations at 3 kHz crossover and 2640 uF. Bench check |
| Buck leg | Q3, Q4 BSC010N04LS6 | **The TPS552882 has external buck FETs.** Reused for 40 V rating; Qg is high, so check switching loss |
| Inductor | 4.7 uH, Isat 13 A | TI's value |

## 3.3V and core rails

| Rail | Part | Setpoint | Notes |
|---|---|---|---|
| 3V3 | U11 MP4572 from `MP_IN` (D302 from V_HV, D303 from 5V_PORT) | 3.335 V | 400 kHz, 15 uH. EN divider, also on `MP_IN`, with a 6.2 V zener, per MPS. EN pins are limited to 6 V |
| 1V15_CORE | U12 TMI3113 from 3V3 | 1.147 V | Starts on MP4572 power good |
| 1V2_VIDEO | U38 TMI3113 from 3V3 | 1.200 V | R334 + C347 add a delay of about 9 ms after power good |

The LT8711UXC datasheet wants VDD12 at least 1 ms after VCC33, and reset 12 ms after that. Sheet 5 must meet the reset timing.

## INA180 (U36)

As specified: OUT to `PORT_CURRENT_SENSE`, IN+ and IN- through 10 ohm to each side of R301, 100 nF across them, 3.3 V supply. 200 mV/A. Layout: Kelvin traces from R301's pads for both INA180 and ISP/ISN.

## Open issues

1. **3V3 hold-up during FRS: improved, not unlimited.** D302 and D303 let the 8 x 330 uF array feed U11. R324 moved with U11's input, or EN would fall with V_HV. Usable down to about 4.1 V (MP4572 UVLO 3.7 V max plus the diode). Worst-case 2112 uF from 5.145 V gives about 2.6 ms at 0.85 A of logic load and about 390 us at 5.65 A with the ports at full load. The 150 us swap is covered. TI's possible 8 ms sink-path time is not, unless firmware sheds the ports. Calculations; measure them.
2. **Startup from a laptop alone.** 2640 uF in 4 ms is about 3.4 A at 5 V before any load, above a 3 A laptop port. The TPS552882 ramp is fixed. Measure this; a fix needs extra parts.
3. **5 A limit has little margin, and OR-ing uses more of it.** Ports at 4.8 A leave 0.2 A. Anything else on 5V_PORT (VCONN on U2 and U34, Ethernet's 5 V pin) must fit in that, or the rail droops. When V_HV is near 5 V (5 V contract, laptop-only, after a swap), D303 conducts because 5V_PORT is higher, so U11's load also passes through R301. That counts against the 5 A limit and adds to the U36 reading, so the MCU sees more port power than the ports draw.
4. **FRS margin at the port.** With U11 on the array, the droop at 5.65 A is about 0.45 V (150 us / 2112 uF + 8 mOhm), above the 0.40 V margin at the capacitors, before setpoint tolerance (about 0.08 V) and a port switch drop (up to about 0.12 V at 1.5 A). A port can dip below 4.75 V during a full-load swap.
5. **`PORT_RAIL_PG` has no destination.** It suits enabling the port switches on Sheets 8 and 9.
6. **V_HV capacitance is about 113 uF nominal** now C330 and C331 sit on `MP_IN`, under TI's 120 uF. They still charge through D302. U11's input uses 4.7 uF rather than MPS's 22 uF.
7. **Footprints:** TPS552882 and MP4572 are custom from the datasheets. L1 uses KiCad's `L_APV_APH1040`, same body size as the Cybermax part; compare pads at layout. No 3D models yet.
