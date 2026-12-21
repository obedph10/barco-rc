# Auditoría de Huellas, Pinout/Polaridad y Modelos 3D — `power_ctrl`

- **Proyecto:** `Barco-RC` — placa `boards/power_ctrl/power_ctrl.kicad_pcb` y `boards/power_ctrl/power_ctrl.kicad_sch`
- **Dimensiones y capas:** `60.00 × 40.00 mm`, 2 capas de cobre (`F.Cu`, `B.Cu`)
- **Alcance:** Auditoría de solo lectura de los **27 componentes** (**19 MPN únicos**) colocados en `power_ctrl`, verificando pinout, polaridad, geometría de pads/taladros (vs. datasheets y biblioteca de partes del fabricante) y modelos 3D (exportación STEP `--subst-models` + inspección visual 3D `top`/`bottom`/`iso`).
- **Fecha:** 2026-12-20

---

## Resumen Ejecutivo

| Estado | Cantidad de referencias | Hallazgos principales |
| :--- | :---: | :--- |
| **FAIL (Crítico)** | **4** (`D2`, `D3`, `D4`, `F2`) | 1) **`D2` (`SMAJ12A`) con polaridad invertida** (cortocircuito directo `VIN_PROT` → `GND` a ~0.7 V).<br>2) **`D3` y `D4` (`PESD5V0S1UL,315`) con polaridad invertida** (anclan señales PWM `/ESC_SIG` y `/SERVO_SIG` a ~0.7 V).<br>3) **`F2` (`BSMD1812-200-30V`) sin modelo 3D** (`Fuse_1812_4532Metric.step` inexistente) y discrepancia de geometría de pads (`Δ span = 0.569 mm`, `Δ gap interno = 0.851 mm`). |
| **WARN (Advertencia)** | **6** (`C4`, `C9`, `J2`, `J3`, `J4`, `U2`) | 1) **`C4`/`C9` (`EEE-FK1A471P`)** usan símbolo esquemático no polarizado (`Device:C_Small`) aunque en PCB la polaridad es correcta; ancho de pad `2.50 mm` vs. `1.60 mm` recomendado por Panasonic.<br>2) **`J2`/`J3`/`J4` (`PZ254V-11-xxP`)** tienen taladro PTH `1.00 mm` ajustado para pines cuadrados de `0.64 mm` (diagonal `0.905 mm`; recomendado `1.05–1.10 mm`).<br>3) **`U2` (`ESP32-S3-WROOM-1-N8`)** tiene 12 vías térmicas de `0.20 mm` de taladro en pad 41 en una placa de **2 capas** (debajo del mínimo estándar gratuito de `0.30 mm` del fabricante). |
| **PASS** | **17** (`U1`, `D1`, `F1`, `J1`, `C1–C3`, `C5–C8`, `R1–R6`) | Pinout, polaridad, geometría IPC/datasheet y modelos 3D verificados y conformes. |

---

## Hallazgos Críticos (FAIL) — Acción Obligatoria Antes de Fabricación

### 1. `D2` (`SMAJ12A`, código `C19077531`) — Polaridad Invertida (Cortocircuito en `VIN_PROT`)
- **Evidencia del componente:** `SMAJ12A` (DO-214AC / SMA) es un diodo TVS **unidireccional** (`Pin 1 = K / Cátodo`, `Pin 2 = A / Ánodo`).
- **Evidencia en esquemático y PCB:**
  - El esquemático utilizó el símbolo bidireccional `Device:D_TVS` (pines `A1`, `A2`).
  - La huella `Diode_SMD:D_SMA` tiene la barra de cátodo en serigrafía (`F.SilkS`, `x = -3.51 mm`) y la banda plateada del modelo 3D en el **Pad 1**.
  - Conexión actual en PCB (`rot = 0°`): **Pad 1 (`K`) → `GND`**, **Pad 2 (`A`) → `VIN_PROT`** (`+6.0 a +8.4 V`).
