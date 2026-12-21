import os
import Part
import Import

out_dir = r"C:\Users\obed1\Barco-RC\analysis\fea"
os.makedirs(out_dir, exist_ok=True)

step_path = r"C:\Users\obed1\Barco-RC\mech\barco_rc.step"
doc = App.newDocument("Inspect2")
Import.insert(step_path, doc.Name)

targets = {
    "Part__Feature012": "Hatch_Lid",
    "Part__Feature002": "Hull_Center",
    "Part__Feature003": "Hull_Aft",
    "Part__Feature019": "Hull_Bow",
}

shapes = {}
for obj in doc.Objects:
    if obj.Name in targets:
        name = targets[obj.Name]
        s = obj.Shape
        shapes[name] = s
        out_step = os.path.join(out_dir, f"{name}.step")
        s.exportStep(out_step)
        # Tight bounding box via tessellation
        verts, _ = s.tessellate(0.2)
        xs = [v.x for v in verts]
        ys = [v.y for v in verts]
        zs = [v.z for v in verts]
        print(f"{name} ({obj.Name}): Vol={s.Volume/1000:.2f} cm3, Area={s.Area/100:.2f} cm2, TightBB=({min(xs):.2f}..{max(xs):.2f}, {min(ys):.2f}..{max(ys):.2f}, {min(zs):.2f}..{max(zs):.2f})")

# Detailed Hatch_Lid faces
s = shapes["Hatch_Lid"]
print("\n=== Hatch_Lid Faces ===")
cyls = []
tops = []
for idx, f in enumerate(s.Faces):
    v, _ = f.tessellate(0.5)
    xs = [p.x for p in v]; ys = [p.y for p in v]; zs = [p.z for p in v]
    st = type(f.Surface).__name__
    if st == "Cylinder":
        r = f.Surface.Radius
        c = f.Surface.Center
        cyls.append((idx+1, r, c.x, c.y, min(zs), max(zs), f.Area))
    elif st == "Plane":
        if abs(min(zs) - 78.0) < 0.05 and abs(max(zs) - 78.0) < 0.05:
            tops.append((idx+1, f.Area, min(xs), max(xs), min(ys), max(ys)))

print(f"Cylinders ({len(cyls)}):")
for c in cyls:
    print(f"  Face {c[0]}: R={c[1]:.3f} (D={2*c[1]:.3f}), xy=({c[2]:.2f}, {c[3]:.2f}), z=({c[4]:.2f}..{c[5]:.2f}), area={c[6]:.2f}")
print(f"Top Z=78 planes ({len(tops)}):")
for t in tops:
    print(f"  Face {t[0]}: area={t[1]:.2f} mm2, x=({t[2]:.2f}..{t[3]:.2f}), y=({t[4]:.2f}..{t[5]:.2f})")

# Detailed Hull_Center faces
s = shapes["Hull_Center"]
print("\n=== Hull_Center Faces (Total:", len(s.Faces), ") ===")
joint_x_neg = []
joint_x_pos = []
large_faces = []
for idx, f in enumerate(s.Faces):
    v, _ = f.tessellate(0.5)
    if not v:
        continue
    xs = [p.x for p in v]; ys = [p.y for p in v]; zs = [p.z for p in v]
    cm = f.CenterOfMass
    if abs(min(xs) + 70.0) < 0.2 and abs(max(xs) + 70.0) < 0.2:
        joint_x_neg.append((idx+1, f.Area))
    elif abs(min(xs) - 70.0) < 0.2 and abs(max(xs) - 70.0) < 0.2:
        joint_x_pos.append((idx+1, f.Area))
    if f.Area > 300.0:
        # sample outward normal at center of face
        u0, u1, v0, v1 = f.ParameterRange
        try:
            n = f.normalAt(0.5*(u0+u1), 0.5*(v0+v1))
            if f.Orientation == "Reversed":
                n = -n
        except Exception:
            n = App.Vector(0,0,0)
        large_faces.append((idx+1, type(f.Surface).__name__, f.Area, min(xs), max(xs), min(ys), max(ys), min(zs), max(zs), n.x, n.y, n.z))

print(f"Joint X=-70 faces ({len(joint_x_neg)}): area={sum(a for _,a in joint_x_neg):.2f} mm2")
print(f"Joint X=+70 faces ({len(joint_x_pos)}): area={sum(a for _,a in joint_x_pos):.2f} mm2")
print("Large faces (Area > 300 mm2):")
for lf in large_faces:
    print(f"  Face {lf[0]:3d}: {lf[1]:12s} Area={lf[2]:7.1f} X=({lf[3]:6.1f}..{lf[4]:6.1f}) Y=({lf[5]:6.1f}..{lf[6]:6.1f}) Z=({lf[7]:5.1f}..{lf[8]:5.1f}) N=({lf[9]:+.2f},{lf[10]:+.2f},{lf[11]:+.2f})")

# Compute total exterior wetted surface area below Z = 43.34 mm across Hull_Bow, Hull_Center, Hull_Aft
draft = 43.34
wetted_area_mm2 = 0.0
for hname in ("Hull_Bow", "Hull_Center", "Hull_Aft"):
    hs = shapes[hname]
    # Tessellate and sum outward-facing triangles below Z = draft
    # Actually better: intersect with box Z <= draft? Even simpler: inspect faces with outward normal pointing down/outward on outer shell
    # Let's check outer shell area by intersecting a thin-shell or checking triangle normals against hull interior
    pass
print("Done.")
