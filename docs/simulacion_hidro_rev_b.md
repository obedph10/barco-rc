# Simulación Hidrostática, Estabilidad Intacta y Resistencia Hidrodinámica — Rev B

Fecha: 2026-12-20  
Modelo de referencia: `mech/barco_rc.sc` (Rev B, Sección 6 de `docs/revision_sla_mecanico.md`)  
Script reproducible: `analysis/simulacion_hidro_rev_b.py`  
Datos de salida: `analysis/resultados_hidro_rev_b.json`  
Gráficos generados: `analysis/curva_gz_rev_b.svg`, `analysis/potencia_autonomia_rev_b.svg`

---

## 1. Resumen ejecutivo

| Área | Resultado Rev B (+10 % margen) | Delta vs Rev A | Evaluación |
|---|---:|---:|---|
| Masa total de diseño (`+10 %` margen) | **`1,475 kg`** (`1,341 kg` nominal) | `+0,154 kg` (`+11,7 %`) | **PASS** (calado y flotabilidad dentro de margen) |
| Calado / Francobordo | **`46,80 mm`** / **`18,20 mm`** | `+3,47 mm` / `-3,47 mm` | **PASS** (`+21,39 mm` francobordo nominal) |
| Reserva de flotabilidad | **`50,82 %`** (`65,90 %` nominal) | `-16,50 pp` | **PASS** (`> 50 %` con casco estanco IP67) |
| Asiento estático (`LCG − LCB`) | **`-0,98 mm`** (**`-0,21°`** popa abajo) | `+2,04 mm` (más nivelado) | **PASS** (mejora notable por adelantar batería) |
| Altura metacéntrica inicial (`GM`) | **`24,56 mm`** (`19,3 %` de `B_wl`) | `-3,65 mm` | **PASS** (alta estabilidad inicial) |
| Altura PCB `power_ctrl` (`Z = 48,5 mm`) sobre flotación | **`+1,70 mm`** (`+4,89 mm` nominal) | Mejora crítica (`-3,3 mm` en Rev A) | **PASS / VIGILAR** (antena a `+4–6 mm` sobre WL) |
| Estabilidad intacta (`GZ_max` / `AVS`) | **`10,98 mm @ 39,8°`** / **`110,1°`** | *(nuevo en Rev B)* | **PASS** (autoadrizable hasta `> 90°` con tapa IP67) |
| Crucero óptimo (`≤ 4,0 A`, `≥ 30 min` SOH 80 %) | **`2,50 m/s`** (`3,94 A`, `32,1 min` SOH 80 %) | Coherente con Rev A (`3,25 A`) | **PASS** (`40,2 min` batería nueva; tope `2,56 m/s`) |

---

## 2. Hidrostática Rev B vs Rev A

### 2.1 Desglose de masas y centros de gravedad (Rev B)

Se incorpora la masa medida real de los 10 cuerpos SLA imprimibles sin tubos metálicos (`713,26 g` a `1,29 g/cm³`, Sección 6.2 de `docs/revision_sla_mecanico.md`) más `~45 g` de epoxi/recubrimiento marino (`0,758 kg` frente a `0,615 kg` en Rev A), así como las nuevas posiciones internas de Rev B (Sección 6.1):

