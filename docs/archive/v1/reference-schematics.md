# Reference schematics and wiring notes

These notes guide schematic capture. They are not a drawn schematic. Pin numbers come from the linked datasheets. **TBC** means the value needs a document I could not get.

## What exists

| Block | Reference | Quality |
|---|---|---|
| USB-C out | [TI TIDA-00624 schematic](reference/TI-TIDA-00624-HD3SS3220-DFP-schematic.pdf) (saved here; [design page](https://www.ti.com/tool/TIDA-00624)) | Real schematic: USB-A host to USB-C DFP, the same job as here |
| USB-C out | [HD3SS3220 datasheet](reference/TI-HD3SS3220-datasheet.pdf) (saved here) | Full |
| Hub | [GL3523 datasheet](https://pcbparts.dev/mcp/datasheet/C390630) | Pinout and power; no schematic. Refers to a "USB3.1 Hub Design Guide" I could not find |
| Ethernet | [RTL8153B datasheet](https://pcbparts.dev/mcp/datasheet/C2802072) | Pinout; refers to a Realtek reference schematic I could not find |
| Magjack | [HR911130A datasheet](https://pcbparts.dev/mcp/datasheet/C54408) | Full, with internal wiring and footprint |
| Bridge | [LT8711UXE1 brief](https://pcbparts.dev/mcp/datasheet/C5310995) | Features only, no pinout |
| Bridge (fallbacks) | [LT8711UXC datasheet](https://file1.elecfans.com/web3/M00/42/BB/wKgZO2lD1kWAb1YPACXXkWAEoTA806.pdf), [LT8711UXD brief](https://file1.elecfans.com/web2/M00/C7/45/wKgZomYSS9iAJarHAAOW9b_bR9Y246.pdf), [CS5266AN datasheet](https://file.elecfans.com/web2/M00/09/9B/poYBAGD2PhuAKwlwAAZW_tXyzjM880.pdf), [CS5265AN datasheet](https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/138/CS5265AN.pdf) | Mixed; several are stamped confidential by their makers, so they are linked and not copied here |

I found no open-source design using these chips together. The closest hit, [SL2.1 USB Hub](https://github.com/Outdatedcandy92/SL2.1-USB-Hub), is a KiCad USB 2.0 hub, useful only for general layout ideas.

## Input and power

```
J1 VBUS -- FB1 -- D1 (TVS) -- up to 10 uF -- U10 (3A soft-start switch) -- 5V_SYS -- bulk caps
J1 D+ (A6, B6 joined), D- (A7, B7 joined) -- ESD -- U2 P0 DP/DM
J1 SS lanes, SBU, CC -- ESD -- U1 (pins TBC)
5V_SYS -- U7 (3.3 V), U8 (1.2 V) -- U1 and U5/U6 VCC33
```

- Keep capacitance before U10 at 10 uF or less. Inrush is what hosts object to, so the bulk capacitance goes after the soft-start switch.
- The hub only ever asks for 5V, which is why a 5V TVS is safe here.

## Hub 1: GL3523-OTY30 (QFN-76)

| Function | P0 upstream | P1 Ethernet | P2 USB-C 1 | P3 USB-C 2 | P4 to hub 2 |
|---|---|---|---|---|---|
| TX- / TX+ | 68 / 69 | 58 / 59 | 20 / 21 | 15 / 16 | 5 / 6 |
| RX- / RX+ | 71 / 72 | 61 / 62 | 23 / 24 | 18 / 19 | 8 / 9 |
| DM / DP | 67 / 66 | 64 / 63 | 26 / 25 | 14 / 13 | 11 / 10 |
| PWREN# / OVCUR# | - | 37 / 38 | 36 / 35 | 33 / 34 | 32 / 31 |

- **Power:** 5V to V5 (43) and VDDP (42). V33 (44) is the 3.3V regulator output, and it also feeds DVDD33 (55) and AVDD33 (73, 65, 12, 27). The switcher is SW (41) through an inductor (**TBC**) to the 1.2V rail, with FB (39) sensing it. That rail feeds VP12 (70, 60, 22, 17, 7), AVDD12 (4) and DVDD12 (28, 47). VSSP (40) is the switcher's ground.
- **Clock:** 25 MHz crystal on X1 (57) and X2 (56).
- **Must have:** 20 kOhm from RTERM (46) to ground.
- **Control:** RESETJ (48) with 10 kOhm to high, CHIPEN (45), VBUS (54, detection circuit **TBC**).
- **Straps:** PGANG (53) sets individual or gang power. AMBER2 (30) low selects active-low PWREN, matching the SY6288D.
- OVCUR# has an internal pull-down, so each fault flag needs a pull-up to 3.3V.
- P1 and P4 connect to devices on the board, so mark them non-removable in hub settings (the setting method is **TBC**).

## Hub 2: GL3523-ONY30 (QFN-48)

| Function | P0 (from hub 1 P4) | P2 USB-A 1 | P3 USB-A 2 |
|---|---|---|---|
| TX- / TX+ | 43 / 44 | 10 / 11 | 5 / 6 |
| RX- / RX+ | 46 / 47 | 13 / 14 | 8 / 9 |
| DM / DP | 42 / 41 | 16 / 15 | 4 / 3 |
| PWREN# / OVCUR# | - | 21 / 20 | 18 / 19 |

Power: V5 26, VDDP 25, V33 27, SW 24, VSSP 23, FB 22. Others: X1 39, X2 38, RESETJ 30, RTERM 28, VBUS 36, PGANG 35. This package has no AMBER2 pin, so plan on the default polarity and confirm it.

## USB-C out: HD3SS3220 in DFP mode (U5, U6)

| Pin | Connect to |
|---|---|
| PORT (4) | Pull up to 5V (4.7 kOhm) to select DFP |
| ADDR (22) | Leave open for GPIO mode |
| CURRENT_MODE (3) | Leave open for the 900 mA default; 500 kOhm to 5V would advertise 1.5 A |
| VBUS_DET (5) | 900 kOhm (880-910) to port VBUS |
| ID (27) | 200 kOhm pull-up; drives the active-low enable of the port switch, so VBUS turns on only after attach |
| DIR (11) | 200 kOhm pull-up |
| ENn_CC (29), ENn_MUX (12) | Ground |
| CC1 (2), CC2 (1) | J2/J3 CC pins |
| TXp/TXn (6, 7), RXp/RXn (9, 10) | Hub port, with 220 nF on the hub's TX pair |
| TX1, RX1, TX2, RX2 (14-21) | Connector, through ESD |
| VCC33 (8) | 3.3V rail |

- D+/D- go straight from the hub to the connector, joining A6 to B6 and A7 to B7.
- The port switch's fault flag goes to that port's OVCUR#, with a pull-up.
- **Advertise 900 mA by default.** Four ports at 1.5 A would be far beyond the power budget.
- VDD5 needs local capacitance (the datasheet gives 10-200 uF when VCONN is on).

## USB-A out

- SS pairs from hub 2, with 220 nF on the hub's TX, then ESD and connector.
- VBUS from a port switch, with enable from PWREN# and fault to OVCUR#.
- Check the connector's pin order against its datasheet before capture.

## Ethernet: RTL8153B-VB-CG (QFN-40)

| Function | Pins |
|---|---|
| USB 3 from hub 1 P1 | RX+ 16, RX- 15, TX+ 13, TX- 12 (220 nF on TX) |
| USB 2 | DP 18, DM 17 |
| Power | VDD5 21, VDDREG5 27, VDDREG33 26 |
| 3.3V | AVDD33 11, 20, 39, 40; DVDD33 23, 33 |
| 1.0V | AVDD10 3, 8, 37; DVDD10 34; DVDD10_UPS 22; U3VDD10 14; U2VDD10 19 |
| Regulator | REGOUT 28; ENSWREG 25 strapped to 3.3V for switching mode |
| Clock | 25 MHz on CKXTAL1 35, CKXTAL2 36, with 27 pF on each side (datasheet recommendation) |
| Other | RSET 38 (value **TBC**), LED0 32, LED1 30, ground pins 29 and 41 |

The on-chip regulator output is for this chip only; do not power anything else from it.

## Magjack: HR911130A

**The pin order is not sequential, so wire by this table.**

| RTL8153B | Jack pin |
|---|---|
| MDIP0 (1) / MDIN0 (2) | P2 / P3 |
| MDIP1 (4) / MDIN1 (5) | P4 / P7 |
| MDIP2 (6) / MDIN2 (7) | P5 / P6 |
| MDIP3 (9) / MDIN3 (10) | P8 / P9 |

- P1 is the common center tap of all four transformers. Its connection (typically a capacitor to ground for this kind of PHY) is **TBC** against the Realtek reference.
- P10 is the jack's internal 1000 pF to the 75 ohm terminations. Connect it to chassis ground.
- LEDs are green on 11/12 and yellow on 13/14. Confirm polarity from the datasheet drawing, and add series resistors.
- The footprint has 0.89 mm signal holes, 1.02 mm LED holes, 1.63 mm shield holes and 3.25 mm locating holes.

## HDMI

```
U1 HDMI TX -- U9 TPD12S016 -- J6
```

U9 provides TMDS ESD, DDC and HPD level shifting, and the 5V supply to the display. It is rated 3.4 Gbps, which covers 4K30 at 2.97 Gbps per channel. A move to 4K60 needs a different ESD approach at 6 Gbps.

## Video bridge: LT8711UXE1

**Pins TBC: this sheet waits on the vendor datasheet.** Known from the brief: 27 MHz clock, 3.3V and 1.2V supplies, dual CC controllers, internal flash, and a USB 3 passive switch with under 4 dB loss.

The LT8711UXC datasheet is a useful guide to the family, not a substitute: 12 kOhm 1% on REXT to ground, 75-200 nF AC coupling on AUX, reset with an RC to 3.3V, and DDC and HPD pins that tolerate 5V.
