#!/usr/bin/env python3
"""Simulacion hidrostatica, curva de estabilidad intacta (GZ) y resistencia/potencia
hidrodinamica parametrica para el casco Barco-RC Rev B.

Usa biblioteca estandar de Python (y genera graficos PNG si matplotlib esta
disponible, o SVG nativo como respaldo).
"""

from __future__ import annotations

import json
import math
from pathlib import Path

# Constantes fisicas (agua dulce a ~20 C)
RHO_WATER = 998.0       # kg/m^3
NU_WATER = 1.004e-6     # m^2/s (viscosidad cinematica)
G = 9.80665             # m/s^2

# Geometria exterior del casco (mm) consistente con barco_rc.sc / Rev A.
# En Rev B Outer_Bow se ensancho a proa roma (±4.5 mm en Z=12..35, ±4.0 mm en Z=65);
# el efecto volumetrico en el extremo de proa es <0.3 % y se modela explicitamente.
SECTIONS_REV_A = [
    (-195.0, 0.292 * 130.0),
    (-130.0, 0.423 * 130.0),
    (0.0, 65.0),
    (120.0, 0.423 * 130.0),
    (195.0, 1.0),
]

SECTIONS_REV_B = [
    (-195.0, 0.292 * 130.0),
    (-130.0, 0.423 * 130.0),
    (0.0, 65.0),
    (120.0, 0.423 * 130.0),
    (195.0, 4.5),
]

# Volumen cerrado del loft CAD calibrado en Rev A (mm^3)
CAD_FULL_VOLUME_REV_A_MM3 = 2_214_754.908

# Cota de montaje de la PCB power_ctrl en Rev B (carriles internos Electronics_Box)
PCB_RAIL_Z_MM = 48.5
PCB_TOP_Z_MM = 50.1     # 48.5 + 1.6 mm espesor PCB
DECK_Z_MM = 65.0        # Altura de borda/cubierta exterior

# Desglose de masas Rev B (elemento, masa kg, x mm, z mm)
# Resina SLA: 713.26 g (10 cuerpos imprimibles sin tubos metalicos) + ~45 g epoxi/recubrimiento = 0.758 kg.
# Z_resina pasa de 34.0 mm (Rev A) a 35.5 mm por el incremento de masa en Hatch_Lid (+18.7 g a Z=76)
# y Electronics_Box (+10.5 g a Z=52).
MASS_REV_B_NOMINAL = [
    ("resina SLA (713.3 g) + epoxi/recubrimiento (45 g)", 0.758, 0.0, 35.5),
    ("bateria GEA332S30X6GT", 0.182, 26.0, 23.0),
    ("motor HW30419010", 0.073, -79.4, 28.0),
    ("ESC HW30302061", 0.034, -5.0, 48.0),
    ("servo 35086W", 0.029, -125.0, 39.0),
    ("ESP32-S3-WROOM-1-N8 + PCB power_ctrl", 0.045, 64.0, 49.0),
    ("eje, helice, timon (tubos metalicos)", 0.095, -155.0, 5.0),
    ("cables, XT60, fusible", 0.075, -20.0, 25.0),
    ("tornillos (10x M3 + insertos), junta, respiradero", 0.050, 0.0, 68.0),
]

MASS_MARGIN_FRAC = 0.10
_nominal_kg = sum(item[1] for item in MASS_REV_B_NOMINAL)
MASS_REV_B_DESIGN = MASS_REV_B_NOMINAL + [
    ("margen masa 10%", round(_nominal_kg * MASS_MARGIN_FRAC, 4), 0.0, 30.0),
]


def section_polygon(b: float) -> list[tuple[float, float]]:
    """Poligono (y, z) cerrado exterior en mm; orden antihorario (area > 0)."""
    return [
        (0.0, 0.0),
        (0.65 * b, 12.0),
        (b, 35.0),
        (0.95 * b, DECK_Z_MM),
        (-0.95 * b, DECK_Z_MM),
        (-b, 35.0),
        (-0.65 * b, 12.0),
    ]


def interp_b(x: float, sections: list[tuple[float, float]] = SECTIONS_REV_B) -> float:
    for (x0, b0), (x1, b1) in zip(sections, sections[1:]):
        if x0 <= x <= x1:
            return b0 + (b1 - b0) * (x - x0) / (x1 - x0)
    return sections[0][1] if x < sections[0][0] else sections[-1][1]


def clip_below(poly: list[tuple[float, float]], zmax: float) -> list[tuple[float, float]]:
    """Recorta un poligono 2D manteniendo la region z <= zmax (Sutherland-Hodgman)."""
    out: list[tuple[float, float]] = []
    n = len(poly)
    for i in range(n):
        p = poly[i]
        q = poly[(i + 1) % n]
        pin = p[1] <= zmax
        qin = q[1] <= zmax
        if pin:
            out.append(p)
        if pin != qin:
            dz = q[1] - p[1]
            if abs(dz) > 1e-12:
                t = (zmax - p[1]) / dz
                out.append((p[0] + t * (q[0] - p[0]), zmax))
    return out


def area_centroid(poly: list[tuple[float, float]]) -> tuple[float, float, float]:
    """Devuelve (area >= 0, cy, cz) de un poligono 2D."""
    if len(poly) < 3:
        return 0.0, 0.0, 0.0
    a2 = cy = cz = 0.0
    n = len(poly)
    for i in range(n):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % n]
        c = x0 * y1 - x1 * y0
        a2 += c
        cy += (x0 + x1) * c
        cz += (y0 + y1) * c
    a = 0.5 * a2
    if abs(a) < 1e-12:
        return 0.0, 0.0, 0.0
    return abs(a), cy / (6.0 * a), cz / (6.0 * a)


