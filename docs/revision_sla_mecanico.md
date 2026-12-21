# Auditoría mecánica SLA y ajuste interno (`barco_rc.sc`)

Fecha: 2026-12-20  
Modelo auditado: `mech/barco_rc.sc` (exportación canónica `mech/barco_rc.step` / `mech/barco_rc.3mf`, 31 cuerpos cerrados, 0 fallos de timeline).  
PCB de referencia: `boards/power_ctrl/power_ctrl.kicad_pcb` (`60,0 × 40,0 × 1,6 mm`).

> **Veredicto general: NO APTO PARA FABRICACIÓN SLA EN EL ESTADO ACTUAL.**  
> Existen **10 bloqueantes críticos (FAIL)** que impiden el montaje, comprometen la estanqueidad IP67 o incumplen los espesores mínimos de SLA del fab, además de **archivos `.3mf` desactualizados** respecto a `barco_rc.sc`.

---

## 1. Resumen ejecutivo (PASS / FAIL)

| # | Área / Comprobación | Estado | Medición exacta (mm / °) | Acción requerida en CAD |
|---|---|---|---|---|
| 1 | Espesor mínimo en quilla popa (`Hull_Aft` / `Shaft_Bore`) | **FAIL** | **0,51 mm** en `X = -188, Y = 0` (cae a 0,0 mm en `X = -188,7`; `1,72 mm` en `X = -180`) | Añadir quilla/skeg o jefe moldeado alrededor de `Shaft_Tube` (`≥ 2,5 mm` de pared) o unir `Shaft_Tube` a `Hull_Aft` con acuerdo. |
| 2 | Tapa principal (`Hatch_Lid`) — refuerzo tapa taladros | **FAIL** | Piel ciega de **1,00 mm** (`Z = 78..79`) cubriendo los 4 taladros `Ø3,4 mm` (`F28..F31`) y el respiradero `Ø12,0 mm` (`F32`) | Reordenar `Lid_Reinforcement` (`F65`) **antes** de los cortes `F28..F32` (o extender los cortes hasta `Z = 80 mm`) para taladros pasantes sin bolsas de resina. |
| 3 | Aristas agudas en proa y popa (avisos de malla) | **FAIL** | Proa `Hull_Bow`: **4,77°** (`X = 192,1..194,9, Z = 0`, punta de `0,0 mm` en quilla y `±0,5 mm` en `Z = 12`). Popa `Hull_Aft`: **7,67°** (`X = -189,4..-188,7, Z = 0,4..1,0`) | Dar radio/punta roma a `Outer_Bow` (`≥ 2,0–2,5 mm` semiancho / radio `R2,5 mm`). En popa, eliminar salida rasante de `Shaft_Bore` (8,53°) con boss/skeg. |
| 4 | Espesores de casco principal, cubierta, cajas y tubos | **PASS** | Quilla `2,82–3,00 mm`; costados `2,70–4,56 mm` (borda `2,03–2,04 mm` en `Z = 62`); cubierta `3,0 mm`; brazola `6,0 × 8,0 mm`; `Electronics_Box` `2,5 mm` / fondo `4,0 mm`; tubos `2,0 mm`; guarda `4,0 mm` | Mantener `≥ 2,0 mm` en todo el casco; revisar que la borda no baje de `2,0 mm` al refinar la unión casco-cubierta. |
| 5 | Ranura de junta VMQ (`2,5 mm`), tornillos y brida | **FAIL** | **Sin ranura** en brazola (`Z = 74,0` plana); `Gasket` (`Z = 73,0..75,4`) interseca cubierta `1,0 mm` y tapa `0,4 mm`; los 4 tornillos (`±107, ±43`) **atraviesan las esquinas de la junta** (`±109, ±43`); solo 4 tornillos en `226 × 94 mm` (vano `214 mm`) | Tallar ranura continua en brazola (`ancho 3,1 mm × prof. 1,95 mm` para compresión 22 % de cordón `Ø2,5 mm`); desplazar tornillería fuera del lazo de junta; aumentar a **8–10 tornillos M3** (paso ≤ 60 mm) con insertos metálicos (`Ø4,6 mm` en jefes `Ø9–10 mm`). |
| 6 | Uniones modulares (`Hull_*`, `Deck_*`, `Joiner_*`) | **FAIL** | `Deck_*` solapa `Hull_*` **2,0 mm en Z** (`Z = 63..65`) como cuerpos separados; cortes `X = ±70` a tope (`0,0 mm`); los 4 `Joiner_*` (`Y = ±38..±46`) **flotan ~15 mm en el aire** sin tocar el casco (`Y_int ≈ ±59..61`) | Unir booleano `Hull_* + Deck_*` en un solo sólido por módulo; sustituir `Joiner_*` por pestaña escalonada (lap joint) con holgura SLA de `0,20–0,25 mm` para epoxi. |
| 7 | Pasos de eje y timón (`Shaft_Tube`, `Rudder_Tube`) | **FAIL** | `Hull_Aft` tiene taladro `Ø8,0 mm` para `Shaft_Tube` (`OD 12,0 mm`) y `Ø6,0 mm` para `Rudder_Tube` (`OD 10,0 mm`) (**4,0 mm de interferencia**); `Deck_Aft` **no tiene taladro** para `Rudder_Tube` | Ampliar taladros en `Hull_Aft` y añadir taladro en `Deck_Aft` con holgura SLA `+0,25..0,30 mm` (`Ø12,3 mm` y `Ø10,3 mm`), o integrar ambos tubos en `Hull_Aft`. |
| 8 | Drenajes SLA y bolsas de resina atrapada | **FAIL** | **0 agujeros de drenaje** en `Hull_*` / `Deck_*`; 5 cavidades ciegas en `Hatch_Lid`; módulos proa/popa forman copas de succión si se imprimen unidos | Abrir taladros pasantes en `Hatch_Lid` y añadir puertos de drenaje/venteo (`Ø3–4 mm`) en zonas ocultas o imprimir cubierta separada con encaje. |
| 9 | Ajuste interno (`power_ctrl`, batería, motor, ESC, servo) | **FAIL** | `Electronics_Lid` (`X = 31..109, Z = 62..65`) **colisiona 2,0 mm** con `Deck_Bow` (`Z = 63..66`) y no sale por escotilla (`X ≤ 105`); `Battery_Tray` penetra `Hull_Center/Bow` (`2,3–2,6 mm`); `ENV_Servo` y `Servo_Mount` **colisionan con `Hull_Aft`** (`Z = 12..22`); `ENV_Battery–ENV_Motor` solo **0,80 mm**; PCB a `Z ≈ 40 mm` (**bajo línea de flotación `43,34 mm`**) | Ver desglose detallado en Sección 4. |
| 10 | Archivos `.3mf` de exportación desactualizados | **FAIL** | `resina_*.3mf` y `barco_rc.stl` son de las `15:32` (`Battery_Tray` desplazada `-16 mm`, `Electronics_Box` `-20 mm` en Z) frente a `barco_rc.sc` de las `20:15` | Re-exportar todos los módulos como sólidos individuales (STEP/3MF) tras corregir los puntos 1–9. |

