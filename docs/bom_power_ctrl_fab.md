# `power_ctrl` BOM & Fab Stock Verification

- **Board:** `boards/power_ctrl/power_ctrl.kicad_pcb` (60.0 x 40.0 mm, 2L, FR-4 1.6 mm, 1 oz, green, lead-free HASL; measured `min_drill_mm = 0.2` from `U2` thermal via pads; board vias are 0.3/0.4 mm, THT pads 1.0 mm)
- **Schematic:** `boards/power_ctrl/power_ctrl.kicad_sch`
- **Fab spec:** `boards/power_ctrl/power_ctrl.fab.json`
- **Status:** **100% in-stock BOM applied** to both schematic and PCB (2026-12-20). Verified clean: **0 ERC errors/warnings**, **0 DRC errors**, **0 unconnected**, **0 schematic parity issues**.
- **Assembly tier note:** `U2` (`ESP32-S3-WROOM-1-N8`, `C2913198`) is `standard_only`, and `J1–J4` + `U1` are THT. If assembled by the fab, `U2` places the order in Standard PCBA (or THT parts can be hand-soldered / left DNP for SMT-only assembly).

## Finalized BOM Summary (27 components / 19 unique MPNs — 100% In Stock at the Fab)

| RefDes | Qty | Value | Footprint | MPN | Fab Part # | Stock | Tier / Mount | Notes |
|---|---:|---|---|---|---|---:|---|---|
| C1, C3, C5 | 3 | 10uF 50V | C_1206 | `CL31A106KBHNNNE` | `C13585` | 3,300,000+ | **Basic** / SMD | Samsung, 10uF 50V X5R 1206 ($0.067). Consolidated C1/C3/C5 and replaced OOS/not-carried Murata parts. |
| C2, C6 | 2 | 100nF 50V | C_0603 | `CC0603KRX7R9BB104` | `C14663` | 29,089,164 | **Basic** / SMD | YAGEO, 100nF 50V X7R 0603. Consolidated C6 with C2. |
| C4, C9 | 2 | 470uF 10V | CP_Elec_8x6.2 | `EEE-FK1A471P` | `C178530` | 270 | Extended / SMD | Panasonic, 470uF 10V ($0.440, catalog match `EEEFK1A471P`). Consolidated C4 with C9. |
| C7 | 1 | 1uF 50V | C_0603 | `CL10A105KB8NNNC` | `C15849` | 12,700,000+ | **Basic** / SMD | Samsung, 1uF 50V X5R 0603 ($0.009). Upgraded from Extended 10V part. |
| C8 | 1 | 10nF 50V | C_0603 | `0603B103K500NT` | `C57112` | 4,600,000+ | **Basic** / SMD | FH, 10nF 50V X7R 0603 ($0.004). Swapped to Basic part. |
| D1 | 1 | SS14 | D_SMA | `SS14` | `C2480` | 2,741,684 | **Basic** / SMD | MDD `SS14`, SMA DO-214AC ($0.019). |
| D2 | 1 | SMAJ12A | D_SMA | `SMAJ12A` | `C19077531` | 3,443 | **Preferred** / SMD | No-fee Preferred drop-in ($0.037). |
| D3, D4 | 2 | PESD5V0S1UL | D_SOD-882 | `PESD5V0S1UL,315` | `C85402` | 253,013 | Extended / SMD | Nexperia, DFN1006-2 / SOD-882 ($0.021). |
| F1 | 1 | 100mA 60V | Fuse_1206 | `0ZCJ0010FF2E` | `C194142` | 10,106 | Extended / SMD | Bel Fuse, 1206 PTC ($0.153). |
| F2 | 1 | 2A hold 30V | Fuse_1812 | `BSMD1812-200-30V` | `C960026` | 336,000+ | Extended / SMD | BHFUSE, 2A hold / 4A trip / 30V, 1812 ($0.110). Replaced OOS `MF-MSMF200/16X-2`. |
| J1 | 1 | VBAT_2S_AUX | JST_XH_B2B-XH-A_1x02 | `B2B-XH-A(LF)(SN)` | `C158012` | 281,449 | Extended / **THT** | JST, white, 2P 2.50mm ($0.037). Updated to full RoHS MPN suffix for clean matching. |
| J2 | 1 | DEBUG_UART_BOOT | PinHeader_1x06_2.54mm | `PZ254V-11-06P` | `C492405` | 107,000+ | Extended / **THT** | XFCN, 1x6P 2.54mm THT ($0.044). Replaced Harwin `M20-9990646`. |
| J3, J4 | 2 | ESC_BEC_PWM / SERVO_RUDDER | PinHeader_1x03_2.54mm | `PZ254V-11-03P` | `C2937625` | 798,000+ | Extended / **THT** | XFCN, 1x3P 2.54mm THT ($0.019). Replaced Harwin `M20-9990346`. |
| R1, R2 | 2 | 10k | R_0603 | `0603WAF1002T5E` | `C25804` | 47,100,000+ | **Basic** / SMD | UNI-ROYAL, 10k 1% 0603 ($0.002). Swapped to Basic part. |
| R3, R4 | 2 | 100R | R_0603 | `0603WAF1000T5E` | `C22775` | 12,500,000+ | **Basic** / SMD | UNI-ROYAL, 100R 1% 0603 ($0.002). Swapped to Basic part. |
| R5 | 1 | 100k 1% | R_0603 | `0603WAF1003T5E` | `C25803` | 17,500,000+ | **Basic** / SMD | UNI-ROYAL, 100k 1% 0603 ($0.002). Swapped to Basic part. |
| R6 | 1 | 47k 1% | R_0603 | `0603WAF4702T5E` | `C25819` | 4,900,000+ | **Basic** / SMD | UNI-ROYAL, 47k 1% 0603 ($0.003). Swapped to Basic part. |
| U1 | 1 | TSR 1-2433 | Converter_DCDC_TRACO_TSR-1_THT | `TSR 1-2433` | `C53183919` | 663 | Extended / **THT** | In stock at the fab (YLPTEC, SIP 11.6x7.5mm, 6–36V -> 3.3V 1A, $5.47). Can also be left DNP and hand-soldered. |
| U2 | 1 | ESP32-S3-WROOM-1-N8 | RF_Module:ESP32-S3-WROOM-1 | `ESP32-S3-WROOM-1-N8` | `C2913198` | 1,046 | Extended (`standard_only`) / SMD | Espressif Systems ($4.364). Triggers Standard PCBA tier if fab-assembled. |

## Optimization & Consolidation Summary

- **Unique BOM lines reduced:** 22 -> **19** (`C1/C3/C5` unified, `C2/C6` unified, `C4/C9` unified).
- **Basic / Preferred lines:** **10 of 19 lines** (15 of 27 placements) are Basic (9 lines) or Preferred (1 line, `D2`), leaving only 5 Extended SMD lines (`C4/C9`, `D3/D4`, `F1`, `F2`, `U2`) and 4 Extended THT lines (`J1`, `J2`, `J3/J4`, `U1`).
- **Layout preservation:** All footprints remained unchanged; values and `MPN` fields were synced to `boards/power_ctrl/power_ctrl.kicad_pcb` without moving any footprints or disturbing routing.
