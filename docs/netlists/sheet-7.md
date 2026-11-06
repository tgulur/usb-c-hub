# Sheet 7: usb_hub notes

Tables: [tables_sheet7.md](tables_sheet7.md). Machine-readable: [sheet7_usb_hub.csv](sheet7_usb_hub.csv). Generators: `docs/schematic/gen_sheet7.py`, `gen_lib_hub.py`. Source: Microchip DS00003850A.

Drawn in KiCad, not built. The hub runs from internal ROM with no SPI flash.

## Port map

| Hub port | Use | Sheet | Nets |
|---|---|---|---|
| 1 | Ethernet | 10 | USB2_ETH, USB3_ETH, PRT_CTL_ETH |
| 2, 3 | USB-C | 8 | USB2_C1, USB3_C1, PRT_CTL_C1; C2 likewise |
| 4, 5 | USB-A | 9 | USB2_A1, USB3_A1, PRT_CTL_A1; A2 likewise |
| 6 | Disabled | - | DP6 and DM6 at 3.3 V, PRT_CTL6 open |

Ethernet is port 1 because table 3-2 can only mark ports non-removable starting from port 1.

## Straps

| Pin | Resistor | Setting |
|---|---|---|
| CFG_STRAP1, 2, 3 | 10k, 200k, 200k down | Configuration 3, the only valid one |
| CFG_NON_REM | 200k up | Port 1 non-removable |
| CFG_BC_EN | 200k down | Battery charging off: BC1.2 CDP allows 1.5 A, above the USB-A 0.9 A budget |
| TEST1, 2, 3 | 10k up | Required |
| TESTEN | To GND | Required |
| RBIAS | 12k 1% | Required |

Unused I2S, I2C, MIC_DET and SPI pins each have 100k to ground. SLV_I2C must stay low: pull-ups there hold the hub in its SMBus stage.

## My choices

| Item | Choice | Why |
|---|---|---|
| VBUS_MON_UP | 100k, 100k, 100 nF, BAT54WS to 3V3 | Datasheet's divider assumes 5.25 V; VBUS_HOST reaches 20 V here. 2.5 V at 5 V, clamped at 20 V, and rides through a swap |
| Reset | 100k, 1 uF | Rises after VDD33 and VCORE, per figure 9-2 |
| Decoupling | 100 nF per supply pin, 10 uF per rail | Datasheet gives no figures here; matches reference boards |
| Y1 load | 33 pF | 2 x (20 pF - 3 pF pin capacitance) |
| TX coupling | C724-C733 on this sheet | Sheets 8-10 must not repeat them. Sheet 10's RTL8153 TX needs its own caps |

## Open issues

1. **U7 is not reachable from U39.** SLV_I2C is unused, so settings beyond the straps need OTP, or a later link to the MCU.
2. **Hub power.** The 6 W budget in the plan is still an estimate; check it against the datasheet's supply table at layout.
3. **U13 lanes.** U7 upstream TX and RX reach U13 through C405-C408; ensure firmware's flip matches table 4.