def width_at(poly: list[tuple[float, float]], z: float) -> float:
    ys: list[float] = []
    n = len(poly)
    for i in range(n):
        p = poly[i]
        q = poly[(i + 1) % n]
        if (p[1] <= z < q[1]) or (q[1] <= z < p[1]):
            t = (z - p[1]) / (q[1] - p[1])
            ys.append(p[0] + t * (q[0] - p[0]))
    return (max(ys) - min(ys)) if len(ys) >= 2 else 0.0


def wetted_girth(poly: list[tuple[float, float]], zmax: float) -> float:
    """Perimetro mojado de una seccion (excluyendo el segmento horizontal en z = zmax)."""
    clipped = clip_below(poly, zmax)
    if len(clipped) < 3:
        return 0.0
    girth = 0.0
    n = len(clipped)
    for i in range(n):
        p = clipped[i]
        q = clipped[(i + 1) % n]
        # Omitir la linea de flotacion (ambos puntos en z == zmax)
        if abs(p[1] - zmax) < 1e-6 and abs(q[1] - zmax) < 1e-6:
            continue
        girth += math.hypot(q[0] - p[0], q[1] - p[1])
    return girth


def rotate_poly_heel(poly: list[tuple[float, float]], phi_rad: float) -> list[tuple[float, float]]:
    """Transforma (y, z) cuerpo -> (y_e, z_e) tierra para escora phi_rad a estribor (+y baja)."""
    c = math.cos(phi_rad)
    s = math.sin(phi_rad)
    return [(y * c + z * s, -y * s + z * c) for (y, z) in poly]


def compute_volume_calibration(n: int = 390) -> tuple[float, float]:
    """Calcula el factor de calibracion CAD (Rev A) y el volumen total Rev B."""
    xs = [SECTIONS_REV_A[0][0] + i * (SECTIONS_REV_A[-1][0] - SECTIONS_REV_A[0][0]) / n for i in range(n + 1)]
    a_rev_a = [area_centroid(section_polygon(interp_b(x, SECTIONS_REV_A)))[0] for x in xs]
    a_rev_b = [area_centroid(section_polygon(interp_b(x, SECTIONS_REV_B)))[0] for x in xs]
    v_lin_a = sum(0.5 * (a0 + a1) * (x1 - x0) for x0, x1, a0, a1 in zip(xs, xs[1:], a_rev_a, a_rev_a[1:]))
    v_lin_b = sum(0.5 * (a0 + a1) * (x1 - x0) for x0, x1, a0, a1 in zip(xs, xs[1:], a_rev_b, a_rev_b[1:]))
    scale = CAD_FULL_VOLUME_REV_A_MM3 / v_lin_a
    full_vol_b = v_lin_b * scale
    return scale, full_vol_b


SCALE_CAD, FULL_VOLUME_REV_B_MM3 = compute_volume_calibration(n=390)


def mass_properties(items: list[tuple[str, float, float, float]]) -> dict:
    m = sum(x[1] for x in items)
    xcg = sum(x[1] * x[2] for x in items) / m
    zcg = sum(x[1] * x[3] for x in items) / m
    return {"total_kg": m, "LCG_mm": xcg, "KG_mm": zcg, "items": items}


def hydro_upright(draft_mm: float, n: int = 780) -> dict:
    """Hidrostatica completa en condicion adrizada (calado uniforme) para casco Rev B."""
    x_min, x_max = SECTIONS_REV_B[0][0], SECTIONS_REV_B[-1][0]
    xs = [x_min + i * (x_max - x_min) / n for i in range(n + 1)]

    rows = []
    for x in xs:
        b = interp_b(x, SECTIONS_REV_B)
        poly = section_polygon(b)
        a, _, zc = area_centroid(clip_below(poly, draft_mm))
        w = width_at(poly, min(draft_mm, DECK_Z_MM - 1e-3))
        girth = wetted_girth(poly, draft_mm)
        rows.append((x, a, zc, w, girth, b))

    vol = mx = mz = it = awp = m_awp_x = s_wet_mm2 = 0.0
    b_wl_max = 0.0
    x_wl_vals = []

    for r0, r1 in zip(rows, rows[1:]):
        x0, a0, z0, w0, g0, b0 = r0
        x1, a1, z1, w1, g1, b1 = r1
        dx = x1 - x0
        xm = 0.5 * (x0 + x1)

        dv = 0.5 * (a0 + a1) * dx * SCALE_CAD
        vol += dv
        mx += dv * xm
        if a0 + a1 > 1e-12:
            mz += dv * (a0 * z0 + a1 * z1) / (a0 + a1)

        # Momento de inercia transversal y area de flotacion
        da_wp = 0.5 * (w0 + w1) * dx * math.sqrt(SCALE_CAD)
        awp += da_wp
        m_awp_x += da_wp * xm
        it += ((w0**3 + w1**3) / 24.0) * dx * SCALE_CAD

        # Superficie mojada con correccion por pendiente longitudinal db/dx
        db_dx = (b1 - b0) / dx
        slope_factor = math.sqrt(1.0 + (0.85 * db_dx) ** 2)
        s_wet_mm2 += 0.5 * (g0 + g1) * dx * slope_factor * math.sqrt(SCALE_CAD)

        if w0 > 1e-3 or w1 > 1e-3:
            x_wl_vals.append(x0)
            x_wl_vals.append(x1)
            b_wl_max = max(b_wl_max, w0, w1)

    lcf = m_awp_x / awp if awp > 1e-12 else 0.0
    # Momento de inercia longitudinal respecto al LCF
    il = 0.0
    for r0, r1 in zip(rows, rows[1:]):
        x0, _, _, w0, _, _ = r0
        x1, _, _, w1, _, _ = r1
        dx = x1 - x0
        xm = 0.5 * (x0 + x1)
        da_wp = 0.5 * (w0 + w1) * dx * math.sqrt(SCALE_CAD)
        il += da_wp * (xm - lcf) ** 2

    lwl_mm = (max(x_wl_vals) - min(x_wl_vals)) if x_wl_vals else 0.0
    cb = vol / (lwl_mm * b_wl_max * draft_mm) if (lwl_mm * b_wl_max * draft_mm) > 1e-9 else 0.0

    return {
        "draft_mm": draft_mm,
        "freeboard_mm": DECK_Z_MM - draft_mm,
        "volume_mm3": vol,
        "mass_kg": vol / 1e9 * RHO_WATER,
        "LCB_mm": mx / vol if vol > 1e-12 else 0.0,
        "KB_mm": mz / vol if vol > 1e-12 else 0.0,
        "LCF_mm": lcf,
        "A_waterplane_mm2": awp,
        "I_waterplane_T_mm4": it,
        "I_waterplane_L_mm4": il,
        "BM_mm": it / vol if vol > 1e-12 else 0.0,
        "BM_L_mm": il / vol if vol > 1e-12 else 0.0,
        "L_wl_mm": lwl_mm,
        "B_wl_mm": b_wl_max,
        "C_B": cb,
        "wetted_surface_mm2": s_wet_mm2,
        "wetted_surface_m2": s_wet_mm2 / 1e6,
        "full_volume_mm3": FULL_VOLUME_REV_B_MM3,
        "reserve_buoyancy_pct": 100.0 * (FULL_VOLUME_REV_B_MM3 / vol - 1.0) if vol > 1e-12 else 0.0,
    }


