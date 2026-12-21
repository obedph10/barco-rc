# Auditoría de Huellas, Pinout/Polaridad y Modelos 3D — `shore_base`

- **Placa auditada:** `boards/shore_base/shore_base.kicad_pcb` (`68.0 × 45.0 mm`, `Edge.Cuts` `X=[100, 168]`, `Y=[100, 145]`)
- **Esquemático auditado:** `boards/shore_base/shore_base.kicad_sch`
- **Alcance:** Auditoría de solo lectura de los **40 componentes** (**22 MPNs únicos**), contrastando cada huella colocada (pads, barrenos/slots PTH/NPTH, paso, span, rotación y orientación respecto al borde de placa) y su netlist contra las hojas de datos / especificaciones de catálogo del fabricante y las librerías de huellas de referencia del fab.
- **Verificación 3D:** Exportación STEP con `kicad-cli pcb export step --subst-models` e inspección visual de renders 3D (`top`, `bottom`, `iso`, `front`, `back`, `left`, `right`).

---

## 1. Resumen Ejecutivo

| Severidad | Cantidad | Componentes afectados | Impacto |
| :--- | :---: | :--- | :--- |
| **FAIL (Crítico — Bloquea fabricación/operación)** | **3** | `D1`, `J3`, `SW1` | Cortocircuito directo en `+5V` (`D1`), conector THT sobre pads SMD (`J3`), switch 4P sobre huella 2P (`SW1`) |
| **FAIL (Modelo 3D faltante)** | **1** | `J1` | Modelo STEP inexistente en la exportación 3D/MCAD |
| **WARN (Advertencia / DFM / Stock / Símbolo)** | **4** | `U2`, `C10`, `C1/C3/C4/C6/C9`, `D3` | Vías térmicas de `0.20 mm` (`U2`), símbolo no polarizado (`C10`), MPN sin stock en catálogo del fab (`GRM31CR61C106KA88L`), `Vf` justa en `3.3 V` (`D3`) y MPNs genéricos ambiguos (`U1`, `D2`) |
| **PASS** | **14 MPNs** | `U1`, `U3`, `D2`, `D4`, `D5`, `J2`, `J4`, `F1`, `C2/C5/C7/C11–C13`, `C8`, `R1–R13` | Huella, pinout, polaridad y modelo 3D conformes |

### Hallazgos Críticos (Acción obligatoria antes de fabricar)
1. **`D1` (`SMAJ5.0A`, TVS unidireccional) — POLARIDAD INVERTIDA (CORTOCIRCUITO EN `+5V`):**
   - El esquemático usa el símbolo bidireccional `Device:D_TVS` (`A1`/`A2`), pero el MPN `SMAJ5.0A` es un diodo TVS **unidireccional** (la versión bidireccional sería `SMAJ5.0CA`).
   - En la huella `Diode_SMD:D_SMA`, el **Pad 1** es el **Cátodo (`K`)** (marcado con barra en serigrafía y banda plateada en el modelo 3D) y está conectado a **`GND`**. El **Pad 2** es el **Ánodo (`A`)** y está conectado a **`+5V`**.
   - **Consecuencia:** Al energizar, `D1` conduce en directa a ~0.7 V, poniendo en cortocircuito el riel `+5V` y disparando inmediatamente el polyfuse `F1` (o dañando `D1`).
   - **Corrección:** Cambiar a símbolo unidireccional (`Device:D_TVS_ALT` / `Device:D_Zener`) conectando Cátodo (Pad 1) a `+5V` y Ánodo (Pad 2) a `GND` (rotando `D1` 180° a `270°`), o sustituir el MPN por `SMAJ5.0CA` (bidireccional).