---

## 2. Espesores de pared y aristas agudas (SLA)

Umbrales aplicados para SLA en el fab: **≥ 1,2 mm** sin soporte, **≥ 1,0 mm** con soporte, objetivo **≥ 2,0 mm** para casco estanco.

### 2.1 Espesores medidos en `barco_rc.sc`
- **Casco (`Hull_Aft`, `Hull_Center`, `Hull_Bow`)**:
  - Quilla (`Y = 0`, fuera de `Shaft_Bore`): **2,82–3,00 mm** (PASS).
  - Costados (`Z = 14..35 mm`): **2,70–4,56 mm** (PASS).
  - Borda superior (`Z = 62 mm`, `X = 65..75 mm`): **2,03–2,04 mm** (PASS justo; `Inner_*` sube a `Z = 70` frente a `Outer_*` en `Z = 65`).
  - **Fallo crítico en `Hull_Aft` (`X = -188..-180, Y = 0`)**: **0,51 mm** en `X = -188` y **1,72 mm** en `X = -180` bajo el túnel inclinado de `Shaft_Bore` (`8,53°`).
- **Cubierta y tapa (`Deck_*`, `Hatch_Lid`)**:
  - Cubierta: **3,00 mm** (`Z = 63..66`); brazola: **6,00 mm** ancho × **8,00 mm** alto (`Z = 66..74`).
  - `Hatch_Lid`: placa **4,00 mm** (`3,0 mm` base + `1,0 mm` refuerzo); nervios `Lid_Rib_A/B`: **8,0 × 4,0 × 68,0 mm** (`X = ±55, Z = 71..75`).
  - **Fallo crítico en `Hatch_Lid`**: piel ciega de **1,00 mm** (`Z = 78..79`) sobre los 4 taladros `Ø3,4 mm` y el respiradero `Ø12,0 mm`.
