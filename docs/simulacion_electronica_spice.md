# Informe de Simulación Electrónica SPICE (`power_ctrl` y `shore_base`)

**Fecha:** 2026-12-20  
**Herramienta:** KiCad 10.99.0 Simulator (`ngspice`) vía Backplane `kicad_sim` (`save: false`; esquemáticos de producción sin modificar)  
**Esquemáticos evaluados:**
- [`boards/power_ctrl/power_ctrl.kicad_sch`](../boards/power_ctrl/power_ctrl.kicad_sch)
- [`boards/shore_base/shore_base.kicad_sch`](../boards/shore_base/shore_base.kicad_sch)

---

## 1. Resumen Ejecutivo

| Placa | Subcircuito / Ensayo | Métrica Clave Medida (SPICE) | Criterio de Ingeniería | Veredicto |
| :--- | :--- | :--- | :--- | :---: |
| `power_ctrl` | Divisor `VBAT_SENSE` (`R5/R6/C8`) DC | `2.046 V` @ 6.4 V · `2.366 V` @ 7.4 V · `2.686 V` @ 8.4 V (relación `0.3197 V/V`) | `< 3.1 V` (ADC ESP32-S3 11 dB) y `< 3.3 V` | **PASS** |
| `power_ctrl` | Filtro RC `VBAT_SENSE` (`R5∥R6`, `C8`) | `f_c = 497.72 Hz`, `τ = 320.2 µs`, `t_settle(2%) = 1.251 ms` | Rechazo PWM > 10 kHz (`-35.97 dB` total) | **PASS** |
| `power_ctrl` | Filtro RC entrada `VIN_PROT` (`C1/C2/C3`, `2 Ω`) | `f_c = 3.959 kHz`, `-28.05 dB` @ 100 kHz, `t_settle(2%) = 157.7 µs` | Filtrado HF entrada DC-DC `U1` | **PASS** |
| `power_ctrl` | Retardo RC `ESP_EN` (`R1=10k`, `C7=1uF`) | `t(2.475 V) = 13.868 ms`, `τ = 10.005 ms`, `t_r(10–90%) = 21.74 ms` | `≥ 50 µs` tras `VDD` (Espressif ESP32-S3) | **PASS** |
| `power_ctrl` | Droop `BEC6V` (`C9=470uF`, pulso `1.8 A`) | `V_min = 5.550 V` (`R_BEC=0.25 Ω`), `5.100 V` (`0.50 Ω`); hold-up `100 µs`: `5.619 V` | `V_min ≥ 4.8 V` (brownout típico servo 6 V) | **PASS** |
| `shore_base` | Retardo RC `ESP_EN` (`R3=10k`, `C8=1uF`) | `t(2.475 V) = 13.868 ms`, `τ = 10.005 ms`, `t_r(10–90%) = 21.74 ms` | `≥ 50 µs` tras `VDD` (Espressif ESP32-S3) | **PASS** |
| `shore_base` | Antirrebote `ARM_BTN_N` / `ESTOP_SW_N` (`10k/100n`) | `τ = 1.005 ms`, `t(2.475 V) = 1.391 ms` | Filtrado hardware de rebotes mecánicos | **PASS** |
| `shore_base` | Droop `VBUS_HOST` (`C10=100uF∥C11`, pulso `500 mA`) | `V_min = 4.875 V` (`R_PATH=0.25 Ω`), `4.750 V` (`0.50 Ω`); hold-up `100 µs`: `4.503 V` | `≥ 4.75 V` USB 2.0 en ruta nominal (`≤ 0.50 Ω`) | **PASS** |

---

## 2. Metodología e Inventario de Modelos SPICE

Siguiendo la política estricta de simulación (`kicad-sim`), **no se sustituyó ningún semiconductor, regulador ni diodo por modelos genéricos**. Los bloques pasivos (`R`, `C`) se simularon nativamente desde los netlists de KiCad aplicando estímulos temporales y AC limpios mediante directivas SPICE en corridas no destructivas (`save: false`), dejando ambos `.kicad_sch` de producción intactos.