2. **`J3` (`AF 90 WJDG`, USB-A Host) — HUELLA SMD INCOMPATIBLE CON CONECTOR THT:**
   - El MPN `AF 90 WJDG` (SHOU HAN) es un receptáculo USB-A **Through-Hole (THT)** de 4 pines (`Ø0.92 mm` en los 4 pines de señal, ubicados `2.71 mm` detrás de los 2 postes de blindaje `Ø2.30 mm`).
   - La huella colocada `Connector_USB:USB_A_TE_292303-7_Horizontal` tiene **pads SMD en `F.Cu` (sin barrenos)** para los pines 1–4, ubicados `3.68 mm` detrás de los postes de blindaje (**desfase de `0.97 mm` en Y**, muy superior al umbral de `0.15 mm`).
   - **Consecuencia:** Físicamente imposible de ensamblar.
   - **Corrección:** Cambiar la huella a una huella THT USB-A que coincida exactamente con `AF 90 WJDG` (barrenos `Ø0.92 mm`, offset Y = `2.71 mm`, postes `Ø2.30 mm` a `±6.57 mm`), o sustituir el MPN por un receptáculo USB-A con pines de señal SMD compatible con `TE 292303-7`.

3. **`SW1` (`KH-6X6X5H-STM`, botón ARM) — HUELLA DE 2 PINES INCOMPATIBLE CON SWITCH DE 4 PINES + SERIGRAFÍA `REF**`:**
   - El MPN `KH-6X6X5H-STM` (Shenzhen Kinghelm Elec) es un pulsador táctil SMD **4 pines** (`6.0 × 6.0 × 5.0 mm`, pads `2.3 × 1.5 mm` en `X = ±4.55 mm`, `Y = ±2.25 mm`, paso `4.50 mm`, span `9.10 mm`).
   - La huella colocada `Button_Switch_SMD:SW_Push_1TS009xxxx-xxxx-xxxx_6x6x5mm` solo tiene **2 pads** (`2.0 × 2.0 mm` en `X = ±3.00 mm`, `Y = 0.00 mm`, span `6.00 mm`).
   - **Desviaciones:** Faltan 2 pads, error de span en X de **`3.10 mm`**, paso en Y inexistente (`4.50 mm` vs `0 mm`). Además, la huella deja texto literal **`REF**`** visible en `F.SilkS`.
   - **Consecuencia:** Imposible de soldar.
   - **Corrección:** Reemplazar por una huella SMD 4P `6×6 mm` (`span 9.1 mm`, paso `4.5 mm`) y usar un símbolo 4P (`Switch:SW_Push_Dual` / 4-pin) verificando en la hoja de datos qué pares están internamente puenteados (típicamente 1–2 y 3–4) para conectar `ARM_BTN_N` y `GND` entre pares opuestos y evitar un corto permanente.

4. **`J1` (`TYPE-C-31-M-12`) — MODELO 3D FALTANTE:**
   - `kicad-cli` reportó error de archivo no encontrado para `${KICAD10_3DMODEL_DIR}/Connector_USB.3dshapes/USB_C_Receptacle_HRO_TYPE-C-31-M-12.step`. En los renders 3D aparecen únicamente los pads desnudos.
   - **Corrección:** Asociar un archivo `.step` válido para `TYPE-C-31-M-12` (por ejemplo, desde el repositorio del fab o librería local) para verificación mecánica y carcasa.

---

## 2. Tabla Maestra de Auditoría (Todos los Componentes)