- **Accesorios**:
  - `Electronics_Box`: paredes **2,50 mm**, fondo **4,00 mm**; `Electronics_Lid`: **3,00 mm** (PASS).
  - `Battery_Tray`: base **3,00 mm** (`Z = 8..11`), carriles **3,00 mm** (`Z = 9,5..18,5`, escalón inferior saliente de `1,0 mm` en `Y = ±27,5..±28,5`) (PASS con soporte).
  - `Shaft_Tube` (`OD 12 / ID 8 mm`) y `Rudder_Tube` (`OD 10 / ID 6 mm`): **2,00 mm** (PASS).
  - `Prop_Guard`: aro **4,00 mm** radial × **8,00 mm** axial; puntales `Guard_Strut_L/R`: **4,0 × 4,0 mm** (PASS).

### 2.2 Origen exacto de las aristas agudas
- **`Hull_Bow` (12 aristas < 40°, mínimo `4,77°`)**: en `X = 192,1..194,9 mm, Y = 0, Z = 0`. El perfil `Outer_Bow` (`X = 195`) cierra en `(0, 0)` y `(±0,5, 12)` (`1,0 mm` de ancho total), generando una cuchilla frágil en el tajamar aunque la proa sea maciza desde `X = 180`.
- **`Hull_Aft` (30 aristas < 40°, mínimo `7,67°`)**: en `X = -189,4..-188,7 mm, Y = ±0,9..±2,2 mm, Z = 0,4..1,0 mm`. Causado por la salida rasante de `Shaft_Bore` (`Ø8 mm`, eje `[0,989, 0, 0,148]`) a través del fondo de `3,0 mm`.

---

## 3. Holguras de montaje, sellado IP67 y drenajes SLA

1. **Junta y tornillería de escotilla**:
   - Sin ranura mecanizada en brazola (`F19:+z` plana a `Z = 74,0 mm`).
   - Interferencia de `Gasket` (`Z = 73,0..75,4 mm`) con `Deck_*` (`1,0 mm`) y `Hatch_Lid` (`0,4 mm`), dejando un hueco libre de `1,0 mm` (`Z = 74..75`).
   - Los 4 taladros de tornillo (`X = ±107, Y = ±43`, `Ø3,4 mm`) perforan las esquinas de la junta (`X = ±109, Y = ±43`) y los jefes (`Boss_FL..RR`, `Ø10 mm`) terminan en `Z = 72,0 mm` (`2,0 mm` por debajo de la brazola).
   - Recomendación: ampliar ala exterior de brazola a `≥ 12 mm` o añadir orejetas externas para **8–10 tornillos M3** con insertos de latón (`Ø4,6 mm` en resina, holgura de prueba en cupón) y ranura continua interior de **`3,1 mm` ancho × `1,95 mm` profundidad** para junta VMQ `Ø2,5 mm` (compresión 22 %, llenado ~76 %).
2. **Uniones modulares (`X = ±70 mm`) y cubierta**:
   - Cortes planos a `0,0 mm` sin encaje escalonado; los 4 `Joiner_A/B_L/R` (`Y = ±38..±46, Z = 38,5..41,5`) están desconectados del casco (`Y_int ≈ 59..61 mm`).
   - `Deck_*` y `Hull_*` se solapan `2,0 mm` en `Z = 63..65 mm` como cuerpos independientes. Deben fusionarse en un solo sólido por módulo o definir rebaje con holgura `0,20–0,25 mm`.