- **Impacto:** Al energizar la batería 2S, `D2` queda polarizado en directa entre `VIN_PROT` y `GND`, fijando el riel a ~0.7 V y disparando inmediatamente el fusible rearmable `F1` (`100 mA`).
- **Corrección requerida:** Reemplazar el símbolo por un TVS unidireccional (`K`/`A`) e invertir la conexión para que **Pad 1 (`K`) → `VIN_PROT`** y **Pad 2 (`A`) → `GND`** (o bien sustituir el MPN por la versión bidireccional `SMAJ12CA`).

### 2. `D3` y `D4` (`PESD5V0S1UL,315`, código `C85402`) — Polaridad Invertida (Anulan PWM de ESC y Servo)
- **Evidencia del componente:** Nexperia `PESD5V0S1UL,315` (DFN1006-2 / SOD-882) es un diodo de protección ESD **unidireccional** (`Pin 1 = C / Cátodo`, `Pin 2 = A / Ánodo`).
- **Evidencia en esquemático y PCB:**
  - El esquemático utilizó el símbolo bidireccional `Device:D_TVS` (`A1`, `A2`).
  - La huella `Diode_SMD:D_SOD-882` marca la barra de cátodo en serigrafía (`F.SilkS`, `x = -0.81 mm`) del lado del **Pad 1**.
  - Conexión actual en PCB (`rot = 0°`): **Pad 1 (`K`) → `GND`**, **Pad 2 (`A`) → `/ESC_SIG` (`D3`) y `/SERVO_SIG` (`D4`)**.
- **Impacto:** Cuando el ESP32-S3 saca nivel lógico ALTO (`3.3 V`) en `PWM_ESC` o `PWM_SERVO`, `D3`/`D4` conducen en directa hacia `GND`, recortando las señales PWM a ~0.7 V (drenando ~26 mA a través de `R3`/`R4` de `100 Ω`) e impidiendo que el ESC y el servo respondan.
- **Corrección requerida:** Cambiar a símbolo de TVS unidireccional e invertir las conexiones para que **Pad 1 (`K`) → `/ESC_SIG` / `/SERVO_SIG`** y **Pad 2 (`A`) → `GND`** (o sustituir por versión bidireccional `PESD5V0S1BL`).

### 3. `F2` (`BSMD1812-200-30V`, código `C960026`) — Modelo 3D Faltante y Discrepancia de Geometría
- **Modelo 3D faltante:** `kicad-cli pcb export step --subst-models` reportó:
  ```text
  Could not add 3D model for F2.
  File not found: ${KICAD10_3DMODEL_DIR}/Fuse.3dshapes/Fuse_1812_4532Metric.step
  ```
  Confirmado visualmente en los renders 3D (`top` e `iso`): aparecen solo los dos pads desnudos sin cuerpo 3D.
- **Geometría de pads (`Δ ≥ 0.15 mm`):**
  - Huella colocada (`Fuse:Fuse_1812_4532Metric`): span centro-a-centro **`4.275 mm`**, pads **`1.125 × 3.40 mm`**, separación interna **`3.150 mm`**, span externo `5.400 mm`.
  - Huella de referencia del componente (`C960026`, BHFUSE 1812): span **`3.706 mm`** (**`Δ = 0.569 mm`**), pads **`1.407 × 3.499 mm`** (**`Δ largo = 0.282 mm`**), separación interna **`2.299 mm`** (**`Δ gap = 0.851 mm`**).
  - La longitud del cuerpo `BSMD1812-200-30V` es `4.37–4.73 mm` con terminales `≥ 0.30 mm` (típ. `0.50–0.75 mm`), por lo que una separación interna de `3.150 mm` deja un filete interior mínimo/crítico.
- **Corrección requerida:** Asignar un modelo 3D válido (p. ej. 1812 estándar o modelo STEP del componente) y ajustar la huella a pads de `~1.50–1.80 × 3.45 mm` con separación interna `~2.30 mm` (span centro-a-centro `~3.80–4.00 mm`).

---

## Tabla Completa de Auditoría por Componente (19 MPN Únicos / 27 Referencias)

