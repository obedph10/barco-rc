import os
import sys
import json
import math

sys.path.insert(0, r"C:\Users\obed1\Barco-RC\analysis\fea")
import fea_utils

FEA_DIR = r"C:\Users\obed1\Barco-RC\analysis\fea"
MESH_INP = os.path.join(FEA_DIR, "hatch_lid_mesh.inp")
JOB_BASE = os.path.join(FEA_DIR, "hatch_lid_ccx")

print("Parsing Gmsh INP...")
nodes, c3d10, surf_elems = fea_utils.parse_gmsh_inp(MESH_INP)
print(f"Loaded {len(nodes)} nodes, {len(c3d10)} C3D10 elements, {len(surf_elems)} surface ELSETs.")

# Verify surfaces by geometry
bolt_elsets = []
top_elsets = []
for elset, elems in sorted(surf_elems.items()):
    snodes = set()
    for c in elems:
        snodes.update(c)
    xs = [nodes[n][0] for n in snodes]
    ys = [nodes[n][1] for n in snodes]
    zs = [nodes[n][2] for n in snodes]
    dx, dy, dz = max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs)
    # Top face: Z == 78.0
    if abs(min(zs) - 78.0) < 0.05 and abs(max(zs) - 78.0) < 0.05 and dx > 200.0:
        top_elsets.append(elset)
        print(f"  TOP FACE: {elset} (tris={len(elems)}, x={min(xs):.1f}..{max(xs):.1f}, y={min(ys):.1f}..{max(ys):.1f})")
    # M3 bolt holes: D=3.4 mm (dx~3.4, dy~3.4), Z=74..78
    elif 3.0 < dx < 3.8 and 3.0 < dy < 3.8 and abs(min(zs) - 74.0) < 0.1 and abs(max(zs) - 78.0) < 0.1:
        bolt_elsets.append(elset)
        cx, cy = 0.5*(min(xs)+max(xs)), 0.5*(min(ys)+max(ys))
        print(f"  BOLT HOLE: {elset} (tris={len(elems)}, center=({cx:.1f}, {cy:.1f}), dx={dx:.2f}, dy={dy:.2f})")

print(f"Identified {len(top_elsets)} top surface(s) and {len(bolt_elsets)} M3 bolt hole surfaces.")
assert len(top_elsets) == 1, f"Expected 1 top face, got {top_elsets}"
assert len(bolt_elsets) == 10, f"Expected 10 M3 bolt holes, got {len(bolt_elsets)}"

# Collect fixed nodes on 10 M3 bolt holes
fixed_nodes = set()
for elset in bolt_elsets:
    for c in surf_elems[elset]:
        fixed_nodes.update(c)

# Match C3D10 element faces on top face
pressure_faces, top_nodes = fea_utils.find_c3d10_faces_on_surfaces(c3d10, surf_elems, top_elsets)
print(f"Fixed nodes: {len(fixed_nodes)}; Pressure element faces: {len(pressure_faces)} (expected ~{len(surf_elems[top_elsets[0]])})")

# Write CalculiX INP
out_inp = JOB_BASE + ".inp"
fea_utils.write_calculix_inp(
    out_inp,
    title="Hatch_Lid Rev B - 21 kPa Altitude Differential Pressure (C3D10)",
    nodes=nodes,
    c3d10=c3d10,
    fixed_nodes=fixed_nodes,
    pressure_faces=pressure_faces,
    pressure_mpa=0.021,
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

# Parse results
disp, stress = fea_utils.parse_frd(JOB_BASE + ".frd")
rf = fea_utils.parse_dat_reactions(JOB_BASE + ".dat")
print(f"Parsed {len(disp)} displacement nodes, {len(stress)} stress nodes.")
print(f"Total reaction force (N): {rf}")

# Max displacement
max_u_nid = max(disp.keys(), key=lambda n: disp[n][3])
max_uz_nid = max(disp.keys(), key=lambda n: abs(disp[n][2]))
max_u = disp[max_u_nid]
max_uz = disp[max_uz_nid]

# Max von Mises stress (global)
max_vm_nid = max(stress.keys(), key=lambda n: stress[n][6])
max_vm = stress[max_vm_nid][6]

# Max von Mises stress away from bolt holes (> 4 mm from any bolt hole center)
bolt_centers = []
for elset in bolt_elsets:
    sn = set()
    for c in surf_elems[elset]:
        sn.update(c)
    xs = [nodes[n][0] for n in sn]
    ys = [nodes[n][1] for n in sn]
    bolt_centers.append((0.5*(min(xs)+max(xs)), 0.5*(min(ys)+max(ys))))

field_vms = []
for nid, st in stress.items():
    x, y, z = nodes[nid]
    dmin = min(math.hypot(x - bx, y - by) for bx, by in bolt_centers)
    if dmin > 4.0:
        field_vms.append((st[6], nid))
field_vms.sort(reverse=True)
field_max_vm, field_max_nid = field_vms[0]

# Also check breather hole area (x=70, y=0, R=6)
breather_vms = [st[6] for nid, st in stress.items() if math.hypot(nodes[nid][0]-70.0, nodes[nid][1]) < 9.0]
breather_max_vm = max(breather_vms) if breather_vms else 0.0

# Percentiles of von Mises stress
all_vms = sorted(st[6] for st in stress.values())
p99 = all_vms[int(0.99 * len(all_vms))]
p995 = all_vms[int(0.995 * len(all_vms))]

yield_mpa = 45.0
sf_global = yield_mpa / max_vm
sf_field = yield_mpa / field_max_vm

summary = {
    "part": "Hatch_Lid (Rev B)",
    "element_type": "C3D10",
    "nodes": len(nodes),
    "elements_c3d10": len(c3d10),
    "fixed_nodes": len(fixed_nodes),
    "pressure_faces": len(pressure_faces),
    "pressure_kPa": 21.0,
    "solve_time_s": round(dt, 2),
    "reaction_force_N": rf,
    "expected_force_z_N": round(0.021 * 25024.11, 2),
    "max_disp_mag_mm": round(max_u[3], 4),
    "max_disp_xyz_mm": [round(v, 4) for v in max_u[:3]],
    "max_disp_loc_mm": [round(v, 2) for v in nodes[max_u_nid]],
    "max_uz_mm": round(max_uz[2], 4),
    "max_uz_loc_mm": [round(v, 2) for v in nodes[max_uz_nid]],
    "max_von_mises_global_MPa": round(max_vm, 3),
    "max_von_mises_global_loc_mm": [round(v, 2) for v in nodes[max_vm_nid]],
    "max_von_mises_field_MPa": round(field_max_vm, 3),
    "max_von_mises_field_loc_mm": [round(v, 2) for v in nodes[field_max_nid]],
    "max_von_mises_breather_MPa": round(breather_max_vm, 3),
    "von_mises_p99_MPa": round(p99, 3),
    "von_mises_p995_MPa": round(p995, 3),
    "yield_strength_MPa": yield_mpa,
    "safety_factor_global": round(sf_global, 2),
    "safety_factor_field": round(sf_field, 2),
}

with open(os.path.join(FEA_DIR, "hatch_lid_results.json"), "w", encoding="utf-8") as f:
    json.dump(summary, f, indent=2)

print("\n=== HATCH_LID FEA RESULTS ===")
print(json.dumps(summary, indent=2))