def solve_draft(target_kg: float, n: int = 780) -> dict:
    lo, hi = 0.1, DECK_Z_MM
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if hydro_upright(mid, n=n)["mass_kg"] < target_kg:
            lo = mid
        else:
            hi = mid
    return hydro_upright(0.5 * (lo + hi), n=n)


def hydro_heeled(phi_deg: float, z_wl: float, n: int = 260) -> tuple[float, float, float]:
    """Integra volumen sumergido y centro de carena en ejes tierra (Y_B_e, Z_B_e) para escora phi_deg."""
    phi = math.radians(phi_deg)
    x_min, x_max = SECTIONS_REV_B[0][0], SECTIONS_REV_B[-1][0]
    dx = (x_max - x_min) / n

    areas = []
    ys = []
    zs = []
    for i in range(n + 1):
        x = x_min + i * dx
        poly_e = rotate_poly_heel(section_polygon(interp_b(x, SECTIONS_REV_B)), phi)
        a, cy, cz = area_centroid(clip_below(poly_e, z_wl))
        areas.append(a)
        ys.append(cy)
        zs.append(cz)

    vol = my = mz = 0.0
    for i in range(n):
        a0, a1 = areas[i], areas[i + 1]
        dv = 0.5 * (a0 + a1) * dx * SCALE_CAD
        vol += dv
        if a0 + a1 > 1e-12:
            my += dv * (a0 * ys[i] + a1 * ys[i + 1]) / (a0 + a1)
            mz += dv * (a0 * zs[i] + a1 * zs[i + 1]) / (a0 + a1)

    if vol < 1e-12:
        return 0.0, 0.0, 0.0
    return vol, my / vol, mz / vol


def compute_gz_at_angle(phi_deg: float, target_vol_mm3: float, kg_mm: float, n: int = 260) -> dict:
    """Encuentra el plano de flotacion z_wl a desplazamiento constante y calcula GZ(phi)."""
    phi = math.radians(phi_deg)
    # Rango de z_wl en coordenadas tierra que cubre cualquier seccion rotada
    lo, hi = -100.0, 100.0
    for _ in range(50):
        mid = 0.5 * (lo + hi)
        v, _, _ = hydro_heeled(phi_deg, mid, n=n)
        if v < target_vol_mm3:
            lo = mid
        else:
            hi = mid
    z_wl = 0.5 * (lo + hi)
    vol, yb_e, zb_e = hydro_heeled(phi_deg, z_wl, n=n)
    yg_e = kg_mm * math.sin(phi)
    gz_mm = yb_e - yg_e

    # Altura de la borda de estribor en cuaderna maestra (b = 65 mm) respecto a la flotacion
    b_mid = 65.0
    z_e_deck_edge = -(0.95 * b_mid) * math.sin(phi) + DECK_Z_MM * math.cos(phi)
    deck_margin_mm = z_e_deck_edge - z_wl

    return {
        "heel_deg": phi_deg,
        "z_wl_e_mm": z_wl,
        "volume_mm3": vol,
        "Y_B_e_mm": yb_e,
        "Z_B_e_mm": zb_e,
        "Y_G_e_mm": yg_e,
        "GZ_mm": gz_mm,
        "deck_edge_margin_mm": deck_margin_mm,
    }