| Ref(s) | MPN / Código | Huella KiCad | Pinout / Polaridad | Geometría PCB vs. Datasheet / Ref. | Modelo 3D | Estado |
| :--- | :--- | :--- | :--- | :--- | :--- | :---: |
| **`U1`** | `TSR 1-2433` (`C53183919`, YLPTEC) | `Converter_DCDC:Converter_DCDC_TRACO_TSR-1_THT` | **OK**: `1:Vin (VIN_PROT)`, `2:GND`, `3:Vout (+3V3)` — coincide con SIP-3 YLPTEC y TRACO. | **OK**: Pitch `2.54 mm` (`Δ=0`), pads `1.5×2.5 mm`, taladro `1.00 mm` (pin `0.5×0.3 mm`, diag `0.58 mm`), contorno `11.94×7.85 mm` vs. cuerpo `11.6×7.5×10.2 mm`. *(Nota: `C53183919` es YLPTEC con `Vin_min=6 V` vs. `4.75 V` de TRACO; válido para LiPo 2S `6.0–8.4 V`).* | **OK**: Bloque rojo SIP-3 bien asentado, sin colisión con `J1` (~1.87 mm de luz), sin sobresalir del borde. | **PASS** |
| **`U2`** | `ESP32-S3-WROOM-1-N8` (`C2913198`, Espressif) | `RF_Module:ESP32-S3-WROOM-1` | **OK**: 41 pines verificados (`1:GND`, `2:3V3`, `3:EN`, `4:IO4`, `12:IO8`, `15:IO3`, `27:IO0`, `36:RXD0`, `37:TXD0`, `40:GND`, `41:EP/GND`). | **WARN (DFM)**: Pitch `1.27 mm` (`Δ=0`), pads `0.90×1.50 mm` (`Δ=0`), span `1–40 = 17.50 mm` (coincide con datasheet Espressif; ref. `C2913198` usa `17.80 mm`, `Δ=0.30 mm`). Pad térmico 41 (`3.9×3.9 mm`) tiene **12 vías PTH con taladro `0.20 mm`** en placa de **2 capas** (por debajo del mínimo gratuito de `0.30 mm` del fabricante). | **OK**: Blindaje y antena correctamente orientados hacia el borde derecho (`rot=-90°`, a `0.75 mm` del borde, con zona keepout de cobre en `B.Cu`). | **WARN** |
| **`D1`** | `SS14` (`C2480`, MDD) | `Diode_SMD:D_SMA` | **OK**: `1:K → VIN_PROT`, `2:A → Net-(D1-A)` (`F1.2`). Conducción directa correcta para protección contra polaridad inversa. | **OK (IPC)**: Span `4.00 mm` vs. `3.93 mm` (`Δ=0.07 mm`), pads `2.50×1.80 mm` vs. `1.52×1.68 mm` (`Δ largo=0.98 mm`, longitud IPC-7351B generosa y soldable para DO-214AC). | **OK**: Banda de cátodo alineada al Pad 1 (`VIN_PROT`). | **PASS** |
| **`D2`** | `SMAJ12A` (`C19077531`, hongjiacheng) | `Diode_SMD:D_SMA` | **FAIL**: TVS **unidireccional** (`1:K, 2:A`) cableado con `Device:D_TVS` bidireccional: `1:K → GND`, `2:A → VIN_PROT` (**cortocircuito directo**). | **OK (IPC)**: Span `4.00 mm` vs. `4.81 mm` (`Δ=0.81 mm`), pads `2.50×1.80 mm` vs. `2.05×1.62 mm` (`Δ=0.45 mm`); span externo `6.50 mm` cubre pines DO-214AC. | **OK (geometría)** / **Confirma FAIL**: Banda plateada del modelo 3D apunta a `GND`. | **FAIL** |
| **`D3`, `D4`** | `PESD5V0S1UL,315` (`C85402`, Nexperia) | `Diode_SMD:D_SOD-882` | **FAIL**: ESD **unidireccional** (`1:K, 2:A`) cableado con `Device:D_TVS` bidireccional: `1:K → GND`, `2:A → /ESC_SIG` y `/SERVO_SIG` (**ancla PWM a ~0.7 V**). | **OK**: Span `0.70 mm` vs. `0.65 mm` (`Δ=0.05 mm`), pads `0.40×0.70 mm` vs. `0.35×0.50 mm` (`Δ ancho=0.20 mm`, coincide con recomendación Nexperia DFN1006-2 `0.60–0.70 mm`). Incluye 2 aberturas de pasta `0.30×0.60 mm`. | **OK (geometría)** / **Confirma FAIL**: Barra de cátodo apunta a `GND`. | **FAIL** |
| **`C4`, `C9`** | `EEE-FK1A471P` (`C178530`, Panasonic) | `Capacitor_SMD:CP_Elec_8x6.2` | **WARN**: En PCB la polaridad es **correcta** (`1:+ → +3V3/BEC6V`, `2:- → GND`), pero el esquemático usa `Device:C_Small` (**no polarizado**). | **WARN**: Span `6.10 mm` y gap `2.10 mm` vs. datasheet Panasonic Case E (`a=2.20, b=4.00, c=1.60 mm` → span `6.20 mm`, `Δ=0.10 mm` OK); pero ancho de pad `2.50 mm` vs. `1.60 mm` (`Δ=0.90 mm`) y ref. `C178530` (`6.53 mm`, `4.2×1.4 mm`). Soldable, pero más ancho que el datasheet. | **OK**: Base biselada y `+` en Pad 1 (`+`), franja negra del cilindro en Pad 2 (`-`). | **WARN** |
| **`F1`** | `0ZCJ0010FF2E` (`C194142`, Bel Fuse) | `Fuse:Fuse_1206_3216Metric` | **OK**: No polarizado (`VBAT_RAW` ↔ `Net-(D1-A)`). | **OK**: Span `2.80 mm` vs. `2.89 mm` (`Δ=0.09 mm`), pads `1.25×1.75 mm` vs. `1.19×1.73 mm` (`Δ=0.06 mm`). | **OK**: Presente y alineado. | **PASS** |
| **`F2`** | `BSMD1812-200-30V` (`C960026`, BHFUSE) | `Fuse:Fuse_1812_4532Metric` | **OK**: No polarizado (`/BEC_RAW` ↔ `BEC6V`). | **FAIL**: Span `4.275 mm` vs. `3.706 mm` (`Δ=0.569 mm`), pads `1.125×3.40 mm` vs. `1.407×3.499 mm` (`Δ=0.282 mm`), gap interno `3.150 mm` vs. `2.299 mm` (`Δ=0.851 mm`). | **FAIL**: Falta archivo `Fuse_1812_4532Metric.step` (pads vacíos en 3D). | **FAIL** |
| **`C1`, `C3`, `C5`** | `CL31A106KBHNNNE` (`C13585`, Samsung) | `Capacitor_SMD:C_1206_3216Metric` | **OK**: MLCC no polarizado (`10 µF 50 V X5R`). | **OK (IPC)**: Span `2.95 mm`, pads `1.15×1.80 mm` (IPC-7351B estándar para 1206; ref. `C13585` `3.19 mm`, `1.49×1.73 mm`, `Δ=0.24/0.34 mm`). | **OK**: Presentes y alineados. | **PASS** |
| **`C2`, `C6`** | `CC0603KRX7R9BB104` (`C14663`, YAGEO) | `Capacitor_SMD:C_0603_1608Metric` | **OK**: MLCC no polarizado (`100 nF 50 V X7R`). | **OK (IPC)**: Span `1.55 mm`, pads `0.90×0.95 mm` (vs. `1.40 mm`, `0.80×0.90 mm`, `Δ=0.15 mm`). | **OK**: Presentes y alineados. | **PASS** |
| **`C7`** | `CL10A105KB8NNNC` (`C15849`, Samsung) | `Capacitor_SMD:C_0603_1608Metric` | **OK**: MLCC no polarizado (`1 µF 50 V X5R`). | **OK (IPC)**: Span `1.55 mm`, pads `0.90×0.95 mm`. | **OK**: Presente y alineado. | **PASS** |
| **`C8`** | `0603B103K500NT` (`C57112`, FH) | `Capacitor_SMD:C_0603_1608Metric` | **OK**: MLCC no polarizado (`10 nF 50 V X7R`). | **OK (IPC)**: Span `1.55 mm`, pads `0.90×0.95 mm`. | **OK**: Presente y alineado. | **PASS** |
| **`R1`, `R2`** | `0603WAF1002T5E` (`C25804`, UNI-ROYAL) | `Resistor_SMD:R_0603_1608Metric` | **OK**: Resistencia `10 kΩ 1%` no polarizada. | **OK (IPC)**: Span `1.65 mm`, pads `0.80×0.95 mm` (vs. `1.51 mm`, `0.81×0.86 mm`, `Δ=0.14 mm`). | **OK**: Presentes y alineados. | **PASS** |
| **`R3`, `R4`** | `0603WAF1000T5E` (`C22775`, UNI-ROYAL) | `Resistor_SMD:R_0603_1608Metric` | **OK**: Resistencia `100 Ω 1%` no polarizada. | **OK (IPC)**: Span `1.65 mm`, pads `0.80×0.95 mm`. | **OK**: Presentes y alineados. | **PASS** |
| **`R5`** | `0603WAF1003T5E` (`C25803`, UNI-ROYAL) | `Resistor_SMD:R_0603_1608Metric` | **OK**: Resistencia `100 kΩ 1%` no polarizada. | **OK (IPC)**: Span `1.65 mm`, pads `0.80×0.95 mm`. | **OK**: Presente y alineado. | **PASS** |
| **`R6`** | `0603WAF4702T5E` (`C25819`, UNI-ROYAL) | `Resistor_SMD:R_0603_1608Metric` | **OK**: Resistencia `47 kΩ 1%` no polarizada. | **OK (IPC)**: Span `1.65 mm`, pads `0.80×0.95 mm`. | **OK**: Presente y alineado. | **PASS** |
| **`J1`** | `B2B-XH-A(LF)(SN)` (`C158012`, JST) | `Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical` | **OK**: `1:VBAT_RAW`, `2:GND`. Ranura del shroud orientada hacia el borde superior (`y=100`), libre de interferencia con `U1`. | **OK**: Pitch `2.50 mm` (`Δ=0`), taladro `1.00 mm` (coincide con `C158012` y datasheet JST `0.9 +0.1/-0 mm`), pads `1.70×2.00 mm` (anillo anular `0.35 mm`). | **OK**: Conector blanco vertical bien asentado, pines sobresalen limpio en `B.Cu`. | **PASS** |
| **`J2`** | `PZ254V-11-06P` (`C492405`, XFCN) | `Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical` | **OK**: `1:+3V3`, `2:GND`, `3:UART_TX`, `4:UART_RX`, `5:ESP_EN`, `6:ESP_BOOT`. Pad 1 cuadrado. | **WARN**: Pitch `2.54 mm` (`Δ=0`), pads `1.70×1.70 mm`, pero taladro **`1.00 mm`** es ajustado para pines cuadrados `0.64 mm` (diagonal **`0.905 mm`**; ref. `C492405` usa `1.10 mm`). Con tolerancia PTH `±0.08 mm` puede quedar en `0.92 mm` (ajuste muy apretado). | **OK**: Presente, asentado, pines rectos en `B.Cu`, sin voladizo (`2.23 mm` del borde). | **WARN** |
| **`J3`, `J4`** | `PZ254V-11-03P` (`C2937625`, XFCN) | `Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical` | **OK**: `1:GND`, `2:BEC_RAW / BEC6V`, `3:ESC_SIG / SERVO_SIG` (orden estándar JR/RC: GND-VCC-SIG). Pad 1 cuadrado. | **WARN**: Pitch `2.54 mm` (`Δ=0`), pads `1.70×1.70 mm`, taladro **`1.00 mm`** ajustado frente a diagonal de pin `0.905 mm` (ref. `C2937625` usa `1.02 mm`; recomendado `1.05–1.10 mm`). | **OK**: Presentes, asentados, sin voladizo (`2.23 mm` del borde). | **WARN** |