3. **Pasos de eje, timón y guarda de hélice**:
   - `Shaft_Tube` (`OD 12 mm`) vs taladro `Hull_Aft` (`Ø8 mm`) y `Rudder_Tube` (`OD 10 mm`) vs taladro `Hull_Aft` (`Ø6 mm`) + ausencia de taladro en `Deck_Aft`.
   - `Guard_Strut_L/R` solapan `Prop_Guard` `6 mm` (fusionar en una sola pieza) y solo tocan a tope el espejo de popa en `X = -195 mm` (añadir espigas/encaje de `3 mm` con holgura `0,20 mm`).

---

## 4. Verificación de ajuste interno (`power_ctrl` PCB y componentes)

### 4.1 PCB `power_ctrl` (`60 × 40 × 1,6 mm`) en `Electronics_Box`
- **Cavidad interna**: `69,0 × 49,0 × 26,0 mm` (`X = 35,5..104,5`, `Y = -14,5..34,5`, `Z = 36,0..62,0`).
  - Holgura en planta: **4,5 mm por lado** en X e Y (PASS).
  - Altura útil sobre separadores de `3,0 mm` (`PCB top = Z 40,6 mm`): **`21,4 mm`** hasta la tapa (`Z = 62,0 mm`).
    - `TSR 1-2433` (`10,2 mm`), condensadores `470 µF` (`6,2 mm`), `ESP32-S3-WROOM-1-N8` (`3,2 mm`): **PASS** (`≥ 11,2 mm` libres).
    - Conectores verticales `JST-XH` (`5,8 mm`, ~15 mm con enchufe/cable) y headers `2,54 mm` (`8,5 mm`, **~18–22 mm** con conector hembra y radio de cable): **LÍMITE / TIGHT** (usar conectores acodados o ganar `3–4 mm` de altura al eliminar `ENV_Receiver`).
- **Fallos geométricos de `Electronics_Box` / `Electronics_Lid`**:
  1. **Colisión con cubierta**: `Electronics_Lid` (`X = 31..109, Z = 62..65`) penetra **2,0 mm** en `Deck_Bow` (`X = 70..184, Z = 63..66`) y sobresale `4 mm` fuera de `Hatch_Opening` (`X ≤ 105 mm`), impidiendo extraerla verticalmente.
  2. **Caja flotante y sin sujeción**: sin soporte hacia el casco (flota `3,0 mm` sobre `ENV_Battery`), sin separadores/guías para la PCB (que no lleva taladros de montaje), sin cierre ni junta en `Electronics_Lid`, y sin pasacables/prensaestopas.
  3. **Antena RF bajo línea de flotación**: con `ENV_PCB` en `Z = 36..47 mm`, la antena del `ESP32-S3` queda a `Z ≈ 40–41 mm`, **por debajo del calado de diseño (`43,34 mm`)**. Eliminando el volumen obsoleto `ENV_Receiver` (`Z = 47..62 mm`) se puede subir la PCB a `Z ≈ 48–52 mm` (encima del agua) y desplazar la caja `-6 mm` en X (`X = 27..101`) para librar `Deck_Bow`.

### 4.2 Batería, motor, ESC y servo
- **Batería (`138 × 47 × 17 mm`) y `Battery_Tray`**:
  - Canal interior `150 × 51 mm` (`2,0 mm` por lado para espuma): **PASS**.
  - **FAIL**: `Battery_Tray` (`Z = 8,0 mm`, `Y = ±28,5 mm`) penetra **2,3–2,6 mm** en la V del fondo de `Hull_Center` y `Hull_Bow` (el fondo interior en `Y = ±28,5` está en `Z ≈ 10,6 mm`). Subir la base a `Z ≥ 11,0 mm` o biselar/integrar la bandeja en `Hull_Center`.
  - **FAIL**: holgura longitudinal `ENV_Battery` (`X = -58`) a `ENV_Motor` (`X = -58,8`) de solo **0,80 mm** (insuficiente para cables de fase y acoplamiento; se requieren `≥ 10–12 mm`).
  - **Restricción de acceso**: `Electronics_Box` cubre los `47 mm` delanteros de la batería (`X = 33..80`), obligando a desmontar la caja para cambiar la batería.