def compute_stability_curve(target_vol_mm3: float, total_kg: float, kg_mm: float) -> dict:
    """Curva GZ de 0 a 90 deg (pasos de 5 deg) + busqueda fina de metricas clave."""
    curve = []
    for deg in range(0, 95, 5):
        pt = compute_gz_at_angle(float(deg), target_vol_mm3, kg_mm, n=260)
        pt["righting_moment_Nm"] = total_kg * G * (pt["GZ_mm"] / 1000.0)
        curve.append(pt)

    # 1. Angulo de inmersion de borda (deck_edge_margin_mm == 0)
    deck_imm_deg = None
    for p0, p1 in zip(curve, curve[1:]):
        if p0["deck_edge_margin_mm"] >= 0.0 >= p1["deck_edge_margin_mm"]:
            lo, hi = p0["heel_deg"], p1["heel_deg"]
            for _ in range(30):
                mid = 0.5 * (lo + hi)
                if compute_gz_at_angle(mid, target_vol_mm3, kg_mm, n=260)["deck_edge_margin_mm"] > 0.0:
                    lo = mid
                else:
                    hi = mid
            deck_imm_deg = 0.5 * (lo + hi)
            break

    # 2. Maximo GZ y su angulo (busqueda fina alrededor del pico)
    best_coarse = max(curve, key=lambda p: p["GZ_mm"])
    lo_peak = max(0.0, best_coarse["heel_deg"] - 5.0)
    hi_peak = min(90.0, best_coarse["heel_deg"] + 5.0)
    # Busqueda de seccion aurea
    gr = (math.sqrt(5.0) - 1.0) / 2.0
    a, b = lo_peak, hi_peak
    for _ in range(25):
        c = b - gr * (b - a)
        d = a + gr * (b - a)
        if compute_gz_at_angle(c, target_vol_mm3, kg_mm, n=260)["GZ_mm"] > compute_gz_at_angle(d, target_vol_mm3, kg_mm, n=260)["GZ_mm"]:
            b = d
        else:
            a = c
    phi_max_gz = 0.5 * (a + b)
    max_gz_pt = compute_gz_at_angle(phi_max_gz, target_vol_mm3, kg_mm, n=260)

    # 3. Angulo de estabilidad nula (AVS): barrer hasta 180 deg para hallar cruce por cero
    avs_deg = None
    prev_deg = 90.0
    prev_gz = curve[-1]["GZ_mm"]
    # Primero comprobar si ya cruzo antes de 90 deg
    for p0, p1 in zip(curve[1:], curve[2:]):
        if p0["GZ_mm"] > 0.0 >= p1["GZ_mm"]:
            lo, hi = p0["heel_deg"], p1["heel_deg"]
            for _ in range(30):
                mid = 0.5 * (lo + hi)
                if compute_gz_at_angle(mid, target_vol_mm3, kg_mm, n=260)["GZ_mm"] > 0.0:
                    lo = mid
                else:
                    hi = mid
            avs_deg = 0.5 * (lo + hi)
            break

    if avs_deg is None:
        for deg in range(95, 185, 5):
            gz_val = compute_gz_at_angle(float(deg), target_vol_mm3, kg_mm, n=260)["GZ_mm"]
            if prev_gz > 0.0 >= gz_val:
                lo, hi = prev_deg, float(deg)
                for _ in range(30):
                    mid = 0.5 * (lo + hi)
                    if compute_gz_at_angle(mid, target_vol_mm3, kg_mm, n=260)["GZ_mm"] > 0.0:
                        lo = mid
                    else:
                        hi = mid
                avs_deg = 0.5 * (lo + hi)
                break
            prev_deg, prev_gz = float(deg), gz_val

    pt_15 = next(p for p in curve if abs(p["heel_deg"] - 15.0) < 1e-6)
    pt_30 = next(p for p in curve if abs(p["heel_deg"] - 30.0) < 1e-6)

    return {
        "curve_0_to_90_deg": curve,
        "max_GZ_mm": max_gz_pt["GZ_mm"],
        "angle_max_GZ_deg": phi_max_gz,
        "deck_edge_immersion_deg": deck_imm_deg,
        "angle_vanishing_stability_deg": avs_deg,
        "GZ_15_deg_mm": pt_15["GZ_mm"],
        "righting_moment_15_deg_Nm": pt_15["righting_moment_Nm"],
        "GZ_30_deg_mm": pt_30["GZ_mm"],
        "righting_moment_30_deg_Nm": pt_30["righting_moment_Nm"],
    }


def cr_hard_chine(fr: float) -> float:
    """Coeficiente empirico de resistencia residual/por olas Cr(Fr) para casco
    hard-chine corto de espejo ancho (L_wl ~ 0.39 m, L/B ~ 3.1, L/V^(1/3) ~ 3.4).

    Modela:
    - Crecimiento suave en regimen de desplazamiento (Fr < 0.35),
    - Joroba principal de olas cerca de velocidad de casco (Fr ~ 0.50-0.60),
    - Transicion a semi-planeo y planeo (Fr > 0.8) donde la sustentacion dinamica
      reduce Cr relativo a la presion dinamica mientras persiste resistencia inducida
      y de espejo.
    """
    # Joroba principal de olas centrada en Fr = 0.54
    hump = 0.025 * math.exp(-((fr - 0.54) / 0.22) ** 2)
    # Componente de espejo/semi-planeo/sustentacion inducida que satura y decae suavemente
    transom_planing = 0.0155 * (1.0 - math.exp(-(fr / 0.45) ** 2.2)) / (1.0 + 0.14 * max(0.0, fr - 0.65) ** 1.3)
    return hump + transom_planing


