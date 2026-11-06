# Sheets 8-10 notes

Tables: [tables_usb_c_out.md](tables_usb_c_out.md), [tables_usb_a_out.md](tables_usb_a_out.md), [tables_ethernet.md](tables_ethernet.md). Generators: `docs/schematic/gen_sheet8_10.py`, `gen_lib_out.py`.

Drawn in KiCad, not built.

## Sheet 8: usb_c_out

U4 and U5 are HD3SS3220IRNHR in GPIO mode (ADDR open), per TI SLLSES1E figure 7-2. They need no firmware.

| Pin | Connection | Why |
|---|---|---|
| PORT | 4.7k to 5V_PORT | DFP. TI's recommended table gives 4.7k for tri-level pull-ups |
| CURRENT_MODE | 499k to 5V_PORT | 1.5 A. TI asks 500k. Open reads low (900 mA) because of a 250k internal pull-down; 10k would advertise 3 A |
| VBUS_DET | 910k from port VBUS | TI says 900k is required. Nearest value |
| ID | 200k to 3V3 | Open drain, low on attach. Drives the NOR gate |
| DIR | 200k to 3V3 | Required for operation even though nothing reads it |
| INT_N, VCONN_FAULT_N | 200k to 5V_PORT | TI figure 7-2 |
| ENn_MUX | GND | Mux always on |
| ENn_CC | Q5 | See below |
| VDD5 | 5V_PORT | Also supplies VCONN to active cables. TI asks 10-200 uF on VDD5; the rail has 2640 uF |

**ENn_CC:** DIR is non-failsafe and pulled to 3V3, and 3V3 can rise before 5V_PORT. TI then requires ENn_CC high until both rails are stable (figure 6-3). ENn_CC has an internal pull-up, so Q5 pulls it low about 50 ms after 3V3 through R899, C899. Shared by both ports.

**Switches:** U14, U15 are TPS2553DBVR, 15k: 1610-1800 mA by TI's table. EN = NOR(ID, NAND(PRT_CTL, PORT_SHED_N)). FAULT goes to PRT_CTL. TPS2553 has no output discharge, so R808, R858 (10k) take VBUS below 0.8 V in about 180 ms with the 10 uF after detach.

**Caps:** TX caps stay on sheet 7, between the hub and the mux. TI draws them on the connector side of the mux; either keeps the mux inside its 0-2 V common-mode range. RX is biased by the hub receiver, whose rated signal range is 1.21 V.

## Port shedding

U39 PA3 reads PORT_RAIL_PG, which no longer reaches any switch logic. U39 PA7 drives PORT_SHED_N, with R283 100k to 3V3, so ports run before firmware and PA7 is an input during reset. Firmware latches it low on a droop or swap and releases after a settling timer. All four port switches are gated. Shedding only happens if firmware is running, and its reaction time counts against FRS hold-up.

## Sheet 9: usb_a_out

SY6288 parts come in 0.6 A or 2 A limits, so neither sets 0.9 A. U16 and U37 are TPS2553DBVR with 24.9k: 0.97 A minimum and 1.04 A nominal by TI's equations. Bulk is 150 uF per port. EN = PRT_CTL AND PORT_SHED_N (U53, U54); FAULT goes to PRT_CTL.

## Sheet 10: ethernet

Hub TX reaches U3SSRX through sheet 7's caps; U3SSTX reaches hub RX through C1020, C1021. MDI0 to TRD1, MDI1 to TRD2, MDI2 to TRD3, MDI3 to TRD4. Chassis: 4.7 nF 2 kV parallel with 1 MOhm to GND.

**Realtek's rev 1.3 datasheet refers to a reference schematic it does not include.** The owner approved these values; they are not confirmed by that datasheet:

| Item | Used | Basis |
|---|---|---|
| Regulator mode | LDO: ENSWREG low, R1001 fitted | Datasheet documents it. Buck option: remove R1001 and R1002, fit L1001 2.2 uH and R1003. 2.2 uH is the owner's value, not in this datasheet |
| 5 V and 3.3 V | VDD5, VDDREG5 from 5V_PORT. AVDD33 pin 20 output feeds the other 3.3 V pins | Table 6 and table 8 |
| RSET | 2.49k 1% | Usual Realtek value; not in this datasheet |
| Center taps | 100 nF each to GND | Usual practice; not in this datasheet |
| LEDs | Active low, 1k | Polarity is configurable; not specified |
| Crystal load | 27 pF | Table 23 note 3 and 4 |

The MAC address and configuration live in U8's OTP, which the owner plans to program over USB on the finished board if parts arrive blank. LDO mode dissipates more heat than switching.

## Visual polish

Stacked pins on U2, U34, U7, U8, U9, U10, U11, U13, U4, U5, the ESD arrays and J4, J5, J7 are now one visible pin per number. `docs/schematic/verify_symbols.py` confirms every pin number keeps its name. FETs, TVS parts and the crystal stay stacked because their numbers are hidden.
