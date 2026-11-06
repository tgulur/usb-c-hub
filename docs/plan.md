# USB-C hub: 10 Gbps / 100W design plan

Status: architecture frozen by the owner. All 10 sheets are drawn in KiCad, and the board has its stackup and first placement; routing has not started. Acceptance is by netlist and ERC only (`schematic/verify_netlist.py`); schematic files are not byte-locked. See [pcb/gen_board.py](pcb/gen_board.py) for placement. See [netlists/sheets-1-2.md](netlists/sheets-1-2.md), [netlists/sheet-3.md](netlists/sheet-3.md), [netlists/sheet-4.md](netlists/sheet-4.md) [netlists/sheet-5.md](netlists/sheet-5.md), [netlists/sheet-6.md](netlists/sheet-6.md), [netlists/sheet-7.md](netlists/sheet-7.md) and [netlists/sheets-8-10.md](netlists/sheets-8-10.md). The first revision is in `archive/v1/`. See also [bom.csv](bom.csv) and [block-diagram.png](block-diagram.png).

## Frozen decisions

These replace the options discussed in the sections below.

| Item | Decision |
|---|---|
| PD | Two TPS65987DDH, one per port. Laptop path internal; charger path external |
| Charger path | LM74720-Q1 with 2 BSC010N04LS6, common drain |
| Laptop power | Up to 65W, set from the charger's capability by the MCU over I2C |
| Housekeeping MCU | STM32G030F6P6TR on sheet 2 |
| Current sensing | INA180A1 (U36) with a 10 mOhm shunt (R301) between the TPS552882 output and the FRS capacitors, to MCU PA2; converter feedback from the capacitor side |
| Laptop offer | min(65W, charger - 7W - max(measured port power x 1.25, 10W)), with a hold time in firmware |
| HDMI protection | TPD4E02B04 on TMDS; TPD4E05U06 on DDC, HPD, CEC |
| Port rail | TPS552882 (external FB, no I2C) set to 5.15 V at the capacitors, with 8 x 330 uF; replaces TPS55288, approved by the owner |
| Logic | MP4572 for 3.3V, with separate synchronous bucks for the hub core and 1.2V bridge rails |
| Hub | USB7206C (VQFN-100, 12 x 12 mm) |
| Host mux | TUSB1064 |
| USB-C outputs | HD3SS3220 in pin-strap mode + TPS2553 (15k, 1.61-1.80 A) per port; no redriver, traces under 2.5 in |
| Port shedding | U39 reads PORT_RAIL_PG on PA3 and latches PORT_SHED_N (PA7) low; all four ports gated |
| Magjack | Pulse J0G-0001NL |
| Video bridge | LT8711UXC, supplied by the owner |
| Run size | Up to 5 boards, but TPS65987DDH fab stock covers 2 |

**BOM:** generated from the schematic by `schematic/gen_bom.py`. Priced lines total about $87 per board at single-unit prices, not counting the video bridge, PCB or assembly; 37 lines, mostly passives, have no price yet.

![Block diagram](block-diagram.png)

## 1. Requirement check

| Requirement | Result | What the documents show |
|---|---|---|
| RTS5420-GR (QFN-76) or USB7206 | **USB7206C** | USB7206C has 5 x 10 Gbps + 1 x USB 2.0 downstream, enough for all five devices. RTS5420 is described as 4-port, so it could not host five without cascading; I found no public datasheet, and the fab's assembly listing shows QFN-88, not QFN-76 |
| TPS65987DDH handles the PD handshake | **Does not work alone** | It controls a single USB-C connector. Pass-through has two: charger and laptop |
| TPS65987DDH gate pins drive external FETs | **Not possible** | It has no gate pins. It has two integrated 25 mOhm, 5 A switches, plus logic-level GPIO16/17 (PP_EXT) that need a separate driver |
| MP4572 as the high-input buck | **Too small for the port rail** | 2 A continuous. It works for 3.3V logic |
| 100W to the laptop | **Not achievable with the hub in use** | The charger is capped at 100W and the hub draws from the same 100W (section 3) |
| FRS with more than 1500 uF on 5V | **Partly** | 5 capacitors hold only up to 3.3 A; 8 hold the full 4.8 A port load, for the 150 us window only (section 4) |
| RTD2171 or VMR7100 bridge | **Fails your own rule** | Neither has a public datasheet or pinout that I could find, and neither is in the fab's stock (section 5) |
| TI mux for 2 + 2 lane split | **Use TUSB1064** | TUSB1046 redrives only the host side (DFP). This hub is the DisplayPort sink. TI's TUSB1064 diagram shows this exact arrangement: hub, DP RX and PD controller |
| TUSB1044 on USB-C outputs | **Replaced by HD3SS3220** | TUSB1044 has no high-speed mux, so one hub port cannot follow plug orientation |
| RTL8153B on a "legacy USB lane" | **Use a SuperSpeed port** | Over USB 2.0 alone, 480 Mbps cannot carry gigabit. The hub has a 10 Gbps-capable port free for it |
| J0B-0001NL or TRJG16961 magjack | **Neither found** | Not in the fab's stock, and I could not confirm J0B-0001NL's rating. J0G-0001NL is in stock and listed as 10/100/1000 |