def compute_resistance_sweep(
    s_wet_m2: float,
    l_wl_m: float,
    form_factor_k: float = 0.20,
    c_app: float = 0.0015,
    eta_prop: float = 0.50,
    eta_motor_esc: float = 0.72,
    v_bat: float = 7.4,
    cap_ah: float = 3.3,
    usable_frac: float = 0.80,
    soh_aged: float = 0.80,
    i_logic_a: float = 0.0784,
) -> dict:
    """Barrido parametrico de resistencia, potencia, corriente y autonomia de 0.5 a 3.5 m/s."""
    rows = []
    usable_ah_new = cap_ah * usable_frac
    usable_ah_soh80 = usable_ah_new * soh_aged

    # Pasos exactos de 0.25 m/s desde 0.50 hasta 3.50 m/s
    for idx in range(13):
        v = 0.50 + 0.25 * idx
        re = v * l_wl_m / NU_WATER
        fr = v / math.sqrt(G * l_wl_m)
        cf = 0.075 / (math.log10(re) - 2.0) ** 2
        cr = cr_hard_chine(fr)
        ct = (1.0 + form_factor_k) * cf + cr + c_app

        # En regimen de planeo (Fr > 1.0) la superficie mojada efectiva se reduce moderadamente
        s_eff = s_wet_m2 * (1.0 - 0.12 * min(1.0, max(0.0, (fr - 1.0) / 0.8)))

        q = 0.5 * RHO_WATER * (v ** 2)
        r_f = q * s_eff * (1.0 + form_factor_k) * cf
        r_r = q * s_eff * cr
        r_app = q * s_eff * c_app
        r_t = r_f + r_r + r_app

        p_e = r_t * v
        p_shaft = p_e / eta_prop
        p_elec_prop = p_shaft / eta_motor_esc
        i_prop = p_elec_prop / v_bat
        i_total = i_prop + i_logic_a
        p_bat_total = i_total * v_bat

        rt_new_min = 60.0 * usable_ah_new / i_total
        rt_soh80_min = 60.0 * usable_ah_soh80 / i_total

        regime = (
            "desplazamiento" if fr < 0.40 else
            "joroba de olas" if fr < 0.65 else
            "semi-planeo" if fr < 1.15 else
            "planeo"
        )

        rows.append({
            "speed_m_s": round(v, 2),
            "speed_knots": round(v * 1.943844, 2),
            "Re": re,
            "Fr": fr,
            "regime": regime,
            "S_eff_m2": s_eff,
            "Cf": cf,
            "Cr": cr,
            "C_app": c_app,
            "Ct": ct,
            "R_friction_N": r_f,
            "R_residuary_N": r_r,
            "R_appendage_N": r_app,
            "R_total_N": r_t,
            "P_effective_W": p_e,
            "P_shaft_W": p_shaft,
            "P_battery_total_W": p_bat_total,
            "I_propulsion_A": i_prop,
            "I_total_A": i_total,
            "runtime_new_min": rt_new_min,
            "runtime_SOH80_min": rt_soh80_min,
        })

    # Encontrar velocidad optima de crucero para >= 30 min (SOH 80 %) y <= 4.0 A
    eligible_4a = [r for r in rows if r["I_total_A"] <= 4.0 and r["runtime_SOH80_min"] >= 30.0]
    optimal_cruise = max(eligible_4a, key=lambda r: r["speed_m_s"]) if eligible_4a else None

    # Interpolacion exacta para I_total = 4.0 A y para runtime_SOH80 = 30.0 min
    def interp_speed_at_current(target_i: float) -> float | None:
        for r0, r1 in zip(rows, rows[1:]):
            if r0["I_total_A"] <= target_i <= r1["I_total_A"]:
                t = (target_i - r0["I_total_A"]) / (r1["I_total_A"] - r0["I_total_A"])
                return r0["speed_m_s"] + t * (r1["speed_m_s"] - r0["speed_m_s"])
        return None

    v_at_4a = interp_speed_at_current(4.0)
    i_limit_30min_soh80 = 60.0 * usable_ah_soh80 / 30.0  # 4.224 A
    v_at_30min_soh80 = interp_speed_at_current(i_limit_30min_soh80)

    return {
        "assumptions": {
            "rho_kg_m3": RHO_WATER,
            "nu_m2_s": NU_WATER,
            "L_wl_m": l_wl_m,
            "S_wet_upright_m2": s_wet_m2,
            "form_factor_1_plus_k": 1.0 + form_factor_k,
            "C_appendage": c_app,
            "eta_prop": eta_prop,
            "eta_motor_esc": eta_motor_esc,
            "eta_total": eta_prop * eta_motor_esc,
            "V_battery_V": v_bat,
            "capacity_Ah": cap_ah,
            "usable_fraction": usable_frac,
            "SOH_aged": soh_aged,
            "I_logic_A": i_logic_a,
        },
        "sweep": rows,
        "optimal_cruise_grid_point": optimal_cruise,
        "speed_at_4A_m_s": v_at_4a,
        "speed_at_30min_SOH80_m_s": v_at_30min_soh80,
    }


