import os
import json
import math

# Steady-state thermal analysis of the sealed Barco-RC Rev B hull & electronics enclosures
# Includes conduction, natural/forced convection, and linearized thermal radiation (epsilon ~ 0.85-0.90)

# 1. Geometry (Rev B)
A_wetted = 0.110        # m^2 (exterior submerged hull below Z = 43.34 mm)
A_dry_ext = 0.068       # m^2 (above-water freeboard + deck + hatch lid exposed to ambient air)
A_ebox = 0.0164         # m^2 (Electronics_Box 74 x 54 x 33 mm exterior surface area = 164.4 cm^2)

t_hull = 0.0030         # m (3.0 mm nominal hull wall thickness)
t_ebox = 0.0025         # m (2.5 mm Electronics_Box wall thickness)

# 2. Material thermal properties (SLA photopolymer resins)
k_resin = 0.20          # W/(m*K) cured SLA tough_resin
eps_resin = 0.88        # infrared emissivity of matte/painted polymer
sigma = 5.670374e-8     # W/(m^2*K^4)
# Linearized radiation coefficient at T_avg ~ 310 K (37 C): h_rad = 4 * eps * sigma * T^3
h_rad_int = 4.0 * eps_resin * sigma * (310.0**3) * 0.5   # ~3.0 W/(m^2*K) effective enclosure exchange (view-factor reduced)
h_rad_ext = 4.0 * eps_resin * sigma * (300.0**3)         # ~5.4 W/(m^2*K) exterior sky/ambient radiation

HDT_tough_min = 55.0    # C (conservative HDT @ 0.45 MPa for SLA tough_resin)
HDT_tough_typ = 65.0    # C (typical HDT @ 0.45 MPa)
HDT_ht_min = 100.0      # C (SLA high_temp_resin HDT > 100 C)

# 3. Convection heat transfer coefficients (W/(m^2*K))
h_int_still = 5.0       # W/(m^2*K) natural convection in still enclosed air
h_int_circ = 8.0        # W/(m^2*K) mild internal circulation (motion/rotor)

h_water_still = 250.0   # W/(m^2*K) natural convection in calm water
h_water_cruise = 1200.0 # W/(m^2*K) forced convection at ~1-2 m/s cruise

h_air_still = 8.0       # W/(m^2*K) calm ambient air
h_air_cruise = 20.0     # W/(m^2*K) boat motion ~1-2 m/s

scenarios = {
    "cruise_nominal": {
        "label": "Crucero nominal (agua 20 °C, aire 25 °C, movimiento)",
        "Q_motor": 6.0,
        "Q_esc": 2.0,
        "Q_elec": 1.0,
        "Q_batt": 0.4,
        "T_water": 20.0,
        "T_air": 25.0,
        "h_int_conv": h_int_circ,
        "h_water": h_water_cruise,
        "h_air_conv": h_air_cruise,
    },
    "cruise_high_load": {
        "label": "Crucero alta carga sin refrigeración líquida (agua 20 °C, aire 25 °C)",
        "Q_motor": 10.0,
        "Q_esc": 3.0,
        "Q_elec": 1.0,
        "Q_batt": 0.5,
        "T_water": 20.0,
        "T_air": 25.0,
        "h_int_conv": h_int_still,
        "h_water": h_water_cruise,
        "h_air_conv": h_air_cruise,
    },
    "hot_summer_worst": {
        "label": "Peor caso verano + baja velocidad (agua 28 °C, aire 35 °C)",
        "Q_motor": 10.0,
        "Q_esc": 3.0,
        "Q_elec": 1.5,
        "Q_batt": 0.5,
        "T_water": 28.0,
        "T_air": 35.0,
        "h_int_conv": h_int_still,
        "h_water": h_water_still,
        "h_air_conv": h_air_still,
    },
}

results = {}

