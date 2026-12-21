import os
import sys
import math
import subprocess
import time

CCX_EXE = r"C:\Users\obed1\AppData\Local\Programs\FreeCAD 26.3\bin\ccx.exe"


def parse_gmsh_inp(inp_path):
    """Parse Gmsh Abaqus .inp file: returns nodes dict, c3d10 dict, surface_elems dict."""
    nodes = {}
    c3d10 = {}
    surf_elems = {}  # surface_name -> list of tuples of corner/mid nodes

    mode = None
    cur_elset = None
    with open(inp_path, "r", encoding="utf-8", errors="ignore") as f:
        for raw in f:
            line = raw.strip()
            if not line or line.startswith("**"):
                continue
            if line.startswith("*"):
                up = line.upper()
                if up.startswith("*NODE"):
                    mode = "NODE"
                elif up.startswith("*ELEMENT"):
                    if "TYPE=C3D10" in up:
                        mode = "C3D10"
                    elif "TYPE=CPS6" in up or "TYPE=S6" in up or "TYPE=CPS3" in up or "TYPE=S3" in up:
                        mode = "SURF"
                        # extract ELSET=
                        cur_elset = "UNKNOWN"
                        for part in line.split(","):
                            p = part.strip()
                            if p.upper().startswith("ELSET="):
                                cur_elset = p.split("=", 1)[1].strip()
                        surf_elems.setdefault(cur_elset, [])
                    else:
                        mode = "SKIP"
                else:
                    mode = "SKIP"
                continue

            parts = [p.strip() for p in line.split(",") if p.strip()]
            if mode == "NODE" and len(parts) >= 4:
                nid = int(parts[0])
                nodes[nid] = (float(parts[1]), float(parts[2]), float(parts[3]))
            elif mode == "C3D10" and len(parts) >= 11:
                eid = int(parts[0])
                conn = tuple(int(x) for x in parts[1:11])
                c3d10[eid] = conn
            elif mode == "SURF" and len(parts) >= 4:
                conn = tuple(int(x) for x in parts[1:])
                surf_elems[cur_elset].append(conn)

    return nodes, c3d10, surf_elems


def find_c3d10_faces_on_surfaces(c3d10, surf_elems, target_elsets):
    """Match C3D10 element faces to surface triangles in target_elsets.
    CalculiX C3D10 face numbering:
      P1: (n0, n1, n2)
      P2: (n0, n3, n1)
      P3: (n1, n3, n2)
      P4: (n2, n3, n0)
    Returns list of (elem_id, 'P1'|'P2'|'P3'|'P4') and set of all nodes on target_elsets.
    """
    surf_tris = set()
    surf_nodes = set()
    for elset in target_elsets:
        for conn in surf_elems.get(elset, []):
            # first 3 nodes are corners of CPS6 / CPS3
            surf_tris.add(frozenset(conn[:3]))
            surf_nodes.update(conn)

    matched_faces = []
    for eid, conn in c3d10.items():
        n0, n1, n2, n3 = conn[0], conn[1], conn[2], conn[3]
        faces = [
            ("P1", frozenset((n0, n1, n2))),
            ("P2", frozenset((n0, n3, n1))),
            ("P3", frozenset((n1, n3, n2))),
            ("P4", frozenset((n2, n3, n0))),
        ]
        for pname, fset in faces:
            if fset in surf_tris:
                matched_faces.append((eid, pname))
    return matched_faces, surf_nodes


def find_c3d10_faces_by_filter(nodes, c3d10, surf_elems, target_elsets, tri_centroid_filter=None):
    """Same as find_c3d10_faces_on_surfaces, with optional centroid filter (cx,cy,cz)->bool."""
    surf_tris = set()
    surf_nodes = set()
    for elset in target_elsets:
        for conn in surf_elems.get(elset, []):
            c0, c1, c2 = conn[0], conn[1], conn[2]
            if tri_centroid_filter is not None:
                p0, p1, p2 = nodes[c0], nodes[c1], nodes[c2]
                cx = (p0[0] + p1[0] + p2[0]) / 3.0
                cy = (p0[1] + p1[1] + p2[1]) / 3.0
                cz = (p0[2] + p1[2] + p2[2]) / 3.0
                if not tri_centroid_filter(cx, cy, cz):
                    continue
            surf_tris.add(frozenset((c0, c1, c2)))
            surf_nodes.update(conn)

    matched_faces = []
    for eid, conn in c3d10.items():
        n0, n1, n2, n3 = conn[0], conn[1], conn[2], conn[3]
        faces = [
            ("P1", frozenset((n0, n1, n2))),
            ("P2", frozenset((n0, n3, n1))),
            ("P3", frozenset((n1, n3, n2))),
            ("P4", frozenset((n2, n3, n0))),
        ]
        for pname, fset in faces:
            if fset in surf_tris:
                matched_faces.append((eid, pname))
    return matched_faces, surf_nodes