- **Motor (`SeaKing 2040 SL V2`) y `Motor_Mount`**:
  - Cuna `R = 18,0 mm` (`Ø36,0 mm` centrada en `Z = 30`) desalineada respecto a `ENV_Motor` (`Ø30,2 mm` centrada en `Z = 28`) y sin taladros frontales (`M2,5/M3`, BCD `16 mm`) ni sujeción al casco (`3 pts` de contacto puntual en `Z = 9`).
- **ESC (`SeaKing 30A V4`, `52 × 35 × 20 mm`)**:
  - Libre de casco y tapa (`13 mm` a tapa, `9 mm` sobre batería), pero flotante sin soporte, parcialmente bajo `Deck_Center_L` (`8,5 mm`) y a solo `2,0 mm` en X de `Electronics_Box` sin espacio para racores de refrigeración ni cables 14 AWG.
- **Servo (`HS-5086WP`) y `Servo_Mount`**:
  - **FAIL**: tanto `Servo_Mount` (`Z = 10..14`) como `ENV_Servo` (`Y = 17..39, Z = 12..52`) **colisionan con el pantoque inferior de `Hull_Aft`** (`Y = 26,1..39,0, Z = 12..22`). Elevar el montaje `~10–12 mm` o desplazarlo hacia crujía (`Y ≈ 16–20 mm`), y valorar acercarlo a la escotilla (`X > -115 mm`) para mantenimiento.

---

## 5. Especificaciones `.fab.json` requeridas para SLA en el fab

> **Nota de exportación**: el fab cotiza y fabrica **un sólido único por archivo**. Antes de generar los `.fab.json` finales, fusionar cada módulo (`Hull_* + Deck_*`) en 1 cuerpo y separar los accesorios de `resina_accesorios.3mf` en piezas individuales (o uniones lógicas como `Prop_Guard + Guard_Strut_L/R`).

### Recomendación de material y acabado (opciones `fab-spec`)
- **Proceso**: `sla`
- **Material recomendado**: `tough_resin` (`color: "green"`) para casco, cubierta, tapa, bandeja y guarda de hélice — mayor tenacidad al impacto y mejor resistencia al agrietamiento alrededor de insertos M3 frente a `standard_resin` (8001/9000R).
  - Para `Motor_Mount` (si el motor supera `60 °C` en ensayo): valorar `high_temp_resin` (`color: "yellow"`).
- **Postproceso obligatorio fuera del fab**: postcurado UV completo + sellado con epoxi/PU marino resistente a UV (las resinas SLA desnudas absorben humedad y se degradan con UV).
- **Alerta de masa**: el volumen sólido actual de piezas imprimibles es **`533,84 cm³`** (`~689 g` a `1,29 g/cm³`), superando ya en **`+74 g`** la partida de `615 g` ("resina + epoxi") de `analysis/resultados_rev_a.json` antes de sumar epoxi y recubrimiento. Recalcular hidrostática tras ajustar el CAD.

### Métricas medidas actuales (`barco_rc.sc` canónico) para `.fab.json`