| Ref | Cant. | MPN | Huella colocada | Pinout / Polaridad | Geometría / Barrenos | Modelo 3D | Estado | Notas clave |
| :--- | :---: | :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **`J1`** | 1 | `TYPE-C-31-M-12` | `Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12` | PASS | PASS* | **FAIL** | **FAIL (3D)** | Pinout 16P y orientación hacia borde `Y=145` correctos; slots PTH `0.6×1.7` / `0.6×1.2 mm` y NPTH `Ø0.65 mm` conformes a hoja de datos HRO (vs `0.8 mm` en librería del fab). Falta archivo `.step`. |
| **`J3`** | 1 | `AF 90 WJDG` | `Connector_USB:USB_A_TE_292303-7_Horizontal` | PASS | **FAIL** | WARN | **FAIL** | Orientación correcta hacia borde `Y=100`, pero MPN es **THT** (`Ø0.92 mm`, `ΔY=2.71 mm`) y la huella tiene pads **SMD sin barrenos** (`ΔY=3.68 mm`, error `0.97 mm`). |
| **`U1`** | 1 | `AMS1117-3.3` | `Package_TO_SOT_SMD:SOT-223-3_TabPin2` | PASS | PASS | PASS | **PASS** | `1:GND, 2/Tab:+3V3, 3:+5V`; paso `2.30 mm`, span externo `8.30 mm` (vs `8.36 mm`). Especificar fabricante exacto en BOM. |
| **`U2`** | 1 | `ESP32-S3-WROOM-1-N8` | `RF_Module:ESP32-S3-WROOM-1` | PASS | **WARN** | PASS | **WARN** | 41 pines exactos (`13:IO19/D-`, `14:IO20/D+`), paso `1.27 mm`, pad térmico `41` (`3.9×3.9 mm`) descentrado correcto, antena en borde `Y=100` con recorte GND en `B.Cu`. **DFM:** 12 vías térmicas en pad 41 tienen barreno `0.20 mm` (puede exceder límite estándar de `0.30 mm` en PCB 2 capas económico). |
| **`U3`** | 1 | `TPS2051CDBVR` | `Package_TO_SOT_SMD:SOT-23-5` | PASS | PASS | PASS | **PASS** | `1:OUT(VBUS_HOST), 2:GND, 3:FLT#(USB_VBUS_FLT_N c/pull-up R6), 4:EN(USB_VBUS_EN activo-ALTO c/pull-down R5), 5:IN(+5V)`. Paso `0.95 mm` exacto. |
| **`D2`** | 1 | `USBLC6-2SC6` | `Package_TO_SOT_SMD:SOT-23-6` | PASS | PASS | PASS | **PASS** | `1/6:I/O1(/USB_D+), 2:GND, 3/4:I/O2(/USB_D-), 5:VBUS(VBUS_HOST)`. Paso `0.95 mm`, span `2.275 mm` vs `2.298 mm` (`Δ=0.023 mm`). Especificar fabricante exacto en BOM. |
| **`D1`** | 1 | `SMAJ5.0A` | `Diode_SMD:D_SMA` | **FAIL** | PASS | PASS* | **FAIL** | **Polaridad invertida:** `SMAJ5.0A` es unidireccional; Pad 1 (`K`, banda plateada) está en `GND` y Pad 2 (`A`) en `+5V` → corto directo. Símbolo `Device:D_TVS` es bidireccional. |
| **`SW1`** | 1 | `KH-6X6X5H-STM` | `Button_Switch_SMD:SW_Push_1TS009xxxx-xxxx-xxxx_6x6x5mm` | **FAIL** | **FAIL** | **FAIL** | **FAIL** | MPN es **SMD 4P** (`9.10×4.50 mm`), huella colocada es **2P** (`6.00 mm`, error `3.10 mm` en X y faltan 2 pads). Además presenta texto literal `REF**` en serigrafía. |
| **`C10`** | 1 | `RVT100UF16V67RV0016` | `Capacitor_SMD:CP_Elec_6.3x5.4` | PASS* | PASS | PASS | **WARN** | Polaridad correcta (`Pad 1/+` en `VBUS_HOST`, `Pad 2/-` en `GND`; banda negra 3D en `GND`). Carcasa `Ø6.3×5.4 mm` coincide. **Warn:** usa símbolo no polarizado `Device:C_Small` en esquemático. |
| **`D3`** | 1 | `XL-1608UGC-04` | `LED_SMD:LED_0603_1608Metric` | PASS | PASS | PASS | **WARN** | Polaridad correcta (`1:K→GND`, `2:A→R11`). Paso `1.575 mm` (`Δ=0.02 mm`). **Nota eléctrica:** `Vf=3.3V @ 20mA` en riel `+3V3` con `1kΩ` dará brillo muy bajo. |
| **`D4`** | 1 | `NCD0603Y2` | `LED_SMD:LED_0603_1608Metric` | PASS | PASS | PASS | **PASS** | Polaridad correcta (`1:K→GND`, `2:A→R12`), 0603 (`1.575 mm` vs `1.50 mm`, `Δ=0.075 mm`). |
| **`D5`** | 1 | `KT-0603R` | `LED_SMD:LED_0603_1608Metric` | PASS | PASS | PASS | **PASS** | Polaridad correcta (`1:K→GND`, `2:A→R13`), 0603 (`Δ=0.075 mm`). Verificar rotación PnP en el fab (en la librería de referencia del fab `KT-0603R` numera `1=A, 2=K`, aunque el montaje se alinea por marca física de cátodo). |
| **`J2`** | 1 | `M20-9990646` | `Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical` | PASS | PASS | PASS | **PASS** | 1×6, paso `2.54 mm`, barrenos `Ø1.00 mm` (válido para pines cuadrados `0.64 mm`, diagonal `0.905 mm`). Pin 1 (`+3V3`) con pad cuadrado. |
| **`J4`** | 1 | `M20-9990246` | `Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical` | PASS | PASS | PASS | **PASS** | 1×2, paso `2.54 mm`, barrenos `Ø1.00 mm`. `1:ESTOP_SW_N` (pad cuadrado), `2:GND`. |
| **`F1`** | 1 | `BSMD1206-150-16V` | `Fuse:Fuse_1206_3216Metric` | PASS | PASS | PASS | **PASS** | No polarizado (`1:/VBUS_RAW`, `2:+5V`). Span `2.80 mm` vs `2.89 mm` (`Δ=0.09 mm`), pads `1.25×1.75 mm` vs `1.19×1.73 mm`. |
| **`C1, C3, C4, C6, C9`** | 5 | `GRM31CR61C106KA88L` | `Capacitor_SMD:C_1206_3216Metric` | PASS | PASS | PASS | **WARN** | 1206 estándar (`span 2.95 mm`, pads `1.15×1.80 mm`). **Stock:** MPN no disponible en el snapshot actual de stock del fab (stock < 10 o agotado); verificar reemplazo en stock antes de ordenar. |
| **`C2, C5, C7, C11–C13`** | 6 | `CC0603KRX7R7BB104` | `Capacitor_SMD:C_0603_1608Metric` | PASS | PASS | PASS | **PASS** | 0603 estándar (`span 1.55 mm`, pads `0.90×0.95 mm`). |
| **`C8`** | 1 | `GRM188R61A105KA61D` | `Capacitor_SMD:C_0603_1608Metric` | PASS | PASS | PASS | **PASS** | 0603 estándar (`1uF 10V X5R`). |
| **`R1, R2`** | 2 | `0603WAF5101T5E` | `Resistor_SMD:R_0603_1608Metric` | PASS | PASS | PASS | **PASS** | 0603 estándar (`5.1kΩ 1%`), `span 1.65 mm` vs `1.506 mm` (`Δ=0.144 mm`), pads `0.80×0.95 mm`. |
| **`R3–R6, R9, R10`** | 6 | `RC0603FR-0710KL` | `Resistor_SMD:R_0603_1608Metric` | PASS | PASS | PASS | **PASS** | 0603 estándar (`10kΩ 1%`). |
| **`R7, R8`** | 2 | `0603WAF220JT5E` | `Resistor_SMD:R_0603_1608Metric` | PASS | PASS | PASS | **PASS** | 0603 estándar (`22Ω 1%`, serie USB D+/D-). |
| **`R11–R13`** | 3 | `0603WAF1001T5E` | `Resistor_SMD:R_0603_1608Metric` | PASS | PASS | PASS | **PASS** | 0603 estándar (`1kΩ 1%`). |