## 2. Power architecture

A new connector is required: **J8, a USB-C PD input for the charger.**

```
J8 charger -- U2 port 2 (sink) -- V_HV 5-20V -- U2 port 1 (source) -- J1 laptop
                                    |
                                    +-- U10 TPS552882 buck-boost -- 5V_PORT 5.15V -- FRS capacitors -- U14-U16, U37 -- 4 ports
                                    +-- D302 --+-- U11 MP4572 -- 3V3 -- U12 -- core rail
                     5V_PORT ---------- D303 --+
```

**Why a buck-boost on the port rail.** After a swap, or with no charger, V_HV is about 5V or less, so a buck cannot hold a 5.15V rail. TPS552882 runs from 2.7V to 36V.

**Spike limit.** The TPS65988 and TPS65987D are rated 24V absolute maximum on VBUS and PP_HV. A 60V buck does nothing for them, so the TVS has to clamp below 24V on both ports. Common 20V TVS parts clamp near 32V, so this part is still to be chosen. It is the main argument for Option C, where 40V FETs sit between the charger and the rail.

## 3. Power budget

The USB7206C, redriver and bridge figures below are not from datasheets: the 6 W is my estimate, to be replaced at capture.

| Case | Charger | Path loss | Ports (92% eff.) | Logic | **Left for laptop** |
|---|---|---|---|---|---|
| All ports at full load (C 1.5 A x2, A 0.9 A x2) | 100 W | 1.25 W | 26 W | 6.5 W | **about 66 W** |
| Ports idle | 100 W | 1.25 W | 0 | 6.5 W | **about 92 W** |

Path loss is 5 A through 25 mOhm, in two paths, at 25C (33 mOhm maximum).

**Recommendation:** always advertise 20V 3.25 A (65W) to the laptop, so the hub never overloads the charger. To offer more, the ports have to be capped. For example, a 2 A total port budget allows about 81W.

## 4. Fast Role Swap

**What the 150 us covers.** tSrcFRSwap is the laptop's deadline: from VBUS falling below 5V to the laptop supplying 5V. The hub's job is to signal the swap on CC and ride through the gap.

| Step | Who | Status |
|---|---|---|
| Detect charger loss, pull CC low (5 ohm R_FRSWAP) | U2 | Hardware exists; firmware behaviour **not verified** |
| Supply 5V within 150 us | **Laptop** | Needs a laptop that supports FRS. If it does not, the hub loses power and re-enumerates |
| Close the sink path to take that 5V | U2 | **Up to 8 ms** by TI's tON_HV (source or sink, 20V, soft start disabled). No separate figure for this case |
| Keep 5V_PORT above 4.75V | Capacitors | See below |

The datasheet's 150 us tON_FRS figure applies when the TI chip is the new source. Here the laptop is.

**Capacitor check.** Rail 5.15V, floor 4.75V, so 0.40V is allowed. Worst case is 264 uF per part (-20%) and 40 mOhm ESR. Droop = I x (150 us / C + ESR / n).

| Array | 3 A | 3.3 A | 4.8 A (all ports) |
|---|---|---|---|
| 5 x 330 uF (1650 uF) | 0.37 V pass | 0.40 V limit | 0.58 V **fail** |
| 8 x 330 uF (2640 uF) | 0.23 V pass | 0.25 V pass | 0.37 V pass |

The plan uses **8 capacitors**.

**The bigger gap is the 8 ms.** If the sink path really takes that long, holding 3 A on the 5V rail would need about 60,000 uF, which is not practical. Storing energy on V_HV works far better, because the buck-boost can use the bank as it falls from 20V to 5V: about 700 uF at 25V rated carries 15W of port load for 8 ms, and about 1100 uF carries 24W. Whether that bank is needed depends on the real sink-path time, so **this must be measured on the TI evaluation board** before layout.