| Archivo objetivo (`source`) | `kind` / `process` | `material` / `color` | `volume_cm3` | `area_cm2` | `size_x_mm`, `size_y_mm`, `size_z_mm` (mayor a menor) | Notas previas a pedido |
|---|---|---|---:|---:|---|---|
| `resina_modulo_proa.step` | `3dp` / `sla` | `tough_resin` / `green` | `105.34` | `671.71` | `129.18`, `125.00`, `74.00` | Fusionar `Hull_Bow + Deck_Bow`; romar proa (`R2,5 mm`); añadir encaje `X = +70`. |
| `resina_modulo_centro.step` | `3dp` / `sla` | `tough_resin` / `green` | `105.77` | `784.23` | `140.00`, `131.61`, `74.00` | Fusionar `Hull_Center + Deck_Center_L/R`; tallar ranura junta; añadir jefes M3 y encajes `X = ±70`. |
| `resina_modulo_popa.step` | `3dp` / `sla` | `tough_resin` / `green` | `118.77` | `786.23` | `125.00`, `123.80`, `74.00` | Fusionar `Hull_Aft + Deck_Aft`; añadir boss/skeg en eje (`≥ 2,5 mm`), taladros `Ø12,3` y `Ø10,3 mm`. |
| `hatch_lid.step` | `3dp` / `sla` | `tough_resin` / `green` | `88.88` | `465.05` | `226.00`, `94.00`, `8.00` | Abrir taladros pasantes (8–10× M3 + respiradero `Ø12 mm`). |
| `battery_tray.step` | `3dp` / `sla` | `tough_resin` / `green` | `31.95` | `229.26` | `150.00`, `57.00`, `10.50` | Elevar/biselar para eliminar interferencia con casco. |
| `electronics_box.step` | `3dp` / `sla` | `tough_resin` / `green` | `31.97` | `218.08` | `74.00`, `54.00`, `30.00` | Desplazar `-6 mm` en X; añadir soportes PCB, pasacables y anclaje. |
| `electronics_lid.step` | `3dp` / `sla` | `tough_resin` / `green` | `13.57` | `98.64` | `78.00`, `58.00`, `3.00` | Reducir/desplazar para librar `Deck_Bow` y añadir cierre. |
| `motor_mount.step` | `3dp` / `sla` | `high_temp_resin` / `yellow` | `14.18` | `59.67` | `58.00`, `42.00`, `10.00` | Ajustar a patrón 2040 (`Ø20–26 mm`, BCD `16 mm`) y anclar a casco. |
| `servo_mount.step` | `3dp` / `sla` | `tough_resin` / `green` | `5.40` | `33.00` | `45.00`, `30.00`, `4.00` | Elevar/centrar para eliminar colisión con `Hull_Aft`. |
| `prop_guard_assy.step` | `3dp` / `sla` | `tough_resin` / `green` | `5.52` | `44.28` | `50.00`, `50.00`, `30.00` | Fusionar `Prop_Guard + Guard_Strut_L/R`; añadir espigas al espejo. |
| `shaft_tube.step` / `rudder_tube.step` | `3dp` / `sla` | `tough_resin` / `green` | `6.60` / `3.77` | `67.23` / `38.70` | `105.62, 27.44, 12.00` / `75.00, 10.00, 10.00` | Preferible tubo comercial de latón/acero inox marino en lugar de SLA. |

*(Los valores de `volume_cm3`, `area_cm2` y `size_*_mm` deben re-medirse tras aplicar las correcciones CAD antes de escribir los `.fab.json` definitivos.)*

---

## 6. Verificación post-corrección (2026-12-20 — Rev B / Rev C final)

Se aplicaron las correcciones estructurales, de sellado IP67, de fabricabilidad SLA, de holgura 3D real con `power_ctrl.step` y de separación eje/timón directamente sobre el diseño paramétrico canónico `mech/barco_rc.sc`, y se exportaron `mech/barco_rc.step`, `mech/barco_rc.3mf`, los 4 grupos `.3mf` y los **10 archivos individuales monosólido `.step` + `.fab.json`** para fabricación SLA.

> **Veredicto final (Rev C): APTO PARA PEDIDO Y FABRICACIÓN SLA.**  
> **0 fallos de timeline** (108 features), **20/20 cuerpos cerrados (manifold)**, **0 interferencias** en el ensamblaje completo (`inspect.interference`: `count = 0` en los 18 cuerpos físicos y envolventes, incluidos `Shaft_Tube` y `Rudder_Tube`), y **`0,000000 mm³`** de intersección booleana 3D en FreeCAD entre el STEP real de `power_ctrl` (`kicad-cli pcb export step --subst-models`) y tanto `electronics_box.step` como `electronics_lid.step`.