### 2.1 `power_ctrl.kicad_sch` (27 símbolos totales)
- **Simulados nativamente (15 pasivos):** `C1–C9`, `R1–R6`. *(Nota técnica: en `R5`/`R6` con texto `"100k 1%"` / `"47k 1%"` y capacitores con tensión nominal en el campo `Value`, se pasaron valores numéricos puros vía `set` durante la corrida para que `ngspice` no interpretara el sufijo de tolerancia como nombre de modelo.)*
- **Excluidos limpiamente (12 componentes sin modelo SPICE de fabricante importado):**
  - Conectores: `J1` (`VBAT_2S_AUX`), `J2` (`DEBUG_UART_BOOT`), `J3` (`ESC_BEC_PWM`), `J4` (`SERVO_RUDDER`).
  - Módulos/ICs activos: `U1` (`TSR 1-2433`), `U2` (`ESP32-S3-WROOM-1-N8`).
  - Protecciones/diodos: `D1` (`SS14`), `D2` (`SMAJ12A`), `D3`/`D4` (`PESD5V0S1UL`), `F1` (`0ZCJ0010FF2E`, 100 mA), `F2` (`BSMD1812-200-30V`, 2 A).

### 2.2 `shore_base.kicad_sch` (40 símbolos totales)
- **Simulados nativamente (26 pasivos):** `C1–C13`, `R1–R13`.
- **Excluidos limpiamente (14 componentes):**
  - Conectores/interruptor: `J1` (`USB_C_PWR_5V`), `J2` (`DEBUG_UART_BOOT`), `J3` (`USB_A_HOST`), `J4` (`ESTOP_EXT`), `SW1` (`ARM_BTN`).
  - ICs/módulos activos: `U1` (`AMS1117-3.3`), `U2` (`ESP32-S3-WROOM-1-N8`), `U3` (`TPS2051CDBV`).
  - Protecciones/LEDs: `D1` (`SMAJ5.0A`), `D2` (`USBLC6-2SC6`), `D3–D5` (LEDs), `F1` (`BSMD1206-150-16V`, 1.5 A).

---

## 3. Resultados Detallados — `power_ctrl.kicad_sch`

### 3.1 Divisor de Batería y Filtro Anti-Aliasing `VBAT_SENSE` (`R5 = 100 kΩ`, `R6 = 47 kΩ`, `C8 = 10 nF`)

#### Barrido DC en `VIN_PROT` (batería LiPo 2S: descargada / nominal / llena)

| `V(VIN_PROT)` [V] | `V(VBAT_SENSE)` Medido [V] | Relación `V_ADC / V_IN` | Corriente `I(R5)` [µA] | Margen bajo 3.1 V (ADC) |
| :---: | :---: | :---: | :---: | :---: |
| `6.400` | `2.04626` | `0.319728` | `43.54` | `+1.054 V` |
| `7.400` | `2.36599` | `0.319728` | `50.34` | `+0.734 V` |
| `8.400` | `2.68571` | `0.319727` | `57.14` | `+0.414 V` |

> **Nota sobre `D1` (`SS14`):** Como `VBAT_SENSE` muestrea `VIN_PROT` aguas abajo del diodo Schottky `D1`, la tensión medida en operación real será `~0.35–0.45 V` menor respecto a `VBAT` en bornes de batería (correspondiente a `V_F` de `SS14`). El firmware debe sumar ese offset calibrado al reconstruir `VBAT`.

#### Respuesta en Frecuencia (`.ac dec 50 1 1meg`) y Escalón (`0 → 7.4 V`, `.tran 2u 4m uic`)
- **Ganancia DC:** `0.319727 V/V` (`-9.904 dB`).
- **Frecuencia de corte (`-3 dB` respecto a DC):** **`f_c = 497.72 Hz`** (teórico `1 / (2π · 31.973 kΩ · 10 nF) = 497.77 Hz`).
- **Atenuación absoluta (`V(VBAT_SENSE)/V(VIN_PROT)`):** `-16.93 dB` @ `1 kHz` · `-35.97 dB` @ `10 kHz` · `-55.96 dB` @ `100 kHz`.
- **Respuesta al escalón `0 → 7.4 V`:**
  - Constante de tiempo `τ` (cruce `63.2% = 1.4956 V`): **`320.23 µs`** (teórico `319.73 µs`).
  - Tiempo de subida `10–90%`: **`702.50 µs`**.
  - Tiempo de establecimiento (`±2%`): **`1.2512 ms`** (`V_final = 2.36598 V`).

**Veredicto:** **PASS.** Margen ADC amplio a 8.4 V, consumo estático despreciable (~50 µA) y excelente rechazo de ruido PWM/conmutación.