**FRS verdict: not yet confirmed.** Capacitor size is settled for 150 us. Firmware support, sink-path time and laptop support are not.

## 5. Video bridge: decision needed

No part I found meets both of your rules.

| Part | Public pinout | Fab stock | Mode with 10 Gbps USB | Notes |
|---|---|---|---|---|
| RTD2171 | No | None listed | Not confirmed | One article says it was discontinued around 2021 (unconfirmed) |
| VMR7100 | No | 0 (assembly-only listing, BGA-81) | Not confirmed | |
| **LT8711UXC (recommended)** | **Yes** | 0 | 4K60, needs a host with DP 1.4 | Its power table lists 2 lanes at 8.1 Gbps. Public datasheet is marked R0.1 and its power figures are blank. Firmware not confirmed |
| CS5265AN | Yes | 0 | 4K30 at most on 2 lanes (5.4 Gbps limit) | Built for 4 lanes |
| CH7218A | Brief only | 0 | Not confirmed | HDMI 2.1 part, supports 8.1 Gbps |

MS9282 and the fab's other in-stock bridge listings do not take DP input, or I saw nothing suggesting they do.

**Recommendation:** keep the public-pinout rule and relax the stock rule. Buy LT8711UXC separately and have it placed as a supplied part. It is a different chip from the UXE1 you rejected, and its pinout is published. The open question is whether parts ship with working firmware.

## 6. Controller pin maps

### Which PD option

| Option | Parts | Charger path loss at 5 A | For | Against |
|---|---|---|---|---|
| **A (recommended)** | TPS65988DH | 0.63 W | One chip, both ports, 195 in stock, built-in current limit | All heat in one package, 24V limit faces the charger |
| B | TPS65987DDH x2 + LM74502H + 2 BSC010N04LS6 | 0.05 W (FETs only) | Uses your FETs and controller | **No overcurrent or thermal protection** on PP_EXT paths per TI; only 4 controllers in stock; needs chip-to-chip coordination |
| C | TPS65987DDH + TPS25750S + 2 BSC010N04LS6 | 0.05 W (FETs only) | Real gate pins, 40V FETs shield the rail | Fab has only 1 TPS25750S and 4 TPS65987DDH; needs chip-to-chip coordination |

I have not confirmed that TI's configuration tool supports pass-through on any option. **Check this in TPS65988X-CONFIG before committing.**

### TPS65987DDH: power and control pins (datasheet SLVSES1D)

| Pin | Name | Connect to |
|---|---|---|
| 13, 14 and 3, 4 | VBUS1, VBUS2 | Tie together to J1 VBUS |
| 11, 12 | PP_HV1 | V_HV |
| 1, 2 | PP_HV2 | V_HV, or ground when unused |
| 8, 15, 19, 58 | DRAIN1 | Short together; large copper pad on 58 for heat. No other connection |
| 7, 52, 56, 57 | DRAIN2 | Same, with pad 57 |
| 24, 26 | C_CC1, C_CC2 | J1 CC pins, with filter capacitors |
| 25 | PP_CABLE | 5V for VCONN (600 mA limit) |
| 5, 9, 35 | VIN_3V3, LDO_3V3, LDO_1V8 | 3.3V; bypass capacitors |
| **48** | **GPIO16 / PP_EXT1** | Active-high **logic** enable for an external path; needs a pull-down |
| **49** | **GPIO17 / PP_EXT2** | Same |
| 30 | GPIO3 / HPD | Video bridge HPD |
| 21, 22, 23 | I2C3 (master) | TUSB1064 control |
| 36-39 | SPI | Configuration flash |
| 6, 10 | ADCIN1, ADCIN2 | Dividers for boot and I2C address |
| 59 | Thermal pad | Ground |

### TPS65988DH (Option A): pins that differ

Same power pins as above, but the two sides are separate ports, with no FETs or gate drive.

| Pin | Name | Connect to |
|---|---|---|
| 13, 14 | VBUS1 | J1 VBUS (laptop) |
| 3, 4 | VBUS2 | J8 VBUS (charger) |
| 11, 12 and 1, 2 | PP_HV1, PP_HV2 | Both to V_HV |
| 24, 26 | C1_CC1, C1_CC2 | J1 CC pins |
| 45, 47 | C2_CC1, C2_CC2 | J8 CC pins |

### Option B: external FETs through PP_EXT

There are no gate pins, so a driver sits between the controller and the FETs.