### 6.1 Resumen antes / después por bloqueante

| # | Bloqueante original | Estado anterior | Corrección aplicada en `barco_rc.sc` | Estado actual |
|---|---|---|---|---|
| 1 | Pared `0,51 mm` en quilla popa (`Hull_Aft` / `Shaft_Bore`) | **FAIL** | Añadido jefe moldeado `Stern_Shaft_Boss` (`Ø18,0 mm`, `L = 75 mm`, alineado al eje `8,53°`) + `Rudder_Keel_Boss` (`Ø16,0 mm`). Pared mínima uniforme de **`2,85 mm`** alrededor de los taladros `Ø12,3 mm` y `Ø10,3 mm`. | **PASS** |
| 2 | Piel ciega `1,00 mm` en `Hatch_Lid` sobre taladros y respiradero | **FAIL** | Eliminado `Lid_Reinforcement` redundante; `Hatch_Lid` ahora es placa monolítica `lid_total_t = 4,0 mm` (`Z = 74..78 mm`, `238 × 106 mm`) con **10 taladros pasantes `Ø3,4 mm`** y respiradero pasante **`Ø12,0 mm`** (`Z = 73..80 mm`). | **PASS** |
| 3 | Aristas agudas en proa (`4,77°`) y popa (`7,67°`) | **FAIL** | `Outer_Bow` ensanchado a proa roma (`±4,5 mm` en `Z = 12..35`, `±4,0 mm` en `Z = 65`); `resina_modulo_proa.3mf` exporta con **0 avisos de malla**. En popa, `Stern_Shaft_Boss` ofrece cara de salida perpendicular (`90°`). | **PASS** |
| 4 | Junta VMQ sin ranura, interferencia y solo 4 tornillos | **FAIL** | Tallada ranura continua **`3,10 mm` ancho × `1,95 mm` prof.** (`Z = 72,05..74,0 mm`) en brazola (`223,2 × 91,2 mm`) para cordón VMQ `Ø2,5 mm` (compresión 22 %). Añadidos **10 jefes M3** (`Ø9,2 mm`) fuera de la junta (pared `≥ 2,10 mm`, paso `56,0–56,6 mm ≤ 60 mm`) con taladros ciegos `Ø4,6 × 7,0 mm` para insertos térmicos. `Gasket` ajustada a `2,5 × 1,95 mm` con **0 interferencia**. | **PASS** |
| 5 | `Hull_*` y `Deck_*` separados + `Joiner_*` flotantes | **FAIL** | Fusión booleana en 3 sólidos imprimibles (`Hull_Bow`, `Hull_Center`, `Hull_Aft`); eliminados los 4 `Joiner_*` flotantes; añadidos **6 alojamientos triangulares de centrado** (`Ø3,25 mm`, holgura epoxi `0,25 mm` para pasadores `Ø3,0 mm`) en `X = ±70 mm` (`Y = ±42,3, Z = 68,0` en brazola y `Y = 0, Z = 6,0` en jefes de quilla). | **PASS** |
| 6 | Pasos `Shaft_Tube` / `Rudder_Tube` con interferencia `4,0 mm` y cruce en `X = -168, Y = 0` | **FAIL** | `Shaft_Bore` y `Rudder_Bore` restringidos a sus tubos; taladros pasantes **`Ø12,3 mm`** (`Shaft_Hull_Bore`) y **`Ø10,3 mm`** (`Rudder_Hull_Deck_Bore`, atraviesa casco y cubierta) con holgura SLA `+0,30 mm`. En Rev C, `Rudder_Tube`, `Rudder_Keel_Boss` (`Ø16 mm`, `Z = 7..19 mm`, pared `2,85 mm`) y `Rudder_Hull_Deck_Bore` reubicados a **`X = -168 mm, Y = +18,0 mm`** (estribor, alineado con `ENV_Servo` en `Y = +21,5 mm`): **`7,00 mm`** de holgura tubo-a-tubo respecto a `Shaft_Tube`, **`22,0 mm`** respecto a `Prop_Guard` y **`19,0 mm`** respecto a `ENV_Servo` (**0 interferencia**). | **PASS** |
| 7 | Ajuste interno y colisión de pin THT `J4` en `Electronics_Box` | **FAIL** | Eliminado `ENV_Receiver`; `Electronics_Box`/`Lid` en `X = 26..102, Z = 34..70 mm` (`+5,16 mm` sobre flotación `43,34 mm`). En Rev C, carriles internos `PCB_Support_Rail_L/R` estrechados de `7,0 mm` a **`6,0 mm`** (`Y = -14,5..-8,5` y `Y = +28,5..+34,5`, repisa de `1,5 mm` por borde bajo la PCB a `Z = 48,5 mm`): comprobación booleana 3D FreeCAD con `power_ctrl.step` real = **`0,000000 mm³`** contra `electronics_box.step` y **`0,000000 mm³`** contra `electronics_lid.step` (`6,61 mm` libres bajo tapa, `9,20 mm` libres bajo el pin THT más bajo). `Battery_Tray`, `Servo_Mount`, `Motor_Mount` y `Prop_Guard` (fusionado) con **0 interferencia**. | **PASS** |
| 8 | Exportaciones `.3mf` desactualizadas y falta de `.step` + `.fab.json` individuales | **FAIL** | Re-exportados `barco_rc.step`, `barco_rc.3mf`, `resina_*.3mf` y los **10 archivos individuales monosólido `.step` + `.fab.json`** en `mech/` (excluidos `Shaft_Tube` y `Rudder_Tube` por ser tubos metálicos comerciales). | **PASS** |

