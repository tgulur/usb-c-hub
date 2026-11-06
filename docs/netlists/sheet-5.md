# Sheet 5: video_bridge notes

Tables: [tables_sheet5.md](tables_sheet5.md). Machine-readable: [sheet5_video_bridge.csv](sheet5_video_bridge.csv). KiCad's export of Sheets 1-5: [usb-c-hub_sheets1-5.net](usb-c-hub_sheets1-5.net). Generators: `docs/schematic/gen_sheet5.py`, `gen_lib_video.py`. Source: Lontium LT8711UXC_U3 datasheet R0.1, status "Preview".

Drawn in KiCad, not built. The datasheet has no reference schematic, so values not named below are engineering judgement.

## From the datasheet

| Item | Value |
|---|---|
| DP lanes | Pins 13/14 are D0 P/N, 16/17 are D1 P/N. Note pin 13's name is B10_R1N_D0P: DP polarity is the last part of the name |
| AUX | Pins 29, 28, AC coupled, 75-200 nF (C413, C414 on sheet 4) |
| HPD | Pin 36, shared with CC1; "can be configured" as DP RX HPD |
| REXT | 12 kOhm 1% to ground |
| Crystal | 27 MHz, +/-50 ppm |
| Reset | Pull-up to 3.3 V, cap to ground; at least 12 ms after VDD12 |
| Sequence | VDD12 at least 1 ms after VCC33_IO |
| I2C_ADDR | Below 800 mV: 0x52 (8-bit) |

## My choices

| Item | Choice | Why |
|---|---|---|
| Decoupling | 100 nF per supply pad, 10 uF per rail | Datasheet gives none, and its current table is blank |
| Y3 load | 33 pF | 2 x (20 pF - 3 pF assumed stray) |
| RST_N | 100k, 1 uF, about 66 ms | Covers U38's delay plus 12 ms |
| DP_HPD pull-down | R506 100k | Reads "no display" while U9 is in reset |
| I2C | On I2C_SYS, approved by the owner; R502, R503 not fitted | Sheet 2 already has R296, R297 (10k). Fit R502, R503 if edges are slow at 400 kHz |
| Firmware pads | J10: 3V3, GND, SCL, SDA, DP, DM, INT | Both firmware paths the datasheet names reach a pad |
| Footprint | KiCad QFN-48 6x6, 4.6 mm pad | Datasheet's recommended footprint is TBD; package pad is 4.5 mm nominal |

## Open issues

1. **MODE_SEL levels are not in the datasheet.** R507 and R508 are not fitted until Lontium confirms.
2. **DC AUX pins 27 and 30.** R509 and R510 (0 Ohm, not fitted) link them to U13_AUX_N and U13_AUX_P, on U13's side of C413 and C414. Fit them if Lontium says DP-input firmware needs DC AUX.
3. **Firmware must set pin 36 to HPD** and select DP input rather than Type-C. Whether parts ship programmed is unconfirmed.
4. **Firmware over shared I2C.** An adapter on J10 shares the bus with U2, U34 and U39, so U39 must release the bus while loading U9. J9 and J10 are the same bus.