---

## Auditoría de Modelos 3D y Exportación STEP

- **Comando ejecutado:** `kicad-cli pcb export step --subst-models`
- **Resultado:** 26 de 27 componentes exportaron su modelo 3D sin errores. **1 error:**
  - `F2`: `File not found: ${KICAD10_3DMODEL_DIR}/Fuse.3dshapes/Fuse_1812_4532Metric.step`
- **Inspección visual (`top`, `bottom`, `iso`):**
  - Ningún componente presenta modelos flotantes, hundidos, rotados 90°/180° respecto a sus pads, ni sobresaliendo del contorno de la placa (`60 × 40 mm`).
  - Los modelos 3D con marcas de polaridad (`D1`, `D2`, `C4`, `C9`, `U2`) coinciden exactamente con sus huellas — lo que confirma visualmente la inversión eléctrica de `D2` (banda de cátodo conectada a `GND`).
  - En `B.Cu` se confirma la zona libre de cobre bajo la antena PCB de `U2` y la proyección limpia de todos los pines THT (`J1–J4`, `U1`).

---

## Lista Priorizada de Correcciones Recomendadas

1. **[CRÍTICO] `D2` (`SMAJ12A`):** Cambiar símbolo a TVS unidireccional y conectar **Pad 1 (`K`) → `VIN_PROT`**, **Pad 2 (`A`) → `GND`** (o cambiar MPN a `SMAJ12CA`).
2. **[CRÍTICO] `D3` y `D4` (`PESD5V0S1UL,315`):** Cambiar símbolo a TVS unidireccional y conectar **Pad 1 (`K`) → `/ESC_SIG` / `/SERVO_SIG`**, **Pad 2 (`A`) → `GND`** (o cambiar MPN a `PESD5V0S1BL`).
3. **[CRÍTICO] `F2` (`BSMD1812-200-30V`):** Asignar modelo 3D válido (1812) y actualizar huella para reducir el gap interno de `3.15 mm` a `~2.30 mm` (pads `~1.5–1.8 × 3.45 mm`, span `~3.8–4.0 mm`).
4. **[RECOMENDADO] `C4`, `C9` (`EEE-FK1A471P`):** Cambiar símbolo esquemático de `Device:C_Small` a `Device:C_Polarized_Small` (manteniendo Pad 1 = `+`, Pad 2 = `-`).
5. **[RECOMENDADO] `U2` (`ESP32-S3-WROOM-1-N8`):** Aumentar los 12 taladros térmicos de pad 41 de `0.20 mm` a `0.30 mm` (con pad `0.60 mm`) para cumplir la regla estándar sin sobrecosto del fabricante en 2 capas.
6. **[RECOMENDADO] `J2`, `J3`, `J4` (`PZ254V-11-xxP`):** Aumentar el taladro PTH de `1.00 mm` a `1.05–1.10 mm` (pad `1.75–1.80 mm`) para garantizar holgura cómoda con pines cuadrados de `0.64 mm` (diagonal `0.905 mm`).