---

### 3.2 Filtrado RC de Entrada `VIN_PROT` (`C1 = 10 µF ∥ C3 = 10 µF ∥ C2 = 100 nF = 20.1 µF`)

Modelado con una impedancia serie aguas arriba `R_SRC = 2.0 Ω` (aproximación de la resistencia en frío de `F1` `0ZCJ0010FF2E` + resistencia dinámica de `D1` `SS14`):
- **Frecuencia de corte (`-3 dB`):** **`f_c = 3.9587 kHz`**.
- **Atenuación de rizado:** `-8.68 dB` @ `10 kHz` · **`-28.05 dB` @ `100 kHz`** · **`-48.05 dB` @ `1 MHz`**.
- **Escalón `0 → 7.4 V` (`.tran 1u 500u uic`):** `τ (63.2%) = 40.70 µs`, `t_r(10–90%) = 88.32 µs`, `t_settle(2%) = 157.74 µs`.

**Veredicto:** **PASS.** Atenuación adecuada para desacoplar la entrada del módulo buck `U1` (`TSR 1-2433`).

---

### 3.3 Retardo RC de Reset `ESP_EN` (`R1 = 10 kΩ`, `C7 = 1 µF`)

Estímulo: escalón `0 → 3.3 V` (`t_r = 10 µs`) en `+3V3` (`.tran 50u 60m uic`):
- **Constante de tiempo `τ` (`63.2% = 2.086 V`):** **`10.005 ms`**.
- **Tiempo al umbral `V_IH = 0.75 × 3.3 V = 2.475 V`:** **`13.868 ms`** (teórico `10 ms · ln(4) = 13.863 ms`).
- **Tiempo de subida `10–90%`:** **`21.741 ms`**.
- **Tiempo de establecimiento (`±2%`):** **`37.911 ms`** (`V_final = 3.2913 V` a 60 ms).

**Veredicto:** **PASS.** Cumple con holgura el tiempo mínimo de retención de reset de ESP32-S3 (`≥ 50 µs` tras estabilizar `VDD`).

---

### 3.4 Caída Transitoria (Droop) en `BEC6V` (`C9 = 470 µF`) ante Pulso de Servo `1.8 A`

#### A. Con impedancia de fuente del BEC + `F2` + arnés (`V_BEC = 6.0 V`, pulso `1.8 A` durante `5 ms`, `.tran 10u 10m`)

| Impedancia de Ruta `R_BEC` [Ω] | `V(BEC6V)` Pre-pulso [V] | `V(BEC6V)` @ `t = 1 ms` [V] | `V_min` [V] | Droop `ΔV` [V] (%) | Recuperación @ `8 ms` [V] |
| :---: | :---: | :---: | :---: | :---: | :---: |
| `0.10` (BEC rígido) | `6.000` | `5.820` | **`5.820`** | `-0.180 V` (`-3.0%`) | `6.000` |
| `0.25` (típico BEC + `F2` + pines) | `6.000` | `5.557` | **`5.550`** | `-0.450 V` (`-7.5%`) | `6.000` |
| `0.50` (peor caso / cable largo) | `6.000` | `5.209` | **`5.100`** | `-0.900 V` (`-15.0%`) | `6.000` |

#### B. Hold-up capacitivo puro de `C9 = 470 µF` (ventana ciega del lazo BEC, `.ic V(BEC6V)=6.0 V`, pulso `1.8 A`)
- **Pendiente medida:** `dV/dt ≈ -3.83 V/ms`.
- **Tras `100 µs` de pulso:** `V(BEC6V) = 5.619 V` (`ΔV = -0.381 V`).
- **Tras `200 µs` de pulso:** `V(BEC6V) = 5.236 V` (`ΔV = -0.764 V`, `V_min = 5.230 V`).

**Veredicto:** **PASS.** Incluso en el peor caso (`R_BEC = 0.50 Ω` o `200 µs` de hold-up puro), `BEC6V` supera `5.10 V` (por encima del mínimo típico de `4.8 V` de servos estándar) y no afecta al riel `+3V3` del ESP32-S3.

---

## 4. Resultados Detallados — `shore_base.kicad_sch`

### 4.1 Retardo RC de Reset `ESP_EN` (`R3 = 10 kΩ`, `C8 = 1 µF`) y Filtros Antirrebote