def try_generate_plots(out_dir: Path, stability: dict, hydro_sweep: dict) -> list[str]:
    """Genera graficos PNG (matplotlib) o SVG (stdlib) de la curva GZ y potencia/autonomia."""
    generated: list[str] = []
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        # 1. Curva GZ
        angles = [p["heel_deg"] for p in stability["curve_0_to_90_deg"]]
        gzs = [p["GZ_mm"] for p in stability["curve_0_to_90_deg"]]
        fig, ax = plt.subplots(figsize=(7.5, 4.5), dpi=150)
        ax.plot(angles, gzs, "o-", color="#0b5394", linewidth=2.0, markersize=4.5, label="GZ (Rev B, +10% margen)")
        ax.axhline(0, color="#444444", linewidth=0.8)
        if stability["deck_edge_immersion_deg"] is not None:
            ax.axvline(stability["deck_edge_immersion_deg"], color="#e69138", linestyle="--",
                       label=f"Inmersion borda ({stability['deck_edge_immersion_deg']:.1f}°)")
        ax.plot(stability["angle_max_GZ_deg"], stability["max_GZ_mm"], "s", color="#cc0000", markersize=7,
                label=f"GZ max = {stability['max_GZ_mm']:.1f} mm @ {stability['angle_max_GZ_deg']:.1f}°")
        ax.set_title("Curva de Estabilidad Intacta (GZ) — Barco-RC Rev B")
        ax.set_xlabel("Angulo de escora (grados)")
        ax.set_ylabel("Brazo adrizante GZ (mm)")
        ax.set_xlim(0, 90)
        ax.grid(True, alpha=0.35)
        ax.legend(loc="best", fontsize=8.5)
        fig.tight_layout()
        p1 = out_dir / "curva_gz_rev_b.png"
        fig.savefig(p1)
        plt.close(fig)
        generated.append(str(p1))

        # 2. Corriente y autonomia vs velocidad
        sp = [r["speed_m_s"] for r in hydro_sweep["sweep"]]
        itot = [r["I_total_A"] for r in hydro_sweep["sweep"]]
        rt_new = [r["runtime_new_min"] for r in hydro_sweep["sweep"]]
        rt_soh = [r["runtime_SOH80_min"] for r in hydro_sweep["sweep"]]

        fig, ax1 = plt.subplots(figsize=(7.5, 4.5), dpi=150)
        l1 = ax1.plot(sp, itot, "o-", color="#cc0000", linewidth=2.0, label="Corriente total (A)")
        ax1.axhline(4.0, color="#cc0000", linestyle=":", linewidth=1.2, label="Limite objetivo 4.0 A")
        ax1.set_xlabel("Velocidad (m/s)")
        ax1.set_ylabel("Corriente de bateria a 7.4 V (A)", color="#cc0000")
        ax1.tick_params(axis="y", labelcolor="#cc0000")
        ax1.set_ylim(0, max(itot) * 1.1)
        ax1.grid(True, alpha=0.35)

        ax2 = ax1.twinx()
        l2 = ax2.plot(sp, rt_new, "s--", color="#38761d", linewidth=1.6, label="Autonomia nueva (min)")
        l3 = ax2.plot(sp, rt_soh, "^-", color="#0b5394", linewidth=2.0, label="Autonomia SOH 80% (min)")
        ax2.axhline(30.0, color="#0b5394", linestyle="--", linewidth=1.1, label="Objetivo 30 min")
        ax2.set_ylabel("Autonomia usable 80% (min)", color="#0b5394")
        ax2.tick_params(axis="y", labelcolor="#0b5394")
        ax2.set_ylim(0, min(150, max(rt_soh) * 1.15))

        lines = l1 + l2 + l3
        labels = [l.get_label() for l in lines]
        ax1.legend(lines, labels, loc="upper center", fontsize=8.5)
        ax1.set_title("Corriente y Autonomia vs Velocidad — Barco-RC Rev B")
        fig.tight_layout()
        p2 = out_dir / "potencia_autonomia_rev_b.png"
        fig.savefig(p2)
        plt.close(fig)
        generated.append(str(p2))
    except Exception:
        # Respaldo SVG puro en biblioteca estandar si matplotlib no esta disponible
        def make_gz_svg() -> str:
            angles = [p["heel_deg"] for p in stability["curve_0_to_90_deg"]]
            gzs = [p["GZ_mm"] for p in stability["curve_0_to_90_deg"]]
            w, h = 720, 420
            pl, pr, pt, pb = 65, 30, 45, 55
            pw, ph = w - pl - pr, h - pt - pb
            min_y = min(0.0, min(gzs) * 1.1)
            max_y = max(max(gzs) * 1.18, 5.0)
            def sx(a: float) -> float: return pl + (a / 90.0) * pw
            def sy(g: float) -> float: return pt + ph - ((g - min_y) / (max_y - min_y)) * ph
            pts = " ".join(f"{sx(a):.1f},{sy(g):.1f}" for a, g in zip(angles, gzs))
            grid = []
            for a in range(0, 95, 15):
                x = sx(a)
                grid.append(f'<line x1="{x:.1f}" y1="{pt}" x2="{x:.1f}" y2="{pt+ph}" stroke="#e2e8f0"/>')
                grid.append(f'<text x="{x:.1f}" y="{pt+ph+18}" text-anchor="middle" font-size="11" fill="#334155">{a}°</text>')
            step_y = 5.0 if max_y <= 30 else 10.0
            y_val = math.floor(min_y / step_y) * step_y
            while y_val <= max_y + 1e-6:
                y = sy(y_val)
                grid.append(f'<line x1="{pl}" y1="{y:.1f}" x2="{pl+pw}" y2="{y:.1f}" stroke="#e2e8f0"/>')
                grid.append(f'<text x="{pl-8}" y="{y+4:.1f}" text-anchor="end" font-size="11" fill="#334155">{y_val:.0f}</text>')
                y_val += step_y
            y0 = sy(0.0)
            imm_x = sx(stability["deck_edge_immersion_deg"]) if stability["deck_edge_immersion_deg"] is not None else None
            imm_line = (
                f'<line x1="{imm_x:.1f}" y1="{pt}" x2="{imm_x:.1f}" y2="{pt+ph}" stroke="#d97706" stroke-dasharray="5,4" stroke-width="1.5"/>'
                f'<text x="{imm_x+5:.1f}" y="{pt+16}" font-size="11" fill="#b45309">Inmersion borda ({stability["deck_edge_immersion_deg"]:.1f}°)</text>'
            ) if imm_x is not None else ""
            mx_x, mx_y = sx(stability["angle_max_GZ_deg"]), sy(stability["max_GZ_mm"])
            dots = "\n".join(f'<circle cx="{sx(a):.1f}" cy="{sy(g):.1f}" r="3" fill="#0b5394"/>' for a, g in zip(angles, gzs))
            return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" font-family="Segoe UI, Arial, sans-serif">
  <rect width="100%" height="100%" fill="#ffffff"/>
  <text x="{w/2:.1f}" y="26" text-anchor="middle" font-size="15" font-weight="bold" fill="#0f172a">Curva de Estabilidad Intacta (GZ) — Barco-RC Rev B (+10% margen)</text>
  {"".join(grid)}
  <line x1="{pl}" y1="{y0:.1f}" x2="{pl+pw}" y2="{y0:.1f}" stroke="#475569" stroke-width="1.2"/>
  <line x1="{pl}" y1="{pt}" x2="{pl}" y2="{pt+ph}" stroke="#334155" stroke-width="1.5"/>
  <line x1="{pl}" y1="{pt+ph}" x2="{pl+pw}" y2="{pt+ph}" stroke="#334155" stroke-width="1.5"/>
  {imm_line}
  <polyline fill="none" stroke="#0b5394" stroke-width="2.5" points="{pts}"/>
  {dots}
  <circle cx="{mx_x:.1f}" cy="{mx_y:.1f}" r="5" fill="#dc2626"/>
  <text x="{mx_x+8:.1f}" y="{mx_y-6:.1f}" font-size="11" font-weight="bold" fill="#b91c1c">GZ max = {stability["max_GZ_mm"]:.1f} mm @ {stability["angle_max_GZ_deg"]:.1f}°</text>
  <text x="{pl+pw/2:.1f}" y="{h-12}" text-anchor="middle" font-size="12" fill="#1e293b">Angulo de escora (grados)</text>
  <text x="18" y="{pt+ph/2:.1f}" text-anchor="middle" font-size="12" fill="#1e293b" transform="rotate(-90 18 {pt+ph/2:.1f})">Brazo adrizante GZ (mm)</text>