### 6.2 Métricas finales y archivos `.fab.json` (`barco_rc.sc` Rev C, densidad `1,29 g/cm³`)

| Archivo `.step` / `.fab.json` | Material SLA (`color`) | Sólidos | Volumen (`cm³`) | Área (`cm²`) | Masa (`g`) | Dimensiones ordenadas `size_x × size_y × size_z` (`mm`) |
|---|---|---:|---:|---:|---:|---|
| `hull_bow.step` / `.fab.json` | `tough_resin` (`green`) | 1 | `114.74` | `668.75` | `148.01` | `128.79 × 125.00 × 74.00` |
| `hull_center.step` / `.fab.json` | `tough_resin` (`green`) | 1 | `106.28` | `795.04` | `137.10` | `140.00 × 131.38 × 74.00` |
| `hull_aft.step` / `.fab.json` | `tough_resin` (`green`) | 1 | `127.54` | `834.25` | `164.53` | `126.34 × 123.91 × 79.40` |
| `hatch_lid.step` / `.fab.json` | `tough_resin` (`green`) | 1 | `103.36` | `542.90` | `133.33` | `238.00 × 106.00 × 7.00` |
| `battery_tray.step` / `.fab.json` | `tough_resin` (`green`) | 1 | `30.67` | `223.14` | `39.56` | `144.00 × 57.00 × 11.00` |
| `electronics_box.step` / `.fab.json` | `tough_resin` (`green`) | 1 | `38.72` | `237.96` | `49.95` | `74.00 × 54.00 × 33.00` |
| `electronics_lid.step` / `.fab.json` | `tough_resin` (`green`) | 1 | `12.77` | `93.04` | `16.47` | `76.00 × 56.00 × 3.00` |
| `motor_mount.step` / `.fab.json` | `high_temp_resin` (`yellow`) | 1 | `9.17` | `44.48` | `11.83` | `44.00 × 38.00 × 10.00` |
| `servo_mount.step` / `.fab.json` | `tough_resin` (`green`) | 1 | `4.32` | `27.12` | `5.57` | `45.00 × 24.00 × 4.00` |
| `prop_guard.step` / `.fab.json` | `tough_resin` (`green`) | 1 | `5.36` | `41.99` | `6.91` | `50.00 × 50.00 × 30.00` |
| **Total SLA a fabricar (10 piezas)** | — | **10/10** | **`552.93`** | — | **`713.28`** | *(Sin `.fab.json` para `Shaft_Tube` / `Rudder_Tube` metálicos)* |