---

## 3. Detalle Técnico de Verificaciones Críticas

### 3.1 `J1` — USB-C (`TYPE-C-31-M-12`, Korean Hroparts Elec)
- **Ubicación y orientación:** `at (112.0, 141.5)`, `rot = 0°`. Borde inferior de placa en `Y = 145.0`. Los pads de señal están hacia el interior (`Y = 137.455`) y la boca del conector mira hacia afuera (`Y = 145.0`).
- **Comparación de pads (coordenadas locales respecto a `X = 112.0`):**
  - `A1/B12` (`GND`): `-3.25 mm` vs `-3.20 mm` (`Δ = 0.05 mm`).
  - `A4/B9` (`VBUS_RAW`): `-2.45 mm` vs `-2.40 mm` (`Δ = 0.05 mm`).
  - `B8` (`SBU2`, NC): `-1.75 mm` (`Δ = 0.00 mm`).
  - `A5` (`USB_CC1` → `R1` 5.1k a GND): `-1.25 mm` (`Δ = 0.00 mm`).
  - `B7/A6/A7/B6/A8` (NC): `-0.75, -0.25, +0.25, +0.75, +1.25 mm` (paso `0.50 mm` exacto).
  - `B5` (`USB_CC2` → `R2` 5.1k a GND): `+1.75 mm` (`Δ = 0.00 mm`).
  - `A9/B4` (`VBUS_RAW`): `+2.45 mm` vs `+2.40 mm` (`Δ = 0.05 mm`).
  - `A12/B1` (`GND`): `+3.25 mm` vs `+3.20 mm` (`Δ = 0.05 mm`).