Estímulo: escalón `0 → 3.3 V` (`t_r = 10 µs`) en `+3V3` (`.tran 50u 60m uic`):

| Red / Subcircuito | Componentes | `τ` (`63.2% = 2.086 V`) | Cruce `V_IH` (`2.475 V`) | `t_r (10–90%)` | `t_settle (2%)` | Veredicto |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `/ESP_EN` (reset MCU) | `R3=10k`, `C8=1uF` | **`10.005 ms`** | **`13.868 ms`** | `21.741 ms` | `37.911 ms` | **PASS** |
| `ARM_BTN_N` (antirrebote) | `R9=10k`, `C12=100nF` | **`1.005 ms`** | **`1.391 ms`** | — | — | **PASS** |
| `ESTOP_SW_N` (antirrebote) | `R10=10k`, `C13=100nF` | **`1.005 ms`** | **`1.391 ms`** | — | — | **PASS** |

---

### 4.2 Caída Transitoria (Droop) en `VBUS_HOST` (`C10 = 100 µF ∥ C11 = 100 nF`) ante Pulso USB `500 mA`

#### A. Con impedancia de ruta aguas arriba (`5.0 V` → `R_PATH`, pulso `500 mA` durante `5 ms`, `.tran 10u 10m`)

| Impedancia de Ruta `R_PATH` [Ω] | `V(VBUS_HOST)` Pre-pulso [V] | `V(VBUS_HOST)` @ `t = 1 ms` [V] | `V_min` [V] | Droop `ΔV` [V] (%) | Recuperación @ `8 ms` [V] |
| :---: | :---: | :---: | :---: | :---: | :---: |
| `0.10` (solo `R_DS(on)` de `TPS2051`) | `5.000` | `4.950` | **`4.950`** | `-0.050 V` (`-1.0%`) | `5.000` |
| `0.25` (`TPS2051` + `F1` 1.5 A + pistas) | `5.000` | `4.875` | **`4.875`** | `-0.125 V` (`-2.5%`) | `5.000` |
| `0.50` (peor caso con cable USB-C) | `5.000` | `4.750` | **`4.750`** | `-0.250 V` (`-5.0%`) | `5.000` |

#### B. Hold-up capacitivo puro de `C10 ∥ C11 = 100.1 µF` (`.ic V(VBUS_HOST)=5.0 V`, pulso `500 mA`)
- **Pendiente medida:** `dV/dt ≈ -5.00 V/ms`.
- **Tras `100 µs` de pulso:** `V(VBUS_HOST) = 4.503 V` (`ΔV = -0.497 V`).
- **Tras `200 µs` de pulso:** `V(VBUS_HOST) = 4.003 V` (`ΔV = -0.997 V`, `V_min = 3.996 V`).

**Veredicto:** **PASS (con observación opcional).** Para rutas típicas (`R_PATH ≤ 0.50 Ω`), `VBUS_HOST` se mantiene `≥ 4.750 V`, dentro de la especificación USB 2.0 (`4.75–5.25 V`). Como mejora menor para futuras revisiones, incrementar `C10` de `100 µF` a `120–150 µF` acercaría el banco de salida al mínimo clásico de host USB (`120 µF`) y reduciría el droop de hold-up puro en ~20–33%.

---

## 5. Conclusiones y Recomendaciones

1. **Integridad de diseño verificada:** Todos los bloques pasivos críticos de ambas placas (`VBAT_SENSE`, `VIN_PROT`, retardos `ESP_EN`, filtros de botones y bancos bulk en `BEC6V` y `VBUS_HOST`) cumplen sus especificaciones eléctricas con resultados SPICE coherentes al 0.1% con el cálculo analítico.
2. **Semiconductores no modelados:** Si en una fase posterior se requiere simular la caída directa no lineal de `D1` (`SS14`), el disparo de `D2` (`SMAJ12A`), la regulación térmica/transitoria de `U1` (`AMS1117-3.3`) o el límite de corriente de `U3` (`TPS2051CDBV`), se deberán importar los modelos SPICE oficiales de cada fabricante (`sim/models/`) mediante `kicad_sim` (`import`).
3. **Calibración firmware recomendada:** Compensar la caída directa de `D1` (`SS14`, ~0.35–0.45 V) al convertir las lecturas de `VBAT_SENSE` a tensión real de batería 2S.