---

## Verificación Post-Corrección (2026-12-20)

Se aplicaron las correcciones críticas (`FAIL`) y recomendadas (`WARN`) de huellas, polaridad/símbolos y modelos 3D directamente sobre `boards/power_ctrl/power_ctrl.kicad_sch` y `boards/power_ctrl/power_ctrl.kicad_pcb` mediante `kicad_edit`, creando la biblioteca local del proyecto `boards/power_ctrl/power_ctrl_local.pretty` (registrada en `boards/power_ctrl/fp-lib-table`) y el modelo 3D `boards/power_ctrl/3dmodels/Fuse_1812_BSMD1812-200-30V.step`.

### Correcciones Aplicadas

| Ref(s) | Cambio aplicado (Esquemático + PCB) | Estado post-fix |
| :--- | :--- | :---: |
| **`D2`** (`SMAJ12A`, `C19077531`) | Símbolo reemplazado de `Device:D_TVS` a `Device:D_Zener` (`rot=270°`) con **Pin 1 (`K`) → `VIN_PROT`** y **Pin 2 (`A`) → `GND`**. En PCB rotado a `rot=180°`: Pad 1 (`K`, banda plateada) en `VIN_PROT` y Pad 2 (`A`) en `GND` sin cruce de pistas. | **PASS** |
| **`D3`, `D4`** (`PESD5V0S1UL,315`, `C85402`) | Símbolo reemplazado de `Device:D_TVS` a `Device:D_Zener` (`rot=270°`) con **Pin 1 (`K`) → `/ESC_SIG` (`D3`) y `/SERVO_SIG` (`D4`)**, **Pin 2 (`A`) → `GND`**. En PCB rotados a `rot=180°` manteniendo la vía de `GND` pegada al Pad 2 (`A`). | **PASS** |
| **`F2`** (`BSMD1812-200-30V`, `C960026`) | Creada huella local `power_ctrl_local:Fuse_1812_BSMD1812-200-30V` según datasheet (pads `1.50 × 3.45 mm`, gap interno `2.30 mm`, span centro-a-centro `3.80 mm`) y modelo 3D STEP `boards/power_ctrl/3dmodels/Fuse_1812_BSMD1812-200-30V.step` (`4.55 × 3.24 × 1.10 mm`). Asignada en esquemático/PCB y re-enrutadas `/BEC_RAW` y `BEC6V` (`1.5 mm` en `F.Cu`). | **PASS** |
| **`C4`, `C9`** (`EEE-FK1A471P`, `C178530`) | Símbolo esquemático actualizado de `Device:C_Small` a `Device:C_Polarized_Small`, confirmando **Pin 1 (`+`) → `+3V3` / `BEC6V`** y **Pin 2 (`-`) → `GND`**. | **PASS** |
| **`J2`, `J3`, `J4`** (`PZ254V-11-06P` / `PZ254V-11-03P`) | Creadas huellas locales `power_ctrl_local:PinHeader_1x06_P2.54mm_D1.08mm` y `power_ctrl_local:PinHeader_1x03_P2.54mm_D1.08mm` (taladro PTH `1.08 mm`, pad `1.75 mm`, modelos 3D estándar KiCad `PinHeader_1x06/1x03_P2.54mm_Vertical.step`) y re-enrutadas pistas desplazadas (`/UART_TX`, `/ESP_EN`). | **PASS** |