- **Blindaje (PTH slots) y pines guía (NPTH):**
  - Slots traseros: `X = ±4.32 mm`, `Y = 138.37` (`pad 1.0×2.1 mm`, slot `0.6×1.7 mm`).
  - Slots delanteros: `X = ±4.32 mm`, `Y = 142.55` (`ΔY = 4.18 mm` exacto; `pad 1.0×1.6 mm`, slot `0.6×1.2 mm`).
  - Agujeros NPTH de alineación: `X = ±2.89 mm`, `Y = 138.90`, `Ø0.65 mm`. Coinciden con la hoja de datos de HRO (la huella de referencia del fab usa slots más holgados de `0.8 mm` de ancho y NPTH `Ø0.60 mm`).

### 3.2 `J3` — USB-A Host (`AF 90 WJDG`, SHOU HAN)
- **Ubicación y orientación:** `at (112.0, 107.5)`, `rot = 180°`. Borde superior de placa en `Y = 100.0`. La boca del receptáculo mira hacia afuera (`Y = 100.0`).
- **Pinout eléctrico:** `1: VBUS_HOST (X=115.5)`, `2: /USB_D- (X=113.0)`, `3: /USB_D+ (X=111.0)`, `4: GND (X=108.5)`, pasos `2.5 / 2.0 / 2.5 mm` — **orden correcto** mirando la boca con la lengüeta arriba.
- **Discrepancia mecánica crítica:**
  - `AF 90 WJDG` requiere **4 barrenos PTH `Ø0.92 mm`** (`pad 1.52 mm`) a `2.71 mm` detrás de los postes de blindaje (`X = ±6.57 mm`, `Ø2.30 mm`).
  - La huella colocada `USB_A_TE_292303-7_Horizontal` coloca **4 pads SMD `1.25×3.0 mm` en `F.Cu` sin barrenos** a `3.68 mm` detrás de los postes (`ΔY = +0.97 mm`).

### 3.3 `U3` — Switch de Potencia USB (`TPS2051CDBVR`, Texas Instruments, SOT-23-5)
- Verificado contra hoja de datos de TI (`TPS2051C`, variante **Active-High `EN`**; a diferencia de `TPS2041C` que es Active-Low `EN#`):
  - Pin 1 (`OUT`) → `VBUS_HOST` (`C10`, `C11`, `D2.5`, `J3.1`).
  - Pin 2 (`GND`) → `GND`.
  - Pin 3 (`FLT#` / `OC#`, open-drain activo-bajo) → `USB_VBUS_FLT_N` → `U2.5 (IO5)` + pull-up `R6 (10k)` a `+3V3`.
  - Pin 4 (`EN`, activo-alto) → `USB_VBUS_EN` → `U2.4 (IO4)` + pull-down `R5 (10k)` a `GND` (garantiza salida apagada en reset).
  - Pin 5 (`IN`) → `+5V` (`C9` 10uF entrada).
- Paso `0.95 mm` exacto; orientación y marca de pin 1 confirmadas en 3D.

### 3.4 `D2` — Protección ESD USB (`USBLC6-2SC6`, STMicroelectronics, SOT-23-6)
- Pinout verificado (`rot = 180°`):
  - Pines `1` y `6` (`I/O1`) → `/USB_D+`.
  - Pin `2` (`GND`) → `GND`.
  - Pines `3` y `4` (`I/O2`) → `/USB_D-`.
  - Pin `5` (`VBUS`) → `VBUS_HOST`.
- Enrutado *flow-through* correcto, paso `0.95 mm`, span `2.275 mm` (`Δ = 0.023 mm`).

