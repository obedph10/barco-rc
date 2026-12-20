#!/usr/bin/env python3
"""Calculos reproducibles de la revision A del barco RC. Solo biblioteca estandar."""

from __future__ import annotations

import json
import math

RHO_WATER = 998.0  # kg/m3, agua dulce a ~20 C
G = 9.80665

# Secciones exteriores usadas en SolidCraft. x, semimanga b (mm).
SECTIONS = [(-195.0, 0.292 * 130.0), (-130.0, 0.423 * 130.0),
            (0.0, 65.0), (120.0, 0.423 * 130.0), (195.0, 1.0)]


def section_polygon(b: float) -> list[tuple[float, float]]:
    """Poligono (y,z) exterior, mm; coincide con los croquis del casco."""
    return [(0, 0), (-0.65*b, 12), (-b, 35), (-0.95*b, 65),
            (0.95*b, 65), (b, 35), (0.65*b, 12)]


def clip_below(poly: list[tuple[float, float]], zmax: float):
    out = []
    for p, q in zip(poly, poly[1:] + poly[:1]):
        pin, qin = p[1] <= zmax, q[1] <= zmax
        if pin:
            out.append(p)
        if pin != qin:
            t = (zmax - p[1]) / (q[1] - p[1])
            out.append((p[0] + t*(q[0]-p[0]), zmax))
    return out


def area_centroid(poly):
    if len(poly) < 3:
        return 0.0, 0.0, 0.0
    a2 = cy = cz = 0.0
    for p, q in zip(poly, poly[1:] + poly[:1]):
        c = p[0]*q[1] - q[0]*p[1]
        a2 += c
        cy += (p[0]+q[0])*c
        cz += (p[1]+q[1])*c
    a = a2/2
    if abs(a) < 1e-12:
        return 0.0, 0.0, 0.0
    return abs(a), cy/(6*a), cz/(6*a)


def width_at(poly, z):
    ys = []
    for p, q in zip(poly, poly[1:] + poly[:1]):
        if (p[1] <= z < q[1]) or (q[1] <= z < p[1]):
            t = (z-p[1])/(q[1]-p[1])
            ys.append(p[0] + t*(q[0]-p[0]))
    return max(ys)-min(ys) if len(ys) >= 2 else 0.0


def interp_b(x):
    for (x0,b0),(x1,b1) in zip(SECTIONS, SECTIONS[1:]):
        if x0 <= x <= x1:
            return b0 + (b1-b0)*(x-x0)/(x1-x0)
    return SECTIONS[0][1] if x < SECTIONS[0][0] else SECTIONS[-1][1]


# El loft CAD mide 2.2147549 L cerrado; la integracion poligonal lineal da menos
# por la interpolacion suave del nucleo CAD. Se calibra solo el area/volumen.
CAD_FULL_VOLUME_MM3 = 2_214_754.908


def hydro(draft_mm: float, n=780):
    xs = [SECTIONS[0][0] + i*(SECTIONS[-1][0]-SECTIONS[0][0])/n for i in range(n+1)]
    rows = []
    for x in xs:
        poly = section_polygon(interp_b(x))
        a, _, zc = area_centroid(clip_below(poly, draft_mm))
        w = width_at(poly, min(draft_mm, 64.999))
        rows.append((x,a,zc,w))
    full_rows = [(x, area_centroid(section_polygon(interp_b(x)))[0]) for x in xs]
    v_linear = sum((a0+a1)/2*(x1-x0) for (x0,a0),(x1,a1) in zip(full_rows,full_rows[1:]))
    scale = CAD_FULL_VOLUME_MM3/v_linear
    vol = mx = mz = it = 0.0
    for r0,r1 in zip(rows,rows[1:]):
        x0,a0,z0,w0 = r0; x1,a1,z1,w1 = r1; dx=x1-x0
        dv = (a0+a1)/2*dx*scale
        vol += dv
        mx += dv*(x0+x1)/2
        if a0+a1:
            mz += dv*(a0*z0+a1*z1)/(a0+a1)
        it += ((w0**3+w1**3)/24)*dx*scale
    return {"draft_mm":draft_mm,"volume_mm3":vol,"mass_kg":vol/1e9*RHO_WATER,
            "LCB_mm":mx/vol,"KB_mm":mz/vol,"I_waterplane_mm4":it,
            "BM_mm":it/vol,"full_volume_mm3":CAD_FULL_VOLUME_MM3}


MASS = [
    # elemento, masa kg, x mm, z mm. Incluye margen de revision A.
    ("resina + epoxi", 0.615, 0, 34),
    ("bateria GEA332S30X6GT", 0.182, 11, 21),  # peor caso +10 g, sin cables
    ("motor HW30419010", 0.073, -79.4, 28),
    ("ESC HW30302061", 0.034, 5, 48),
    ("servo 35086W", 0.029, -133, 32),
    ("ESP32-S3-WROOM-1-N8 + PCB", 0.045, 70, 42),
    ("eje, helice, timon", 0.095, -155, 5),
    ("cables, XT60, fusible", 0.075, -20, 25),
    ("tornillos, junta, respiradero", 0.050, 0, 68),
    ("margen masa 10%", 0.123, 0, 30),
]


def root_draft(target_kg):
    lo, hi = 0.0, 65.0
    for _ in range(70):
        mid=(lo+hi)/2
        if hydro(mid)["mass_kg"] < target_kg: lo=mid
        else: hi=mid
    return hydro((lo+hi)/2)


def trace(width_mm, length_mm, current_a, copper_um=35):
    rho=1.724e-8
    r=rho*(length_mm/1000)/((width_mm/1000)*(copper_um*1e-6))
    return {"R_ohm":r,"drop_V":r*current_a,"loss_W":r*current_a**2}