| From | To | Note |
|---|---|---|
| TPS65987DDH pin 48 (GPIO16) | LM74502H pin 1 (EN/UVLO) | Add pull-down; confirm 3.3V meets the EN threshold |
| LM74502H pin 6 (GATE) | Gates of Q1 and Q2 | Series resistor and slew control for inrush: 134 nC total at 11 mA |
| LM74502H pin 8 (SRC) | Sources of Q1 and Q2 (common source) | |
| LM74502H pin 5 (VS) | Charger VBUS, with 100 nF | |
| LM74502H pin 4 (VCAP) | Charge pump capacitor | |
| LM74502H pin 7 (OV) | Divider set below 24V | Gives the overvoltage cut-off |
| LM74502H pin 2 (GND) | Ground | |
| Q1 drain / Q2 drain | J8 VBUS / V_HV | Separate current and thermal protection is needed |

### Option C: real gate pins on the charger port

| TPS25750S pin (RSM package) | To | Note |
|---|---|---|
| 21 GATE_VBUS | Gate of the FET whose source is on VBUS | Common-**drain** pair |
| 20 GATE_VSYS | Gate of the FET whose source is on V_HV | Datasheet: gate drive 6-12V above source at 8.5-11.5 uA |

Only the TPS25750S has these pins. The TPS25750D has an integrated 16 mOhm, 7 A, 28V switch instead, with 506 in stock. Its 28V rating and lower resistance make it worth considering for the charger port if the FETs are dropped.

The gate current is small: 67 nC per FET at about 10 uA takes roughly 7 ms per FET to turn on, which limits inrush but must be checked against the sink timing in section 4. BSC010N04LS6's 1 mOhm is specified at 10V, so on-resistance at the 6V minimum must be read from its curve.

## 7. KiCad hierarchical sheets

Root: `usb-c-hub.kicad_sch`. Sheet names below are the proposal; nothing has been created yet.

| # | Sheet | Contents | Main connections to other sheets |
|---|---|---|---|
| 1 | `power_input` | J8, VBUS TVS, V_HV bulk, optional FETs | V_HV, J8_CC1/2 |
| 2 | `pd_controller` | U2, flash, CC filters, boot straps | V_HV, VBUS_HOST, J1/J8 CC, I2C_MUX, HPD |
| 3 | `power_rails` | U10, U11, U12, FRS capacitors, power-good | V_HV, 5V_PORT, 3V3, VCORE |
| 4 | `upstream_port` | J1, U13 TUSB1064 (GPIO mode), ESD, AC coupling | USB3_UP (10G), USB2_UP, DP_LANE[0:1], DP_AUX, MUX_FLIP, MUX_CTL0, MUX_CTL1, DP_HPD |
| 5 | `video_bridge` | U9, clock, reset | DP[0:1], AUX, HPD, TMDS |
| 6 | `hdmi_out` | U33, U40, U41, F601, J6 | TMDS, DDC, HPD, CEC |
| 7 | `usb_hub` | U7, crystal, RBIAS, config, power-enable and fault lines | USB_UP, USB2_UP, P1-P5, EN/FAULT per port |
| 8 | `usb_c_out` | Two ports: U4, U5 HD3SS3220, U14, U15, ESD, J2, J3 | USB2, USB3, PRT_CTL, PORT_SHED_N |
| 9 | `usb_a_out` | Two ports: U16, U37, ESD, J4, J5 | USB2, USB3, PRT_CTL, PORT_SHED_N, 5V_PORT |
| 10 | `ethernet` | U8, crystal, J7 | USB_DN (P1), USB2_DN, 5V_PORT or 3V3 |

Sheets 8 and 9 each draw both ports on one sheet.

## 8. Board impact

- **Layers:** 4 layers is unlikely to be enough. 100-pin hub fan-out, 10 Gbps pairs and 5 A copper point to **6 layers**. Confirm at placement.
- **Copper:** 5 A paths need wide pours and 2 oz is worth considering. V_HV stays away from the high-speed pairs.
- **Assembly:** TUSB1064 forces Standard assembly; check the rest in the buy thread.
- **Size:** bigger than the earlier 95 x 50 mm estimate, now with four USB-C ports, 8 capacitors of 7.3 x 4.3 mm, and larger power parts.

## 9. Next steps

1. Your decisions: PD option (section 6), video bridge (section 5), laptop power level (section 3), and board quantity.
2. Before layout: test pass-through and FRS on a TI TPS65988 evaluation board with your target laptop.
3. Then draw the schematic, starting with `power_input`, `pd_controller` and `power_rails`.

## Mandatory Prototype Validation Plan