for key, sc in scenarios.items():
    Q_total = sc["Q_motor"] + sc["Q_esc"] + sc["Q_elec"] + sc["Q_batt"]

    h_int_eff = sc["h_int_conv"] + h_rad_int
    h_air_eff = sc["h_air_conv"] + h_rad_ext

    # Wetted hull thermal path: internal air -> resin wall -> water
    R_int_w = 1.0 / (h_int_eff * A_wetted)
    R_cond_w = t_hull / (k_resin * A_wetted)
    R_ext_w = 1.0 / (sc["h_water"] * A_wetted)
    R_wetted = R_int_w + R_cond_w + R_ext_w

    # Dry deck/freeboard thermal path: internal air -> resin wall -> ambient air
    R_int_d = 1.0 / (h_int_eff * A_dry_ext)
    R_cond_d = t_hull / (k_resin * A_dry_ext)
    R_ext_d = 1.0 / (h_air_eff * A_dry_ext)
    R_dry = R_int_d + R_cond_d + R_ext_d

    G_w = 1.0 / R_wetted
    G_d = 1.0 / R_dry
    T_air_int = (Q_total + G_w * sc["T_water"] + G_d * sc["T_air"]) / (G_w + G_d)

    Q_to_water = (T_air_int - sc["T_water"]) / R_wetted
    Q_to_air = (T_air_int - sc["T_air"]) / R_dry

    T_wall_wetted_in = sc["T_water"] + Q_to_water * (R_cond_w + R_ext_w)
    T_wall_dry_in = sc["T_air"] + Q_to_air * (R_cond_d + R_ext_d)

    # Electronics_Box internal air rise above main hull air
    R_ebox = (1.0 / (h_int_eff * A_ebox)) + (t_ebox / (k_resin * A_ebox)) + (1.0 / (h_int_eff * A_ebox))
    dT_ebox = sc["Q_elec"] * R_ebox
    T_ebox_int = T_air_int + dT_ebox
    # Electronics_Box wall average temperature
    T_ebox_wall = T_air_int + sc["Q_elec"] * (1.0 / (h_int_eff * A_ebox) + 0.5 * t_ebox / (k_resin * A_ebox))

    # Motor casing / Motor_Mount contact temperature
    R_motor_air_only = 5.0  # K/W uncooled 2040 motor in enclosed air
    T_motor_uncooled = T_air_int + sc["Q_motor"] * R_motor_air_only
    T_motor_watercooled = sc["T_water"] + sc["Q_motor"] * 1.2

    results[key] = {
        "label": sc["label"],
        "Q_total_W": round(Q_total, 2),
        "h_int_eff_W_m2K": round(h_int_eff, 2),
        "R_wetted_K_W": round(R_wetted, 3),
        "R_dry_K_W": round(R_dry, 3),
        "R_eq_K_W": round(1.0 / (G_w + G_d), 3),
        "Q_to_water_W": round(Q_to_water, 2),
        "Q_to_air_W": round(Q_to_air, 2),
        "T_air_int_C": round(T_air_int, 1),
        "dT_hull_vs_water_C": round(T_air_int - sc["T_water"], 1),
        "T_wall_wetted_in_C": round(T_wall_wetted_in, 1),
        "T_wall_dry_in_C": round(T_wall_dry_in, 1),
        "T_ebox_int_C": round(T_ebox_int, 1),
        "T_ebox_wall_C": round(T_ebox_wall, 1),
        "T_motor_uncooled_C": round(T_motor_uncooled, 1),
        "T_motor_watercooled_C": round(T_motor_watercooled, 1),
        "margin_hull_wall_vs_HDT55_C": round(HDT_tough_min - max(T_wall_wetted_in, T_wall_dry_in), 1),
        "margin_hull_air_vs_HDT55_C": round(HDT_tough_min - T_air_int, 1),
        "margin_ebox_wall_vs_HDT55_C": round(HDT_tough_min - T_ebox_wall, 1),
        "margin_ebox_air_vs_HDT55_C": round(HDT_tough_min - T_ebox_int, 1),
        "margin_motor_mount_HT100_uncooled_C": round(HDT_ht_min - T_motor_uncooled, 1),
        "margin_motor_mount_tough55_uncooled_C": round(HDT_tough_min - T_motor_uncooled, 1),
    }

out_path = r"C:\Users\obed1\Barco-RC\analysis\fea\thermal_results.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2)

print(json.dumps(results, indent=2))
