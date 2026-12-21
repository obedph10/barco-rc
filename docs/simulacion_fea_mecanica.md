# Simulación por Elementos Finitos (FEA 3D) y Balance Térmico — Rev B

Fecha: 2026-12-20  
Modelo CAD analizado: `mech/barco_rc.step` (Rev B, 20 sólidos cerrados)  
Herramientas: **Gmsh** (mallado tetraédrico cuadrático `C3D10`) + **CalculiX `ccx.exe`** (solucionador FEA 3D estático lineal).  
Propiedades adoptadas para resina SLA `tough_resin`: `E = 2200 MPa`, `ν = 0,35`, `ρ = 1,29 g/cm³`, límite elástico conservador `σ_y = 45 MPa`, HDT `55 °C` (`high_temp_resin`: HDT `100 °C`).

---

## 1. Resumen ejecutivo

| Caso | Solucionador / Malla | Carga y apoyos | Flecha máx. | Tensión von Mises | Factor de seguridad | Veredicto |
|---|---|---|---:|---:|---:|---|
| **1. `Hatch_Lid` (tapa)** | CalculiX `C3D10` (`45 658` nodos, `23 449` elem.) | `ΔP = 21 kPa` cara superior; fija en 10 taladros M3 | **`0,556 mm`** | **`11,34 MPa`** campo / `27,67 MPa` borde taladro | **`3,97`** campo / **`1,63`** pico local | **PASS** *(usar arandelas M3)* |
| **2. `Hull_Center` (casco)** | CalculiX `C3D10` (`33 254` nodos, `17 395` elem.) | `15 kPa` presión hidrostática + slamming exterior; fija en juntas `X = ±70 mm` | **`0,087 mm`** | **`1,95 MPa`** | **`23,12`** | **PASS** |
| **3. Térmico estacionario** | Red térmica 1D/compartimentos (`thermal_analysis.py`) | `9,4–15,0 W` (motor + ESC + electrónica) | — | Casco `21–39 °C`; `Motor_Mount` `58–94 °C` sin agua (`27–40 °C` con agua) | Margen `+15..+29 °C` casco; `+6..+42 °C` en `high_temp_resin` | **PASS condicional** *(ver notas)* |

---

## 2. FEA 3D — `Hatch_Lid` bajo `ΔP = 21 kPa` (peor caso de traslado por altitud)

Archivos reproducibles: `analysis/fea/run_hatch_lid_fea.py`, `analysis/fea/hatch_lid_results.json`.

- **Malla y equilibrio:** `23 449` elementos tetraédricos cuadráticos `C3D10` (`45 658` nodos), `1 020` nodos fijos en los 10 taladros M3 (`Ø3,4 mm`), `7 325` caras cargadas a `21 kPa`. Reacción total `F_z = 525,14 N` frente a carga teórica `525,51 N` (error de equilibrio `0,07 %`).
- **Desplazamiento máximo:** **`-0,5559 mm`** en el centro de la tapa `(0,76, 0,10, 76,0) mm` (frente a `0,43 mm` estimados con fórmula de placa simple sin perforaciones).
- **Tensiones von Mises:**
  - Campo de placa (lejos de singularidad de apoyo): **`11,34 MPa`** (**FS = `3,97`**).
  - Percentil 99 / 99,5: `12,40 MPa` / `14,95 MPa`.
  - Borde del respiradero `Ø12 mm`: **`4,09 MPa`** (**FS = `11,0`**).
  - Pico local en arista de taladro M3 (`28,1, -46,3, 78,0 mm`): **`27,67 MPa`** (**FS = `1,63`**).
- **Recomendación práctica:** Montar **arandelas planas M3 (inox A4 o nylon)** bajo las 10 cabezas de tornillo para distribuir el apoyo y reducir el pico local de tensión.

---

## 3. FEA 3D — `Hull_Center` bajo `15 kPa` (hidrostática + slamming)

Archivos reproducibles: `analysis/fea/run_hull_center_fea.py`, `analysis/fea/hull_center_results.json`.

- **Malla y equilibrio:** `17 395` elementos `C3D10` (`33 254` nodos), `1 268` nodos fijos en las caras de unión modular `X = ±70 mm`, `2 382` caras exteriores mojadas cargadas a `15 kPa` (`~1,5 m` de columna equivalente de agua). Reacción `F_z = -264,62 N`.
- **Desplazamiento máximo:** **`0,0873 mm`** (`u_z = 0,0852 mm` en fondo, `u_y = 0,0211 mm` en costado).
- **Tensión von Mises máxima:** **`1,946 MPa`** (`p99 = 1,27 MPa`) → **Factor de seguridad = `23,12`**.
- **Conclusión:** El casco de `2,8–3,0 mm` en `tough_resin` tiene rigidez y resistencia sobradas para operación recreativa en agua tranquila.

---

## 4. Balance térmico estacionario de compartimentos cerrados

Archivos reproducibles: `analysis/fea/thermal_analysis.py`, `analysis/fea/thermal_results.json`.

| Escenario | `Q_total` (W) | Aire casco (°C) | Pared casco seca / mojada (°C) | `Electronics_Box` aire / pared (°C) | Motor sin agua / con camisa agua (°C) | Margen `Motor_Mount` `HT100` / `Tough55` (sin agua) |
|---|---:|---:|---:|---:|---:|---:|
| **Crucero nominal** (agua 20 °C, aire 25 °C) | `9,4` | `27,8` | `26,1` / `21,2` | `39,7` / `33,8` | `57,8` / `27,2` | `+42,2 °C` / **`-2,8 °C`** |
| **Alta carga sin agua** (agua 20 °C, aire 25 °C) | `14,5` | `34,2` | `27,8` / `21,6` | `50,2` / `42,2` | `84,2` / `32,0` | `+15,8 °C` / **`-29,2 °C`** |
| **Verano extremo** (agua 28 °C, aire 35 °C) | `15,0` | `44,0` | `38,7` / `30,1` | `68,1` / `56,0` | `94,0` / `40,0` | `+6,0 °C` / **`-39,0 °C`** |

### Conclusiones térmicas clave
1. **Casco en `tough_resin` (HDT 55 °C):** Seguro en todos los escenarios (margen `+16,3 °C` a `+28,9 °C` gracias a la disipación directa al agua a través del fondo mojado).
2. **`Motor_Mount` DEBE imprimirse en `high_temp_resin` (HDT ≥ 100 °C)** — en `tough_resin` reblandecería incluso en crucero nominal si falla el flujo de refrigeración. Conectar la camisa de refrigeración líquida del motor SeaKing 2040 mantiene el motor en `27–40 °C`.
3. **`Electronics_Box` en verano extremo (35 °C ambiente):** Con el compartimento totalmente sellado, el aire interno puede alcanzar `~68 °C` y la pared `56 °C` (límite de `tough_resin`). Mantener el ESC fuera de `Electronics_Box` (ya aplicado en Rev B) y validar temperaturas en ensayo de banco.