| Elemento | Masa (kg) | X (mm) | Z (mm) | Cambio respecto a Rev A |
|---|---:|---:|---:|---|
| Resina SLA (`713,3 g`) + epoxi/recubrimiento (`45 g`) | `0,758` | `0,0` | `35,5` | `+0,143 kg`; `Z +1,5 mm` por `Hatch_Lid` y `Electronics_Box` |
| Batería `GEA332S30X6GT` (2S 3,3 Ah) | `0,182` | `+26,0` | `23,0` | Desplazada `+15 mm` a proa y `+2 mm` en Z |
| Motor `HW30419010` (SeaKing 2040 SL V2) | `0,073` | `-79,4` | `28,0` | Sin cambios |
| ESC `HW30302061` (SeaKing 30A V4) | `0,034` | `-5,0` | `48,0` | Desplazado `-10 mm` a popa |
| Servo `35086W` (HS-5086WP) | `0,029` | `-125,0` | `39,0` | Adelantado `+8 mm` y elevado `+7 mm` |
| `ESP32-S3-WROOM-1-N8` + PCB `power_ctrl` | `0,045` | `+64,0` | `49,0` | Desplazado `-6 mm` en X y elevado `+7 mm` en Z |
| Eje, hélice, timón (tubos metálicos) | `0,095` | `-155,0` | `5,0` | Sin cambios |
| Cables, XT60, fusible | `0,075` | `-20,0` | `25,0` | Sin cambios |
| Tornillos (`10× M3` + insertos), junta, respiradero | `0,050` | `0,0` | `68,0` | Sin cambios |
| **Subtotal nominal (sin margen)** | **`1,341`** | **`-13,58`** | **`32,70`** | **`+0,143 kg` nominal** |
| Margen de masa `10 %` | `0,134` | `0,0` | `30,0` | Escalado al `10 %` del nominal Rev B |
| **Total de diseño Rev B (`+10 %` margen)** | **`1,475`** | **`-12,34`** | **`32,46`** | **`+0,154 kg` frente a Rev A (`1,321 kg`)** |

### 2.2 Comparativa hidrostática (agua dulce, `ρ = 998 kg/m³`)

| Parámetro | Rev A (`+10 %`) | Rev B nominal (`1,341 kg`) | Rev B diseño (`+10 %`, `1,475 kg`) | Delta Rev B diseño − Rev A |
|---|---:|---:|---:|---:|
| Desplazamiento (`kg`) | `1,321` | `1,341` | `1,475` | `+0,154` |
| `LCG` (`mm`) | `-15,56` | `-13,58` | `-12,34` | `+3,22` |
| `KG` (`mm`) | `30,78` | `32,70` | `32,46` | `+1,67` |
| Calado `T` (`mm`) | `43,34` | `43,61` | `46,80` | `+3,47` |
| Francobordo `F` (`mm`, borda a `Z = 65 mm`) | `21,66` | `21,39` | `18,20` | `-3,47` |
| `LCB` (`mm`) | `-12,55` | `-11,36` | `-11,36` | `+1,18` |
| Brazo de asiento `LCG − LCB` (`mm`) | `-3,01` | `-2,21` | `-0,98` | `+2,04` |
| Ángulo de asiento estático (`°`, `+` proa abajo) | — | `-0,43°` | `-0,21°` | Casi horizontal |
| `KB` (`mm`) | `26,22` | `26,36` | `28,07` | `+1,86` |
| `BM` transversal (`mm`) | `32,78` | `32,36` | `28,94` | `-3,84` |
| `GM` inicial (`mm`) | `28,21` | `26,02` | `24,56` | `-3,65` |
| `GM_L` longitudinal (`mm`) | — | `295,80` | `268,81` | — |
| Reserva de flotabilidad (`%`) | `67,32 %` | `65,90 %` | `50,82 %` | `-16,50 pp` |
| Superficie mojada `S` (`cm²` / `m²`) | — | `612,5` / `0,0613` | `639,2` / `0,0639` | — |
| Holgura carril PCB (`Z = 48,5 mm`) sobre WL (`mm`) | `-3,34` *(est.)* | **`+4,89`** | **`+1,70`** | **Sobre flotación** |
| Holgura cara superior PCB (`Z = 50,1 mm`) sobre WL (`mm`) | — | **`+6,49`** | **`+3,30`** | Antena RF despejada |

> **Verificación crítica de la PCB `power_ctrl` (`Z = 48,5 mm`)**:  
> La elevación de los carriles internos en Rev B mantiene la PCB **por encima de la línea de flotación en ambos escenarios**: **`+4,89 mm`** en condición nominal (`1,341 kg`) y **`+1,70 mm`** en el peor caso con `+10 %` de margen de masa (`1,475 kg`), con la antena del `ESP32-S3` situada en `Z ≈ 51–53 mm` (`+4,2` a `+6,2 mm` sobre la flotación de diseño). Dado que el margen con `+10 %` es ajustado, conviene controlar el peso del recubrimiento epoxi (`≤ 45 g`) y verificar el calado real en cuba.

---

## 3. Curva de estabilidad intacta (`GZ` vs escora `0°–90°`)