</svg>'''

        def make_power_svg() -> str:
            sp = [r["speed_m_s"] for r in hydro_sweep["sweep"]]
            itot = [r["I_total_A"] for r in hydro_sweep["sweep"]]
            rt_soh = [min(r["runtime_SOH80_min"], 120.0) for r in hydro_sweep["sweep"]]
            w, h = 720, 420
            pl, pr, pt, pb = 65, 65, 45, 55
            pw, ph = w - pl - pr, h - pt - pb
            max_i = max(max(itot) * 1.15, 6.0)
            max_rt = 120.0
            def sx(v: float) -> float: return pl + ((v - 0.5) / 3.0) * pw
            def sy_i(val: float) -> float: return pt + ph - (val / max_i) * ph
            def sy_r(val: float) -> float: return pt + ph - (val / max_rt) * ph
            pts_i = " ".join(f"{sx(v):.1f},{sy_i(i):.1f}" for v, i in zip(sp, itot))
            pts_r = " ".join(f"{sx(v):.1f},{sy_r(r):.1f}" for v, r in zip(sp, rt_soh))
            grid = []
            for k in range(7):
                v = 0.5 + 0.5 * k
                x = sx(v)
                grid.append(f'<line x1="{x:.1f}" y1="{pt}" x2="{x:.1f}" y2="{pt+ph}" stroke="#e2e8f0"/>')
                grid.append(f'<text x="{x:.1f}" y="{pt+ph+18}" text-anchor="middle" font-size="11" fill="#334155">{v:.1f}</text>')
            for k in range(0, int(max_i) + 2, 2):
                if k <= max_i:
                    y = sy_i(k)
                    grid.append(f'<line x1="{pl}" y1="{y:.1f}" x2="{pl+pw}" y2="{y:.1f}" stroke="#e2e8f0"/>')
                    grid.append(f'<text x="{pl-8}" y="{y+4:.1f}" text-anchor="end" font-size="11" fill="#b91c1c">{k} A</text>')
            for rt_tick in (0, 30, 60, 90, 120):
                y = sy_r(rt_tick)
                grid.append(f'<text x="{pl+pw+8}" y="{y+4:.1f}" text-anchor="start" font-size="11" fill="#0b5394">{rt_tick} m</text>')
            y_4a = sy_i(4.0)
            y_30m = sy_r(30.0)
            return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" font-family="Segoe UI, Arial, sans-serif">
  <rect width="100%" height="100%" fill="#ffffff"/>
  <text x="{w/2:.1f}" y="26" text-anchor="middle" font-size="15" font-weight="bold" fill="#0f172a">Corriente (7.4 V) y Autonomia (SOH 80%) vs Velocidad — Rev B</text>
  {"".join(grid)}
  <line x1="{pl}" y1="{y_4a:.1f}" x2="{pl+pw}" y2="{y_4a:.1f}" stroke="#dc2626" stroke-dasharray="4,4" stroke-width="1.2"/>
  <text x="{pl+6}" y="{y_4a-5:.1f}" font-size="10.5" fill="#b91c1c">Limite 4.0 A</text>
  <line x1="{pl}" y1="{y_30m:.1f}" x2="{pl+pw}" y2="{y_30m:.1f}" stroke="#0b5394" stroke-dasharray="4,4" stroke-width="1.2"/>
  <text x="{pl+pw-95}" y="{y_30m-5:.1f}" font-size="10.5" fill="#0b5394">Objetivo 30 min</text>
  <line x1="{pl}" y1="{pt}" x2="{pl}" y2="{pt+ph}" stroke="#334155" stroke-width="1.5"/>
  <line x1="{pl+pw}" y1="{pt}" x2="{pl+pw}" y2="{pt+ph}" stroke="#334155" stroke-width="1.5"/>
  <line x1="{pl}" y1="{pt+ph}" x2="{pl+pw}" y2="{pt+ph}" stroke="#334155" stroke-width="1.5"/>
  <polyline fill="none" stroke="#dc2626" stroke-width="2.5" points="{pts_i}"/>
  <polyline fill="none" stroke="#0b5394" stroke-width="2.5" points="{pts_r}"/>
  <text x="{pl+pw/2:.1f}" y="{h-12}" text-anchor="middle" font-size="12" fill="#1e293b">Velocidad (m/s)</text>
  <text x="16" y="{pt+ph/2:.1f}" text-anchor="middle" font-size="12" fill="#b91c1c" transform="rotate(-90 16 {pt+ph/2:.1f})">Corriente total bateria (A)</text>
  <text x="{w-14}" y="{pt+ph/2:.1f}" text-anchor="middle" font-size="12" fill="#0b5394" transform="rotate(90 {w-14} {pt+ph/2:.1f})">Autonomia SOH 80% (min, topada a 120)</text>
</svg>'''

        p1 = out_dir / "curva_gz_rev_b.svg"
        p1.write_text(make_gz_svg(), encoding="utf-8")
        generated.append(str(p1))
        p2 = out_dir / "potencia_autonomia_rev_b.svg"
        p2.write_text(make_power_svg(), encoding="utf-8")
        generated.append(str(p2))
    return generated