### 3.5 `D1` — Diodo TVS (`SMAJ5.0A`, DO-214AC / SMA)
- `SMAJ5.0A` es **unidireccional** (`Vrwm = 5.0 V`).
- En `shore_base.kicad_pcb`:
  - `D1.1` (`at 104.5, 131.5`, Cátodo con banda en serigrafía y 3D) → **`GND`**.
  - `D1.2` (`at 104.5, 127.5`, Ánodo) → **`+5V`**.
- **Fallo crítico:** Diodo polarizado en directa sobre `+5V`.

### 3.6 `SW1` — Pulsador ARM (`KH-6X6X5H-STM`, Kinghelm, SMD-4P 6×6×5 mm)
- Requerido por MPN: 4 pads `2.3 × 1.5 mm` en `(±4.55, ±2.25) mm` (`span X = 9.10 mm`, `paso Y = 4.50 mm`).
- Colocado: 2 pads `2.0 × 2.0 mm` en `(±3.00, 0.00) mm` (`span X = 6.00 mm`).
- Además, texto literal `REF**` en `F.SilkS` encima del switch.

---

## 4. Auditoría de Modelos 3D y Exportación STEP

### 4.1 Resultado de `kicad-cli pcb export step --subst-models`
```text
Could not add 3D model for J1.
File not found: ${KICAD10_3DMODEL_DIR}/Connector_USB.3dshapes/USB_C_Receptacle_HRO_TYPE-C-31-M-12.step
```
- **39 de 40** componentes exportaron su modelo 3D sin advertencias.
- **1 componente (`J1`)** falló por archivo STEP inexistente.

### 4.2 Inspección Visual de Renders 3D (`top`, `bottom`, `iso`, `front`, `back`, `left`, `right`)
- **`J1` (USB-C):** Sin cuerpo 3D (solo pads y slots visibles).
- **`J3` (USB-A):** Modelo `USB_A_TE_292303-7_Horizontal.step` presente, rasante al PCB y mirando hacia afuera en el borde superior (`Y = 100`), pero corresponde a un conector SMD que no coincide con el MPN THT `AF 90 WJDG`.
- **`D1` (TVS SMA):** Modelo `D_SMA.step` rasante y alineado, **confirmando visualmente la polaridad invertida** (banda plateada de cátodo sobre el pad inferior conectado a vía `GND`).
- **`SW1` (ARM_BTN):** Modelo 2P `SW_Push_1TS009...step` rasante, no corresponde al MPN 4P `KH-6X6X5H-STM`; texto **`REF**`** visible en `F.SilkS`.
- **`C10` (100uF 16V):** Modelo `CP_Elec_6.3x5.4.step` rasante; media luna negra (cátodo) en pad superior (`GND`) y marca `+` en serigrafía en pad inferior (`VBUS_HOST`) — correcto.
- **`U2` (ESP32-S3-WROOM-1):** Modelo rasante, pin 1 arriba-izquierda, antena PCB al borde superior (`Y = 100`) con recorte de plano de masa en `B.Cu` verificado en vista `bottom`.
- **`U1`, `U3`, `D2`, `D3–D5`, `J2`, `J4`, `F1`, `C1–C9`, `C11–C13`, `R1–R13`:** Todos los modelos 3D están presentes, correctamente rotados, sin componentes flotantes ni hundidos y sin colisiones mecánicas.

---

## 5. Verificación Post-Corrección

Todas las fallas críticas (`FAIL`) y advertencias accionables (`WARN`) de la auditoría anterior fueron corregidas en `boards/shore_base/shore_base.kicad_sch` y `boards/shore_base/shore_base.kicad_pcb`, registrando la librería local `shore_base_local` (`boards/shore_base/fp-lib-table`, `boards/shore_base/shore_base_local.pretty/`) y modelos 3D en `boards/shore_base/3dmodels/`.

### 5.1 Resumen de Correcciones Aplicadas