Calculada mediante integración numérica 2D de 260 secciones rotadas a desplazamiento constante (`1,475 kg`, `V = 1,478 L`, `KG = 32,46 mm`) asumiendo casco y escotilla estancos IP67 (cubierta cerrada a `Z = 65 mm`):

### 3.1 Métricas clave de estabilidad (Rev B diseño)

- **`GZ` máximo**: **`10,98 mm`** a **`39,8°`** (`M_R,max = 0,159 N·m`).
- **Ángulo de inmersión de borda (cuaderna maestra)**: **`16,3°`**.
- **Ángulo de estabilidad nula (AVS)**: **`110,1°`** (`GZ = +4,11 mm` todavía a `90°`, lo que garantiza capacidad de recuperación ante golpes de ola severos siempre que la tapa IP67 permanezca sellada).
- **Momento adrizante a `15°`**: **`0,095 N·m`** (`GZ = 6,55 mm`).
- **Momento adrizante a `30°`**: **`0,152 N·m`** (`GZ = 10,51 mm`).

### 3.2 Tabla `GZ` (`0°` a `90°`, paso `5°`)

| Escora (`°`) | `GZ` (`mm`) | Momento adrizante (`N·m`) | Margen borda estribor (`mm`) |
|---:|---:|---:|---:|
| `0` | `0,00` | `0,000` | `+18,20` |
| `5` | `2,15` | `0,031` | `+12,73` |
| `10` | `4,34` | `0,063` | `+7,12` |
| `15` | `6,55` | `0,095` | `+1,46` |
| `20` | `8,50` | `0,123` | `-4,16` *(borda sumergida)* |
| `25` | `9,77` | `0,141` | `-10,02` |
| `30` | `10,51` | `0,152` | `-16,09` |
| `35` | `10,88` | `0,157` | `-22,27` |
| `40` | `10,98` | `0,159` | `-28,47` |
| `45` | `10,88` | `0,157` | `-34,61` |
| `50` | `10,59` | `0,153` | `-40,61` |
| `55` | `10,14` | `0,147` | `-46,38` |
| `60` | `9,55` | `0,138` | `-51,85` |
| `65` | `8,83` | `0,128` | `-56,98` |
| `70` | `8,02` | `0,116` | `-61,73` |
| `75` | `7,12` | `0,103` | `-66,06` |
| `80` | `6,16` | `0,089` | `-69,92` |
| `85` | `5,15` | `0,074` | `-73,30` |
| `90` | `4,11` | `0,059` | `-76,17` |

> **Nota sobre estanqueidad**: la borda toca el agua a **`16,3°`**. Con la tapa y ranura VMQ IP67 de Rev B, el barco mantiene momento adrizante positivo hasta `110,1°`; sin sellado de cubierta, el embarque de agua comenzaría por encima de `16°`.

---

## 4. Resistencia hidrodinámica, potencia y autonomía (`0,5` a `3,5 m/s`)

### 4.1 Hipótesis del modelo paramétrico

- Geometría mojada Rev B (`1,475 kg`): `L_wl = 0,390 m`, `B_wl = 0,1274 m`, `C_B = 0,635`, `S = 0,0639 m²` (con reducción moderada de hasta `-12 %` en planeo `Fr > 1,0`).
- Fricción: línea **ITTC-57** `C_f = 0,075 / (log10(Re) − 2)²`, factor de forma `(1 + k) = 1,20`, apéndices (eje, timón, guarda hélice) `C_app = 0,0015`.
- Resistencia residual/por olas `C_r(Fr)`: modelo empírico para casco hard-chine corto con espejo de popa (joroba principal cerca de `Fr ≈ 0,54` y transición a semi-planeo/planeo).
- Cadena propulsiva: `η_prop = 0,50`, `η_motor_esc = 0,72` (`η_total = 0,36`), tensión nominal `7,4 V`, consumo base de electrónica `I_logic = 0,078 A`.
- Batería `GEA332S30X6GT` (`3,3 Ah`), `80 %` capacidad utilizable (`2,64 Ah` nueva; `2,112 Ah` a `SOH 80 %`).

### 4.2 Barrido de velocidad (`0,50` a `3,50 m/s`, paso `0,25 m/s`)