def main() -> None:
    repo_root = Path(__file__).resolve().parent.parent
    out_json = repo_root / "analysis" / "resultados_hidro_rev_b.json"

    # Cargar Rev A para comparativa directa
    rev_a_path = repo_root / "analysis" / "resultados_rev_a.json"
    rev_a = json.loads(rev_a_path.read_text(encoding="utf-8-sig")) if rev_a_path.exists() else None

    # 1. Hidrostatica Rev B (con margen 10 % = condicion de diseno, y nominal sin margen)
    m_design = mass_properties(MASS_REV_B_DESIGN)
    m_nominal = mass_properties(MASS_REV_B_NOMINAL)

    h_design = solve_draft(m_design["total_kg"])
    h_nominal = solve_draft(m_nominal["total_kg"])

    for m_dict, h_dict in [(m_design, h_design), (m_nominal, h_nominal)]:
        gm = h_dict["KB_mm"] + h_dict["BM_mm"] - m_dict["KG_mm"]
        gm_l = h_dict["KB_mm"] + h_dict["BM_L_mm"] - m_dict["KG_mm"]
        trim_arm = m_dict["LCG_mm"] - h_dict["LCB_mm"]
        # Convencion: LCG > LCB (trim_arm > 0) -> asiento apopante negativo / aproante positivo (+ = proa abajo)
        trim_deg = math.degrees(math.atan2(trim_arm, gm_l))
        h_dict["GM_mm"] = gm
        h_dict["GM_L_mm"] = gm_l
        h_dict["trim_arm_LCG_minus_LCB_mm"] = trim_arm
        h_dict["static_trim_deg_bow_down_pos"] = trim_deg
        h_dict["pcb_rail_clearance_above_wl_mm"] = PCB_RAIL_Z_MM - h_dict["draft_mm"]
        h_dict["pcb_top_clearance_above_wl_mm"] = PCB_TOP_Z_MM - h_dict["draft_mm"]

    # 2. Curva de estabilidad intacta (GZ vs escora 0..90 deg) en condicion de diseno (+10% margen)
    stability = compute_stability_curve(
        target_vol_mm3=h_design["volume_mm3"],
        total_kg=m_design["total_kg"],
        kg_mm=m_design["KG_mm"],
    )

    # 3. Barrido hidrodinamico resistencia / potencia / autonomia (0.5 a 3.5 m/s)
    hydro_sweep = compute_resistance_sweep(
        s_wet_m2=h_design["wetted_surface_m2"],
        l_wl_m=h_design["L_wl_mm"] / 1000.0,
    )

    # 4. Graficos opcionales
    plots = try_generate_plots(repo_root / "analysis", stability, hydro_sweep)

    comparison = {}
    if rev_a is not None:
        comparison = {
            "mass_delta_kg": m_design["total_kg"] - rev_a["mass"]["total_kg"],
            "LCG_delta_mm": m_design["LCG_mm"] - rev_a["mass"]["LCG_mm"],
            "KG_delta_mm": m_design["KG_mm"] - rev_a["mass"]["KG_mm"],
            "draft_delta_mm": h_design["draft_mm"] - rev_a["hydrostatics"]["draft_mm"],
            "freeboard_delta_mm": h_design["freeboard_mm"] - rev_a["hydrostatics"]["freeboard_mm"],
            "GM_delta_mm": h_design["GM_mm"] - rev_a["hydrostatics"]["GM_mm"],
            "reserve_buoyancy_delta_pct": h_design["reserve_buoyancy_pct"] - rev_a["hydrostatics"]["reserve_buoyancy_pct"],
            "trim_arm_delta_mm": h_design["trim_arm_LCG_minus_LCB_mm"] - rev_a["hydrostatics"]["trim_arm_LCG_minus_LCB_mm"],
        }

    result = {
        "revision": "Rev B",
        "mass_design_with_10pct_margin": m_design,
        "mass_nominal_no_margin": m_nominal,
        "hydrostatics_design": h_design,
        "hydrostatics_nominal": h_nominal,
        "comparison_rev_b_minus_rev_a": comparison,
        "intact_stability_design": stability,
        "hydrodynamic_resistance_and_power": hydro_sweep,
        "plots_generated": plots,
    }

    out_json.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved: {out_json}")
    print(f"Design mass: {m_design['total_kg']:.3f} kg | LCG: {m_design['LCG_mm']:.2f} mm | KG: {m_design['KG_mm']:.2f} mm")
    print(f"Draft: {h_design['draft_mm']:.2f} mm | Freeboard: {h_design['freeboard_mm']:.2f} mm | GM: {h_design['GM_mm']:.2f} mm")
    print(f"LCB: {h_design['LCB_mm']:.2f} mm | Trim arm: {h_design['trim_arm_LCG_minus_LCB_mm']:.2f} mm | Trim: {h_design['static_trim_deg_bow_down_pos']:.2f} deg")
    print(f"PCB rail (48.5 mm) clearance: design={h_design['pcb_rail_clearance_above_wl_mm']:+.2f} mm, nominal={h_nominal['pcb_rail_clearance_above_wl_mm']:+.2f} mm")
    print(f"Stability: max GZ={stability['max_GZ_mm']:.2f} mm @ {stability['angle_max_GZ_deg']:.1f} deg | Deck imm={stability['deck_edge_immersion_deg']:.1f} deg | AVS={stability['angle_vanishing_stability_deg']:.1f} deg")
    print(f"M_R(15 deg)={stability['righting_moment_15_deg_Nm']:.3f} N.m | M_R(30 deg)={stability['righting_moment_30_deg_Nm']:.3f} N.m")
    opt = hydro_sweep["optimal_cruise_grid_point"]
    if opt:
        print(f"Optimal cruise (<=4 A, >=30 min SOH80): {opt['speed_m_s']:.2f} m/s | I={opt['I_total_A']:.2f} A | RT_new={opt['runtime_new_min']:.1f} min | RT_SOH80={opt['runtime_SOH80_min']:.1f} min")
    print(f"Interpolated speed @ 4.0 A: {hydro_sweep['speed_at_4A_m_s']:.2f} m/s | @ 30 min SOH80: {hydro_sweep['speed_at_30min_SOH80_m_s']:.2f} m/s")
    print(f"Plots: {plots}")


if __name__ == "__main__":
    main()
