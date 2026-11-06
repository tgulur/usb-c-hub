# Sheet 6: hdmi_out connection tables

## Nets

| Net | Connections |
|---|---|
| 3V3 | R603.1 |
| 5V_PORT | F601.1 |
| HDMI_5V | J6.18 F601.2 C601.1 R601.1 R602.1 |
| HDMI_CEC | J6.13 U41.4 R603.2 |
| HDMI_DDC_SCL | J6.15 U41.2 R602.2 |
| HDMI_DDC_SDA | J6.16 U41.1 R601.2 |
| HDMI_HPD | J6.19 U41.5 R604.1 |
| TMDS_CLK_N | J6.12 U33.2 |
| TMDS_CLK_P | J6.10 U33.1 |
| TMDS_D0_N | J6.9 U33.5 |
| TMDS_D0_P | J6.7 U33.4 |
| TMDS_D1_N | J6.6 U40.2 |
| TMDS_D1_P | J6.4 U40.1 |
| TMDS_D2_N | J6.3 U40.5 |
| TMDS_D2_P | J6.1 U40.4 |
| GND | J6.2 J6.5 J6.8 J6.11 J6.17 J6.SH U33.3 U33.8 U40.3 U40.8 U41.3 U41.8 C601.2 R604.2 |

## Parts

| Ref | Part | MPN | Fab part | Footprint |
|---|---|---|---|---|
| J6 | HDMI type A receptacle | 10029449-111RLF | C427307 | Connector_Video:HDMI_A_Amphenol_10029449-x01xLF_Horizontal |
| U33 | 10 Gbps ESD array | TPD4E02B04DQAR | C106794 | Package_SON:USON-10_2.5x1.0mm_P0.5mm |
| U40 | 10 Gbps ESD array | TPD4E02B04DQAR | C106794 | Package_SON:USON-10_2.5x1.0mm_P0.5mm |
| U41 | 5.5V ESD array | TPD4E05U06DQAR | C138714 | Package_SON:USON-10_2.5x1.0mm_P0.5mm |
| F601 | PTC fuse, hold 200 mA, 30V, 4.5 Ohm max | JK-SMD0805-020-30V | C516070 | Fuse:Fuse_0805_2012Metric |
| C601 | 100 nF 16V X7R 0402 | CL05B104KO5NNNC | C1525 | Capacitor_SMD:C_0402_1005Metric |
| R601 | 2 kOhm 1% 0402 | 0402WGF2001TCE | C4109 | Resistor_SMD:R_0402_1005Metric |
| R602 | 2 kOhm 1% 0402 | 0402WGF2001TCE | C4109 | Resistor_SMD:R_0402_1005Metric |
| R603 | 27 kOhm 1% 0402 | 0402WGF2702TCE | C25771 | Resistor_SMD:R_0402_1005Metric |
| R604 | 100 kOhm 1% 0402 | 0402WGF1003TCE | C25741 | Resistor_SMD:R_0402_1005Metric |