| `V` (`m/s`) | `Re` | `Fr` | Régimen | `C_f` | `C_r` | `R_T` (`N`) | `P_E` (`W`) | `P_eje` (`W`) | `I_tot` (`A`) | Auton. nueva (`min`) | Auton. SOH 80 % (`min`) |
|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `0,50` | `1,94e5` | `0,26` | desplazamiento | `0,00694` | `0,00859` | `0,15` | `0,07` | `0,15` | `0,11` | `1495,0` | `1196,0` |
| `0,75` | `2,91e5` | `0,38` | desplazamiento | `0,00625` | `0,02290` | `0,57` | `0,43` | `0,86` | `0,24` | `661,3` | `529,1` |
| `1,00` | `3,88e5` | `0,51` | joroba de olas | `0,00582` | `0,03596` | `1,42` | `1,42` | `2,83` | `0,61` | `259,5` | `207,6` |
| `1,25` | `4,86e5` | `0,64` | joroba de olas | `0,00552` | `0,03412` | `2,11` | `2,63` | `5,26` | `1,07` | `148,6` | `118,8` |
| `1,50` | `5,83e5` | `0,77` | semi-planeo | `0,00529` | `0,02338` | `2,24` | `3,36` | `6,72` | `1,34` | `118,2` | `94,5` |
| `1,75` | `6,80e5` | `0,89` | semi-planeo | `0,00511` | `0,01685` | `2,39` | `4,18` | `8,37` | `1,65` | `96,1` | `76,8` |
| `2,00` | `7,77e5` | `1,02` | semi-planeo | `0,00496` | `0,01509` | `2,87` | `5,73` | `11,46` | `2,23` | `71,0` | `56,8` |
| `2,25` | `8,74e5` | `1,15` | planeo | `0,00483` | `0,01467` | `3,47` | `7,80` | `15,60` | `3,01` | `52,7` | `42,2` |
| **`2,50`** | **`9,71e5`** | **`1,28`** | **planeo (óptimo)** | **`0,00472`** | **`0,01440`** | **`4,12`** | **`10,30`** | **`20,59`** | **`3,94`** | **`40,2`** | **`32,1`** |
| `2,75` | `1,07e6` | `1,41` | planeo | `0,00462` | `0,01412` | `4,80` | `13,19` | `26,37` | `5,03` | `31,5` | `25,2` |
| `3,00` | `1,17e6` | `1,53` | planeo | `0,00454` | `0,01385` | `5,49` | `16,47` | `32,94` | `6,26` | `25,3` | `20,2` |
| `3,25` | `1,26e6` | `1,66` | planeo | `0,00446` | `0,01357` | `6,20` | `20,14` | `40,28` | `7,64` | `20,7` | `16,6` |
| `3,50` | `1,36e6` | `1,79` | planeo | `0,00439` | `0,01329` | `6,91` | `24,18` | `48,37` | `9,16` | `17,3` | `13,8` |

### 4.3 Velocidad de crucero óptima y recomendaciones de ensayo

- **Velocidad óptima de crucero (`≤ 4,0 A` y `≥ 30 min` a SOH 80 %)**: **`2,50 m/s`** (`4,86 kn`, `Fr = 1,28`), con **`I_total = 3,94 A`**, `P_eje = 20,6 W` y autonomía de **`40,2 min`** (batería nueva) / **`32,1 min`** (SOH 80 %).
- **Límites interpolados**: `4,00 A` exactos en **`2,51 m/s`**; `30,0 min` a SOH 80 % (`4,22 A`) en **`2,56 m/s`**.
- **Rango de crucero de máxima eficiencia operativa**: entre **`2,00` y `2,25 m/s`** (`2,23–3,01 A`), donde la autonomía supera **`42–57 min`** incluso con batería envejecida al 80 % y queda margen amplio para aceleraciones, viento y maniobras.
- **Validación en agua**: dado que `C_r(Fr)` y `η_prop` son paramétricos (especialmente con el guarda de hélice `Prop_Guard` y la hélice `Ø22 × 24 mm`), se recomienda registrar corriente de batería y velocidad GPS en agua calma en el rango `1,5–3,0 m/s` para calibrar el modelo en la revisión de ensayos.