### A. Assembly Configuration: Video Bridge MODE_SEL
* Resistors R507 (pull-up to 3.3V) and R508 (pull-down to GND) remain DNP (Do Not Populate).
* Written confirmation from Lontium FAE / Reference Schematic is required prior to SMT stuffing. 
* PCB footprints preserve both options with zero copper modifications.

### B. First-Article Bench Validation Tests

#### Test 1: Simultaneous Downstream Port Loading & Load-Shedding Dynamics
* **Conditions:** 
  * Apply electronic DC loads to J2 (1.5A), J3 (1.5A), J4 (0.9A), and J5 (0.9A) simultaneously (4.8A total load).
  * Run 1000BASE-T continuous traffic on J7 and 4K60 video out on J6.
* **Oscilloscope Captures:**
  * Ch1: Total 5V port rail current (measured via U36 INA180 output `PORT_CURRENT_SENSE` at 200 mV/A).
  * Ch2: 5V port rail voltage at FRS capacitor array (`PORT_RAW` / `5V_PORT`).
  * Ch3: MCU GPIO `PORT_SHED_N` (Pin 14 / PA7).
  * Ch4: `PORT_RAIL_PG` (Pin 10 / PA3).
* **Pass/Fail Criteria:**
  * TPS552882 buck-boost output must remain between 4.75V and 5.25V under steady-state load.
  * Overcurrent step to >5.0A must trigger `PORT_SHED_N` assertion within firmware budget without sustained converter inductor saturation or thermal runaway.

#### Test 2: Charger Hot-Unplug & Fast Role Swap (FRS) Hold-Up
* **Conditions:** 
  * Connect 100W PD charger to J8; connect host laptop to J1.
  * Connect downstream SSD to J2 drawing 1.0A continuous data transfer.
  * Abruptly disconnect charger at J8.
* **Oscilloscope Captures:**
  * Ch1: Charger entry VBUS (`VBUS_CHG`).
  * Ch2: Host VBUS (`VBUS_HOST`).
  * Ch3: Internal high-voltage rail (`V_HV`).
  * Ch4: 3.3V System Logic Rail (`3V3` out of U11 MP4572).
* **Pass/Fail Criteria:**
  * `V_HV` reverse cutoff must trip within <0.81 µs (LM74720-Q1 action).
  * `3V3` logic rail must not dip below 3.0V throughout the transition.
  * Downstream SSD on J2 must maintain USB 3.2 data enumeration without host disconnection.

## Sources

Datasheets: [TPS65987D](https://www.ti.com/lit/ds/symlink/tps65987d.pdf), [TPS65988](https://www.ti.com/lit/ds/symlink/tps65988.pdf), [TPS25750](https://www.ti.com/lit/ds/symlink/tps25750.pdf), [LM74502](https://www.ti.com/lit/ds/symlink/lm74502.pdf), [TUSB1064](https://www.ti.com/lit/ds/symlink/tusb1064.pdf), [TUSB1044](https://www.ti.com/lit/ds/symlink/tusb1044.pdf), [TUSB1046](https://www.ti.com/lit/ds/symlink/tusb1046-dci.pdf), [USB7206C](https://pcbparts.dev/mcp/datasheet/C3210686), [MP4572](https://pcbparts.dev/mcp/datasheet/C3187793), [BSC010N04LS6](https://pcbparts.dev/mcp/datasheet/C7220836), [LT8711UXC](https://file1.elecfans.com/web3/M00/42/BB/wKgZO2lD1kWAb1YPACXXkWAEoTA806.pdf), [CH7218A brief](https://uploadcdn.oneyac.com/attachments/files/brand_pdf/chrontel/3A/B9/CHRONTEL-CH7218A.pdf), [CS5265AN](https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/138/CS5265AN.pdf).

Other: [RTS5420 port count (TI forum)](https://e2e.ti.com/support/interface-group/interface/f/interface-forum/1400459/ts3usb221e-equivalent-ic-for-rts5420-usb3-2-gen2x1-4-port-hub-controller), [RTD2171 Linux binding](https://lkml.iu.edu/2509.1/00846.html), [RTD2171 discontinuation article](https://damodev.csdn.net/67fcc9c2a5baf817cf48de10.html), [FRS overview (Electronic Design)](https://www.electronicdesign.com/power-management/article/21805076/protection-from-puppies-or-wombats-a-closer-look-at-usb-pd-30s-fast-role-swap), [FRS article (Power Electronic Tips)](https://www.powerelectronictips.com/overcoming-challenges-usb-pd-3-0-fast-role-swap/).