| Ref | Hallazgo original | Corrección aplicada | Estado final |
| :--- | :--- | :--- | :---: |
| **`D1`** (`SMAJ5.0A`) | Polaridad invertida (corto directo en `+5V`); símbolo bidireccional `Device:D_TVS` | Reemplazado por símbolo unidireccional `Device:D_Zener` (`rot=270°`) con **Pad 1 (`K`, cátodo)** en **`+5V`** y **Pad 2 (`A`, ánodo)** en **`GND`**. Rotado en PCB a `270°` y verificado en render 3D (banda plateada en `+5V`). | **PASS** |
| **`J3`** (`AF 90 WJDG`) | Huella SMD incompatible con conector THT (`ΔY=0.97 mm`, sin barrenos) | Creada huella local THT `shore_base_local:USB_A_THT_AF90WJDG` (`4×Ø0.92 mm` PTH con pads `1.52 mm` a `2.71 mm` detrás de `2×Ø2.30 mm` postes `SH` en `±6.57 mm`, pasos `2.5/2.0/2.5 mm`, modelo `3dmodels/USB_A_THT_AF90WJDG.step`). Boca alineada al borde superior (`Y=100.0`), `/USB_D+` y `/USB_D-` re-enrutados en paralelo en `F.Cu` (`0` vías). | **PASS** |
| **`SW1`** (`KH-6X6X5H-STM`) | Huella 2P (`6.0 mm`) incompatible con switch SMD 4P (`9.1×4.5 mm`) + serigrafía `REF**` | Creada huella local `shore_base_local:SW_SMD_4P_KH-6X6X5H-STM` (`4` pads `2.3×1.5 mm` en `±4.55, ±2.25 mm`, serigrafía limpia sin `REF**`, modelo `3dmodels/SW_SMD_4P_KH-6X6X5H-STM.step`). Actualizado símbolo a `Switch:SW_Push_Dual` con pares puenteados internamente `(1,3)→ARM_BTN_N` y `(2,4)→GND` según hoja de datos Kinghelm (sin corto posible). Re-enrutado en `F.Cu` (`0` vías). | **PASS** |
| **`J1`** (`TYPE-C-31-M-12`) | Modelo 3D STEP faltante | Creada huella local `shore_base_local:USB_C_Receptacle_TYPE-C-31-M-12` apuntando a `3dmodels/USB_C_TYPE-C-31-M-12.step` (geometría exacta 16P, boca hacia `Y=145.0`). | **PASS** |
| **`C1, C3, C4, C6, C9`** | MPN `GRM31CR61C106KA88L` sin stock en catálogo del fab | Actualizados a **`CL31A106KBHNNNE`** (`10uF 50V`, 1206, Basic en stock, `>3.3M` uds, consistente con `power_ctrl`). | **PASS** |
| **`C10`** (`RVT100UF16V67RV0016`) | Símbolo no polarizado `Device:C_Small` | Actualizado a símbolo polarizado **`Device:C_Polarized_Small`** (`Pad 1/+ → VBUS_HOST`, `Pad 2/- → GND`). | **PASS** |
| **`D3` / `R11`** | `XL-1608UGC-04` (`Vf=3.3 V`) muy justa en riel `+3V3` | Actualizado `D3` a **`19-217/G7C-AN1P2/6T`** (Everlight 0603 Yellow-Green, `Vf=2.0 V`, `>1.5M` uds en stock) y `R11` a **`470R`** (`0603WAF4700T5E`, Basic, `~2.8 mA`). | **PASS** |

### 5.2 Resultados de Verificación Automática y Visual

- **ERC + Auditoría de Esquemático (`kicad_edit {audit: {erc: true}}`):** **AUDIT CLEAN — 0 errores, 0 advertencias** (`0` colisiones de texto/cables, `40` componentes).
- **DRC + Paridad Esquemático (`kicad-cli pcb drc --severity-all --schematic-parity`):** **0 errores, 0 ítems sin conectar, 0 problemas de paridad esquemático-PCB** (solo `6` advertencias informativas `silk_edge_clearance` en conectores de borde `J1`/`J3`).
- **Exportación STEP 3D (`kicad-cli pcb export step --subst-models`):** **0 advertencias de modelos faltantes** (`40/40` componentes exportados, `5.93 MB`).
- **Inspección Visual 3D (`top`, `bottom`, `iso`):** Confirmados visualmente: banda plateada de cátodo de `D1` en el lado `+5V`; los `4` pines de señal y `2` postes de blindaje THT de `J3` centrados en sus barrenos pasantes con boca hacia `Y=100.0`; `4` patas gull-wing de `SW1` centradas en sus pads SMD sin `REF**`; cuerpo metálico 3D de `J1` presente y mirando hacia `Y=145.0`; cero colisiones mecánicas.

