# `power_ctrl` BOM & Fab Stock Verification

- **Board:** `boards/power_ctrl/power_ctrl.kicad_pcb` (60.0 x 40.0 mm, 2L, FR-4 1.6 mm, 1 oz, green, lead-free HASL; measured `min_drill_mm = 0.2` from `U2` thermal via pads; board vias are 0.3/0.4 mm, THT pads 1.0 mm)
- **Fab spec:** `boards/power_ctrl/power_ctrl.fab.json`
- **Snapshot / live check date:** 2026-12-20 / 2026-12-21
- **Assembly tier note:** `U2` (`ESP32-S3-WROOM-1-N8`, `C2913198`) is `standard_only`, and `J1–J4` + `U1` are THT. If assembled by the fab, `U2` places the order in Standard PCBA (or THT parts can be hand-soldered / left DNP for SMT-only assembly).

## BOM Stock Summary (27 components / 22 unique MPNs)

| RefDes | Qty | Value | Footprint | Schematic MPN | Fab Part # | Stock | Tier / Mount | Status & Recommended Drop-In Alternative |
|---|---:|---|---|---|---|---:|---|---|
| C1, C3 | 2 | 10uF 16V | C_1206 | `GRM31CR61C106KA88L` | `C97952` | 0 | Extended / SMD | **Out of stock.** Replace with `CL31A106KBHNNNE` (`C13585`, Samsung, 10uF 50V X5R 1206, **Basic**, stock 3.3M, $0.067). Can unify C1, C3, C5. |
| C2 | 1 | 100nF 50V | C_0603 | `CC0603KRX7R9BB104` | `C14663` | 29,089,164 | **Basic** / SMD | In stock. Exact match. |
| C4 | 1 | 470uF 6.3V | CP_Elec_8x6.2 | `EEE-FK0J471P` | `C336708` | 534 | Extended / SMD | In stock (matched as `EEEFK0J471P`). Optional: consolidate with C9 (`C178530`, 470uF 10V) to drop 1 extended line. |
| C5 | 1 | 10uF 6.3V | C_1206 | `GRM31CR60J106ME19L` | — | Not carried | — / SMD | **Not carried.** Replace with `CL31A106KBHNNNE` (`C13585`, 10uF 50V X5R 1206, **Basic**, stock 3.3M, $0.067). |
| C6 | 1 | 100nF 16V | C_0603 | `CC0603KRX7R7BB104` | `C108079` | 606,568 | Extended / SMD | In stock. Optional no-fee consolidation: use C2 `CC0603KRX7R9BB104` (`C14663`, 100nF 50V X7R 0603, **Basic**). |
| C7 | 1 | 1uF 10V | C_0603 | `GRM188R61A105KA61D` | `C86012` | 18,847 | Extended / SMD | In stock. Optional **Basic** drop-in: `CL10A105KB8NNNC` (`C15849`, Samsung, 1uF 50V X5R 0603, stock 12.7M, $0.009). |
| C8 | 1 | 10nF 50V | C_0603 | `CC0603KRX7R9BB103` | `C100042` | 5,575,919 | Extended / SMD | In stock. Optional **Basic** drop-in: `0603B103K500NT` (`C57112`, FH, 10nF 50V X7R 0603, stock 4.6M, $0.004). |
| C9 | 1 | 470uF 10V | CP_Elec_8x6.2 | `EEE-FK1A471P` | `C178530` | 270 | Extended / SMD | In stock (matched as `EEEFK1A471P`, $0.440). |
| D1 | 1 | SS14 | D_SMA | `SS14` | `C2480` | 2,741,684 | **Basic** / SMD | In stock (MDD `SS14`, SMA DO-214AC, $0.019). |
| D2 | 1 | SMAJ12A | D_SMA | `SMAJ12A` | `C113957` | 79,377 | Extended / SMD | In stock (MDD `SMAJ12A`). Optional **Preferred** (no-fee) drop-in: `SMAJ12A` (`C19077531`, stock 3,443, $0.037). |
| D3, D4 | 2 | PESD5V0S1UL | D_SOD-882 | `PESD5V0S1UL,315` | `C85402` | 253,013 | Extended / SMD | In stock (Nexperia, DFN1006-2 / SOD-882, $0.021). |
| F1 | 1 | 100mA 60V | Fuse_1206 | `0ZCJ0010FF2E` | `C194142` | 10,106 | Extended / SMD | In stock (Bel Fuse, 1206 PTC, $0.153). |
| F2 | 1 | 2A hold | Fuse_1812 | `MF-MSMF200/16X-2` | `C49303215` | 0 | Extended / SMD | **Out of stock.** Replace with `BSMD1812-200-30V` (`C960026`, BHFUSE, 2A hold / 4A trip / 30V, 1812, stock 336k, $0.110) or `1812L200/16GR` (`C18198340`, LUTE, 2A hold / 16V, 1812, stock 67k, $0.057). |
| J1 | 1 | VBAT_2S_AUX | JST_XH_B2B-XH-A_1x02 | `B2B-XH-A` | `C158012` | 281,449 | Extended / **THT** | In stock under full RoHS MPN `B2B-XH-A(LF)(SN)` (JST, white, $0.037). Update MPN suffix for clean matching. |
| J2 | 1 | DEBUG_UART_BOOT | PinHeader_1x06_2.54mm | `M20-9990646` | `C3326083` | 238 | Extended / **THT** | In stock (Harwin, $0.420). Lower-cost high-stock drop-in: `PZ254V-11-06P` (`C492405`, XFCN, 1x6P 2.54mm THT, stock 107k, $0.044) or `2.54-1x6PStraight pin` (`C37208`, stock 130k, $0.042). |
| J3, J4 | 2 | ESC_BEC_PWM / SERVO_RUDDER | PinHeader_1x03_2.54mm | `M20-9990346` | `C5355646` | 662 | Extended / **THT** | In stock (Harwin, $0.172). Lower-cost high-stock drop-in: `PZ254V-11-03P` (`C2937625`, XFCN, 1x3P 2.54mm THT, stock 798k, $0.019). |
| R1, R2 | 2 | 10k | R_0603 | `RC0603FR-0710KL` | `C98220` | 13,075,565 | Extended / SMD | In stock (YAGEO). Optional **Basic** drop-in: `0603WAF1002T5E` (`C25804`, UNI-ROYAL, 10k 1% 0603, stock 47.1M, $0.002). |
| R3, R4 | 2 | 100R | R_0603 | `RC0603FR-07100RL` | `C105588` | 6,158,008 | Extended / SMD | In stock (YAGEO). Optional **Basic** drop-in: `0603WAF1000T5E` (`C22775`, UNI-ROYAL, 100R 1% 0603, stock 12.5M, $0.002). |
| R5 | 1 | 100k 1% | R_0603 | `RC0603FR-07100KL` | `C14675` | 10,309,668 | Extended / SMD | In stock (YAGEO). Optional **Basic** drop-in: `0603WAF1003T5E` (`C25803`, UNI-ROYAL, 100k 1% 0603, stock 17.5M, $0.002). |
| R6 | 1 | 47k 1% | R_0603 | `RC0603FR-0747KL` | `C105579` | 10,174,187 | Extended / SMD | In stock (YAGEO). Optional **Basic** drop-in: `0603WAF4702T5E` (`C25819`, UNI-ROYAL, 47k 1% 0603, stock 4.9M, $0.003). |
| U1 | 1 | TSR 1-2433 | Converter_DCDC_TRACO_TSR-1_THT | `TSR 1-2433` | `C53183919` | 663 | Extended / **THT** | Traco Power original is gone; fab stocks `TSR 1-2433` from **YLPTEC** (`C53183919`, SIP 11.6x7.5mm, 6–36V -> 3.3V 1A, $5.47). Lower-cost high-stock pin-compatible drop-in: `K7803M-1000R3` (`C22749779`, YLPTEC, 6–36V -> 3.3V 1A, stock 2,540, $2.05) or `C2916516` (DEXU, 4.5–30V -> 3.3V 1A, stock 1,006, $1.66) — verify pinout (1=Vin, 2=GND, 3=Vout) before ordering. |
| U2 | 1 | ESP32-S3-WROOM-1-N8 | RF_Module:ESP32-S3-WROOM-1 | `ESP32-S3-WROOM-1-N8` | `C2913198` | 1,046 | Extended (`standard_only`) / SMD | In stock (Espressif Systems, $4.364). Triggers Standard PCBA tier if fab-assembled. |

