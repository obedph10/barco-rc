import os
import sys
import json
import math

sys.path.insert(0, r"C:\Users\obed1\Barco-RC\analysis\fea")
import fea_utils

FEA_DIR = r"C:\Users\obed1\Barco-RC\analysis\fea"
MESH_INP = os.path.join(FEA_DIR, "hull_center_mesh.inp")
JOB_BASE = os.path.join(FEA_DIR, "hull_center_ccx")

print("Parsing Hull_Center Gmsh INP...")
nodes, c3d10, surf_elems = fea_utils.parse_gmsh_inp(MESH_INP)
print(f"Loaded {len(nodes)} nodes, {len(c3d10)} C3D10 elements, {len(surf_elems)} surface ELSETs.")

joint_elsets = []
ext_bottom_elsets = []
ext_chine_elsets = []
ext_side_elsets = []

for elset, elems in sorted(surf_elems.items()):
    snodes = set()
    for c in elems:
        snodes.update(c)
    xs = [nodes[n][0] for n in snodes]
    ys = [nodes[n][1] for n in snodes]
    zs = [nodes[n][2] for n in snodes]
    minx, maxx = min(xs), max(xs)
    miny, maxy = min(ys), max(ys)
    minz, maxz = min(zs), max(zs)
    max_abs_y = max(abs(miny), abs(maxy))

    # Modular joint faces at X = -70 and X = +70
    if (abs(minx + 70.0) < 0.15 and abs(maxx + 70.0) < 0.15) or (abs(minx - 70.0) < 0.15 and abs(maxx - 70.0) < 0.15):
        joint_elsets.append(elset)
        print(f"  JOINT FACE: {elset} (tris={len(elems)}, x={minx:.2f}..{maxx:.2f}, y={miny:.1f}..{maxy:.1f}, z={minz:.1f}..{maxz:.1f})")
    # Exterior bottom (Z = 0..12, spans X=-70..70)
    elif (maxx - minx) > 135.0 and minz < 0.5 and maxz < 13.0 and len(elems) > 100:
        ext_bottom_elsets.append(elset)
        print(f"  EXT BOTTOM: {elset} (tris={len(elems)}, y={miny:.1f}..{maxy:.1f}, z={minz:.1f}..{maxz:.1f})")
    # Exterior lower chine (Z = 12..35, max|y| > 64.0)
    elif (maxx - minx) > 135.0 and 11.0 < minz < 13.0 and 34.0 < maxz < 36.0 and max_abs_y > 64.0:
        ext_chine_elsets.append(elset)
        print(f"  EXT CHINE:  {elset} (tris={len(elems)}, y={miny:.1f}..{maxy:.1f}, z={minz:.1f}..{maxz:.1f})")
    # Exterior upper side (Z = 35..65, max|y| > 64.0)
    elif (maxx - minx) > 135.0 and 34.0 < minz < 36.0 and maxz > 64.0 and max_abs_y > 64.0:
        ext_side_elsets.append(elset)
        print(f"  EXT SIDE:   {elset} (tris={len(elems)}, y={miny:.1f}..{maxy:.1f}, z={minz:.1f}..{maxz:.1f})")

print(f"Found: {len(joint_elsets)} joint faces, {len(ext_bottom_elsets)} ext bottom, {len(ext_chine_elsets)} ext chine, {len(ext_side_elsets)} ext side.")
assert len(joint_elsets) >= 2, f"Expected >=2 joint faces, got {joint_elsets}"
assert len(ext_bottom_elsets) == 2, f"Expected 2 ext bottom faces, got {ext_bottom_elsets}"
assert len(ext_chine_elsets) == 2, f"Expected 2 ext chine faces, got {ext_chine_elsets}"

# Collect fixed nodes on joint faces (X = +-70 mm)
fixed_nodes = set()
for elset in joint_elsets:
    for c in surf_elems[elset]:
        fixed_nodes.update(c)

# Apply 15 kPa (0.015 MPa) on exterior wetted surface: bottom + chine + wetted upper side (Z <= 43.34 mm)
wetted_elsets = ext_bottom_elsets + ext_chine_elsets + ext_side_elsets
pressure_faces, wetted_nodes = fea_utils.find_c3d10_faces_by_filter(
    nodes, c3d10, surf_elems, wetted_elsets,
    tri_centroid_filter=lambda cx, cy, cz: cz <= 43.34
)
print(f"Fixed nodes (X=+-70): {len(fixed_nodes)}; Wetted pressure faces (Z<=43.34): {len(pressure_faces)}")