def write_calculix_inp(out_inp, title, nodes, c3d10, fixed_nodes, pressure_faces, pressure_mpa,
                       E_mpa=2200.0, nu=0.35, rho=1.29e-9):
    with open(out_inp, "w", encoding="utf-8") as f:
        f.write(f"*HEADING\n{title}\n")
        f.write("*NODE, NSET=NALL\n")
        for nid in sorted(nodes.keys()):
            x, y, z = nodes[nid]
            f.write(f"{nid}, {x:.6f}, {y:.6f}, {z:.6f}\n")

        f.write("*ELEMENT, TYPE=C3D10, ELSET=EALL\n")
        for eid in sorted(c3d10.keys()):
            c = c3d10[eid]
            f.write(f"{eid}, " + ", ".join(str(x) for x in c) + "\n")

        f.write("*NSET, NSET=FIXED_BC\n")
        fn_sorted = sorted(fixed_nodes)
        for i in range(0, len(fn_sorted), 12):
            f.write(", ".join(str(x) for x in fn_sorted[i:i+12]) + "\n")

        f.write("*MATERIAL, NAME=TOUGH_RESIN\n")
        f.write("*ELASTIC\n")
        f.write(f"{E_mpa:.2f}, {nu:.4f}\n")
        f.write("*DENSITY\n")
        f.write(f"{rho:.6e}\n")
        f.write("*SOLID SECTION, ELSET=EALL, MATERIAL=TOUGH_RESIN\n")

        f.write("*STEP\n")
        f.write("*STATIC\n")
        f.write("*BOUNDARY\n")
        f.write("FIXED_BC, 1, 3, 0.0\n")
        f.write("*DLOAD\n")
        for eid, pname in pressure_faces:
            f.write(f"{eid}, {pname}, {pressure_mpa:.6f}\n")

        f.write("*NODE FILE\n")
        f.write("U\n")
        f.write("*EL FILE\n")
        f.write("S, E\n")
        f.write("*NODE PRINT, NSET=FIXED_BC, TOTALS=ONLY\n")
        f.write("RF\n")
        f.write("*END STEP\n")


def parse_frd(frd_path):
    """Parse CalculiX .frd ASCII file for DISP and STRESS (von Mises)."""
    disp = {}     # nid -> (ux, uy, uz, umag)
    stress = {}   # nid -> (sxx, syy, szz, sxy, syz, szx, svm)

    section = None
    with open(frd_path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            if line.startswith(" -4  DISP"):
                section = "DISP"
                continue
            elif line.startswith(" -4  STRESS"):
                section = "STRESS"
                continue
            elif line.startswith(" -3"):
                section = None
                continue
            elif line.startswith(" -1") and section in ("DISP", "STRESS"):
                # Fixed width: col 3..13 is node id, then 12-char floats
                try:
                    nid = int(line[3:13])
                except ValueError:
                    continue
                if section == "DISP":
                    ux = float(line[13:25])
                    uy = float(line[25:37])
                    uz = float(line[37:49])
                    umag = math.sqrt(ux*ux + uy*uy + uz*uz)
                    disp[nid] = (ux, uy, uz, umag)
                elif section == "STRESS":
                    sxx = float(line[13:25])
                    syy = float(line[25:37])
                    szz = float(line[37:49])
                    sxy = float(line[49:61])
                    syz = float(line[61:73])
                    szx = float(line[73:85])
                    vm = math.sqrt(0.5 * ((sxx - syy)**2 + (syy - szz)**2 + (szz - sxx)**2
                                          + 6.0 * (sxy**2 + syz**2 + szx**2)))
                    stress[nid] = (sxx, syy, szz, sxy, syz, szx, vm)
    return disp, stress


def parse_dat_reactions(dat_path):
    """Extract total reaction forces from CalculiX .dat file."""
    totals = None
    if not os.path.exists(dat_path):
        return totals
    with open(dat_path, "r", encoding="utf-8", errors="ignore") as f:
        lines = f.readlines()
    for i, line in enumerate(lines):
        if "total force" in line.lower():
            if i + 2 < len(lines):
                parts = lines[i + 2].split()
                if len(parts) >= 3:
                    try:
                        totals = (float(parts[0]), float(parts[1]), float(parts[2]))
                    except ValueError:
                        pass
    return totals


def run_ccx(job_base):
    """Run ccx.exe on job_base (without .inp extension)."""
    t0 = time.time()
    work_dir = os.path.dirname(job_base)
    job_name = os.path.basename(job_base)
    env = os.environ.copy()
    env["OMP_NUM_THREADS"] = "4"
    proc = subprocess.run(
        [CCX_EXE, "-i", job_name],
        cwd=work_dir,
        env=env,
        capture_output=True,
        text=True,
    )
    dt = time.time() - t0
    return proc.returncode, dt, proc.stdout, proc.stderr


if __name__ == "__main__":
    print("Helper module loaded successfully.")