*(Nota DFM: `U2` mantiene la huella estándar `RF_Module:ESP32-S3-WROOM-1` con sus 12 vías térmicas de `0.20 mm` en pad 41; verificar tolerancia/tarifa con el fabricante si se fabrica en 2 capas estándar).*

### Resultados de Verificación Automática y Visual

1. **ERC + Auditoría de esquemático (`kicad_edit {audit: {erc: true}}`):** **AUDIT CLEAN** — `0` errores ERC, `0` advertencias ERC, `0` solapamientos de texto/símbolos.
2. **DRC + Paridad esquemática (`kicad-cli pcb drc --severity-all --schematic-parity`):** **`0` errores**, **`0` ítems sin conectar**, **`0` discrepancias de paridad esquemática** (solo 105 advertencias preexistentes de `line_width` en serigrafía).
3. **Exportación STEP (`kicad-cli pcb export step --subst-models`):** **`0` modelos 3D faltantes** (`27/27` componentes exportados, `2.95 MB`).
4. **Inspección visual 3D (`top`, `bottom`, `iso`):**
   - `D2`: banda plateada de cátodo alineada al Pad 1 (`VIN_PROT`, lado derecho).
   - `D3` y `D4`: barra de cátodo en serigrafía alineada al lado de señal (`/ESC_SIG`, `/SERVO_SIG`) y Pad 2 (`A`) junto a la vía `GND`.
   - `F2`: cuerpo 3D 1812 presente y centrado sobre los pads de `1.50 × 3.45 mm` con pistas `BEC` de `1.5 mm` limpias.
   - `C4` y `C9`: polaridad (`+` / base biselada en `+3V3` y `BEC6V`, franja negra en `GND`) verificada.
   - `J2`, `J3`, `J4`: pines cuadrados holgados dentro de los taladros PTH de `1.08 mm`, sin colisiones ni voladizos.