# Write CalculiX INP
out_inp = JOB_BASE + ".inp"
fea_utils.write_calculix_inp(
    out_inp,
    title="Hull_Center Rev B - 15 kPa Hydrostatic + Slamming Load (C3D10)",
    nodes=nodes,
    c3d10=c3d10,
    fixed_nodes=fixed_nodes,
    pressure_faces=pressure_faces,
    pressure_mpa=0.015,
    E_mpa=2200.0,
    nu=0.35,
    rho=1.29e-9,
)
print(f"Wrote {out_inp}. Running CalculiX...")

rc, dt, stdout, stderr = fea_utils.run_ccx(JOB_BASE)
print(f"CalculiX finished in {dt:.2f}s with exit code {rc}.")
if rc != 0:
    print("STDOUT tail:\n", stdout[-2000:])
    print("STDERR:\n", stderr[-2000:])
    sys.exit(rc)

disp, stress = fea_utils.parse_frd(JOB_BASE + ".frd")
rf = fea_utils.parse_dat_reactions(JOB_BASE + ".dat")
print(f"Parsed {len(disp)} displacement nodes, {len(stress)} stress nodes.")
print(f"Total reaction force (N): {rf}")

# Max displacement
max_u_nid = max(disp.keys(), key=lambda n: disp[n][3])
max_uz_nid = max(disp.keys(), key=lambda n: abs(disp[n][2]))
max_uy_nid = max(disp.keys(), key=lambda n: abs(disp[n][1]))
max_u = disp[max_u_nid]

# Max von Mises stress (global)
max_vm_nid = max(stress.keys(), key=lambda n: stress[n][6])
max_vm = stress[max_vm_nid][6]

# Max von Mises stress away from rigid BC edges (|X| < 65 mm)
mid_vms = [(st[6], nid) for nid, st in stress.items() if abs(nodes[nid][0]) < 65.0]
mid_vms.sort(reverse=True)
mid_max_vm, mid_max_nid = mid_vms[0]

# Percentiles
all_vms = sorted(st[6] for st in stress.values())
p99 = all_vms[int(0.99 * len(all_vms))]
p995 = all_vms[int(0.995 * len(all_vms))]

yield_mpa = 45.0
sf_global = yield_mpa / max_vm
sf_mid = yield_mpa / mid_max_vm

# Projected horizontal area of hull center: X=[-70..70] (140 mm), Y=[-65.6..65.6] (~131 mm) -> ~18340 mm2 -> 0.015 * 18340 ~ 275 N upward (RF_z ~ -275 N)
summary = {
    "part": "Hull_Center (Rev B)",
    "element_type": "C3D10",
    "nodes": len(nodes),
    "elements_c3d10": len(c3d10),
    "fixed_nodes": len(fixed_nodes),
    "pressure_faces": len(pressure_faces),
    "pressure_kPa": 15.0,
    "solve_time_s": round(dt, 2),
    "reaction_force_N": rf,
    "max_disp_mag_mm": round(max_u[3], 4),
    "max_disp_xyz_mm": [round(v, 4) for v in max_u[:3]],
    "max_disp_loc_mm": [round(v, 2) for v in nodes[max_u_nid]],
    "max_uz_mm": round(disp[max_uz_nid][2], 4),
    "max_uz_loc_mm": [round(v, 2) for v in nodes[max_uz_nid]],
    "max_uy_mm": round(disp[max_uy_nid][1], 4),
    "max_uy_loc_mm": [round(v, 2) for v in nodes[max_uy_nid]],
    "max_von_mises_global_MPa": round(max_vm, 3),
    "max_von_mises_global_loc_mm": [round(v, 2) for v in nodes[max_vm_nid]],
    "max_von_mises_midspan_MPa": round(mid_max_vm, 3),
    "max_von_mises_midspan_loc_mm": [round(v, 2) for v in nodes[mid_max_nid]],
    "von_mises_p99_MPa": round(p99, 3),
    "von_mises_p995_MPa": round(p995, 3),
    "yield_strength_MPa": yield_mpa,
    "safety_factor_global": round(sf_global, 2),
    "safety_factor_midspan": round(sf_mid, 2),
}

with open(os.path.join(FEA_DIR, "hull_center_results.json"), "w", encoding="utf-8") as f:
    json.dump(summary, f, indent=2)

print("\n=== HULL_CENTER FEA RESULTS ===")
print(json.dumps(summary, indent=2))