## Actionable Summary

1. **Must replace before fab assembly (3 lines, 4 placements):**
   - `C1, C3` (`GRM31CR61C106KA88L`, 0 stock) and `C5` (`GRM31CR60J106ME19L`, not carried) -> unify to `CL31A106KBHNNNE` (`C13585`, 10uF 50V X5R 1206, Basic).
   - `F2` (`MF-MSMF200/16X-2`, 0 stock) -> replace with `BSMD1812-200-30V` (`C960026`, 2A hold / 30V, 1812) or `1812L200/16GR` (`C18198340`, 2A hold / 16V, 1812).
2. **MPN / sourcing notes:**
   - `J1`: update `B2B-XH-A` -> `B2B-XH-A(LF)(SN)` (`C158012`) for exact catalog match.
   - `U1`: Traco Power `TSR 1-2433` is not stocked; fab carries YLPTEC `TSR 1-2433` (`C53183919`, $5.47) or lower-cost SIP-3 `K7803M-1000R3` (`C22749779`, $2.05, 6–36V in). Alternatively leave U1/J1–J4 unpopulated and hand-solder THT parts.
   - `J2, J3, J4`: Harwin `M20-9990646` (`C3326083`) and `M20-9990346` (`C5355646`) are in stock, or swap to XFCN `PZ254V-11-06P` (`C492405`) / `PZ254V-11-03P` (`C2937625`) for ~10x lower unit cost and deep stock.
3. **Optional Basic/no-fee swaps (8 lines):** `C6` -> `C14663`, `C7` -> `C15849`, `C8` -> `C57112`, `D2` -> `C19077531` (preferred), `R1/R2` -> `C25804`, `R3/R4` -> `C22775`, `R5` -> `C25803`, `R6` -> `C25819`.
