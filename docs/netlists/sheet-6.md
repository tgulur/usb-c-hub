# Sheet 6: hdmi_out notes

Tables: [tables_sheet6.md](tables_sheet6.md). Machine-readable: [sheet6_hdmi_out.csv](sheet6_hdmi_out.csv). Generator: `docs/schematic/gen_sheet6.py`.

Drawn in KiCad, not built.

| Item | Choice | Why |
|---|---|---|
| J6 | Amphenol 10029449-111RLF, KiCad's 10029449-x01xLF footprint | Already in the BOM; footprint family matches, check the land pattern at layout |
| TMDS ESD | U33, U40 TPD4E02B04 | 3.6 V suits TMDS, whose sink pull-ups are 3.3 V |
| Control ESD | U41 TPD4E05U06 on SDA, SCL, CEC, HPD | Four channels, 5.5 V suits the 5 V DDC and HPD lines |
| F601 | 200 mA hold, 4.5 Ohm max | 5.145 V less 0.25 V is 4.9 V at 55 mA, above HDMI's 4.8 V floor |
| R601, R602 | 2k from DDC to HDMI 5V | Top of HDMI's 1.5k to 2k source range; 2k is a basic part |
| R603 | 27k from CEC to 3V3 | HDMI's CEC pull-up; U9 pin 24 is 3.3 V tolerant |
| R604 | 100k from HPD to GND | Reads "no display" with nothing plugged in |

## HPD

J6 pin 19 goes through U41 to **U9 pin 44 (HTX_HPD)**, the HDMI-side input ERC flagged. U9 pin 36 is a different signal: it drives DP_HPD upstream to U13 and U2. Joining them would connect the HDMI connector straight to the laptop's HPD, so they stay separate and U9's firmware links them.

## Open issues

1. **5V_PORT sag.** During a Fast Role Swap the rail may fall to 4.75 V, below HDMI's 4.8 V floor, for that short window.