def main():
    m=sum(x[1] for x in MASS)
    xcg=sum(x[1]*x[2] for x in MASS)/m
    zcg=sum(x[1]*x[3] for x in MASS)/m
    h=root_draft(m)
    gm=h["KB_mm"]+h["BM_mm"]-zcg

    capacity_ah=3.3; vnom=7.4; reserve=0.20; soh=0.80; duration_h=0.5
    current_new=capacity_ah*(1-reserve)/duration_h
    current_soh=current_new*soh
    # Ciclo de contraste; se sustituye por registro de corriente en agua.
    # Hipotesis de contraste, NO medida. Incluye electronica ESP-NOW (~0,09 A de entrada)
    # y carga propulsiva estimada que debe sustituirse por datos de banco/agua.
    duty=[("espera",0.10,0.13),("lento",0.20,1.85),("crucero",0.60,3.25),("aceleracion",0.10,8.1)]
    iavg=sum(f*i for _,f,i in duty)
    irms=math.sqrt(sum(f*i*i for _,f,i in duty))

    fspl=20*math.log10(4*math.pi*100/(299792458/2.4e9))
    # PIRE conservadora de hipotesis, no potencia garantizada del modulo.
    eirp_dbm=10.0
    rx_gain_dbi=0.0
    other_loss_db=3.0
    sensitivity_dbm=-98.2  # tipica a 1 Mbps, PER 8 %, no garantizada
    prx=eirp_dbm+rx_gain_dbi-fspl-other_loss_db
    margin=prx-sensitivity_dbm
    fresnel=math.sqrt((299792458/2.4e9)*50*50/100)

    q_alt=21_000; a=0.094; t=0.004; E=2.5e9; nu=0.35
    D=E*t**3/(12*(1-nu**2)); alpha=0.004
    lid_deflection=alpha*q_alt*a**4/D

    out={
      "mass":{"total_kg":m,"LCG_mm":xcg,"KG_mm":zcg,"items":MASS},
      "hydrostatics":{**h,"freeboard_mm":65-h["draft_mm"],"GM_mm":gm,
        "reserve_buoyancy_pct":100*(h["full_volume_mm3"]/h["volume_mm3"]-1),
        "trim_arm_LCG_minus_LCB_mm":xcg-h["LCB_mm"]},
      "battery":{"mpn":"GEA332S30X6GT","nominal_Wh":capacity_ah*vnom,
        "Iavg_limit_new_A":current_new,"Iavg_limit_SOH80_A":current_soh,
        "design_Iavg_A":iavg,"design_Irms_A":irms,"cycle":duty,
        "runtime_new_min":60*capacity_ah*(1-reserve)/iavg,
        "runtime_SOH80_min":60*capacity_ah*soh*(1-reserve)/iavg},
      "rf":{"radio":"ESP32-S3 ESP-NOW","frequency_GHz":2.4,"distance_m":100,
        "EIRP_hypothesis_dBm":eirp_dbm,"RX_gain_dBi":rx_gain_dbi,
        "other_losses_dB":other_loss_db,"FSPL_dB":fspl,
        "received_dBm":prx,"sensitivity_typical_dBm":sensitivity_dbm,
        "link_margin_dB":margin,"margin_after_20dB_fade_dB":margin-20,
        "fresnel_mid_radius_m":fresnel},
      "propulsion_estimate":{
        "motor_mpn":"30419010","kv_rpm_per_V":4000,"no_load_current_A":0.9,
        "loaded_rpm_nominal_75pct":0.75*4000*7.4,
        "prop_diameter_m":0.022,"prop_pitch_m":0.024,
        "Cp_range":[0.075,0.12],
        "shaft_power_W_range":[0.075*RHO_WATER*(0.75*4000*7.4/60)**3*0.022**5,
                               0.12*RHO_WATER*(0.75*4000*7.4/60)**3*0.022**5],
        "note":"Estimacion por ley n^3 D^5; validar corriente, rpm y temperatura con helice real."},
      "logic_power":{
        "converter":"TSR 1-2433","output_V":3.3,"continuous_A":1.0,
        "efficiency_assumed":0.91,"ESP_average_A_at_3V3_assumed":0.16,
        "ESP_peak_A_at_3V3_design":0.50,
        "battery_average_A":3.3*0.16/(7.4*0.91),
        "battery_peak_A":3.3*0.50/(6.4*0.85)},
      "lid":{"pressure_altitude_Pa":q_alt,"force_on_226x94_N":q_alt*0.226*0.094,
        "plate_rigidity_Nm":D,"simple_plate_deflection_mm":lid_deflection*1000},
      "precharge":{"C_assumed_F":0.001,"R_ohm":10,"tau_ms":10,
        "initial_current_A":8.4/10,"stored_energy_J":0.5*0.001*8.4**2},
      "pcb_traces":{
        "SERVO_6V_1p5mm_42mm_at_1p8A":trace(1.5,42,1.8),
        "VBAT_LOGIC_0p3mm_35mm_at_0p04A":trace(0.3,35,0.04),
        "3V3_0p78mm_55mm_at_0p5A":trace(0.78,55,0.50)},
      "external_wiring":{
        "battery_ESC_loop_14AWG_0p24m_R_ohm":0.008286*0.24,
        "drop_at_15A_V":0.008286*0.24*15,
        "loss_at_15A_W":0.008286*0.24*15**2},
    }
    print(json.dumps(out,indent=2,ensure_ascii=False))


if __name__ == "__main__":
    main()
