import os
import sys
import Part
import Import

out_dir = r"C:\Users\obed1\Barco-RC\analysis\fea"
os.makedirs(out_dir, exist_ok=True)

step_path = r"C:\Users\obed1\Barco-RC\mech\barco_rc.step"
doc = App.newDocument("Inspect")
Import.insert(step_path, doc.Name)

print(f"Total objects in STEP: {len(doc.Objects)}")
for obj in doc.Objects:
    if hasattr(obj, "Shape") and obj.Shape and not obj.Shape.isNull():
        solids = obj.Shape.Solids
        bb = obj.Shape.BoundBox
        vol = obj.Shape.Volume / 1000.0 # cm3
        area = obj.Shape.Area / 100.0 # cm2
        if len(solids) == 1:
            print(f"OBJ: Name='{obj.Name}', Label='{obj.Label}', Vol={vol:.2f}cm3, Area={area:.2f}cm2, BB=({bb.XMin:.2f}..{bb.XMax:.2f}, {bb.YMin:.2f}..{bb.YMax:.2f}, {bb.ZMin:.2f}..{bb.ZMax:.2f})")
            if obj.Label in ("Hatch_Lid", "Hull_Center", "Hull_Bow", "Hull_Aft"):
                out_step = os.path.join(out_dir, f"{obj.Label}.step")
                obj.Shape.exportStep(out_step)
                print(f"  -> Exported {out_step}")

# Inspect Hatch_Lid faces (bolt holes and top face)
for obj in doc.Objects:
    if obj.Label == "Hatch_Lid" and hasattr(obj, "Shape"):
        s = obj.Shape
        print("\n--- Hatch_Lid Face Analysis ---")
        cyl_holes = []
        top_faces = []
        for idx, f in enumerate(s.Faces):
            bb = f.BoundBox
            surf = f.Surface
            if type(surf).__name__ == "Cylinder":
                r = surf.Radius
                c = surf.Center
                cyl_holes.append((idx+1, r, c.x, c.y, c.z, bb.ZMin, bb.ZMax))
            elif type(surf).__name__ == "Plane":
                n = f.normalAt(0, 0)
                if abs(bb.ZMin - 78.0) < 0.1 and abs(bb.ZMax - 78.0) < 0.1:
                    top_faces.append((idx+1, f.Area, n.x, n.y, n.z))
        print(f"Cylindrical faces ({len(cyl_holes)}):")
        for h in cyl_holes:
            print(f"  Face {h[0]}: R={h[1]:.3f} mm (D={2*h[1]:.3f}), center=({h[2]:.2f}, {h[3]:.2f}, {h[4]:.2f}), Z={h[5]:.2f}..{h[6]:.2f}")
        print(f"Top faces at Z=78 ({len(top_faces)}):")
        for tf in top_faces:
            print(f"  Face {tf[0]}: Area={tf[1]:.2f} mm2, normal=({tf[2]:.2f}, {tf[3]:.2f}, {tf[4]:.2f})")

    if obj.Label == "Hull_Center" and hasattr(obj, "Shape"):
        s = obj.Shape
        print("\n--- Hull_Center Face Analysis ---")
        joint_faces = []
        ext_bottom_faces = []
        for idx, f in enumerate(s.Faces):
            bb = f.BoundBox
            cm = f.CenterOfMass
            if (abs(bb.XMin + 70.0) < 0.15 and abs(bb.XMax + 70.0) < 0.15) or (abs(bb.XMin - 70.0) < 0.15 and abs(bb.XMax - 70.0) < 0.15):
                joint_faces.append((idx+1, f.Area, cm.x, cm.y, cm.z))
            # Check outward normal at face center
            u_min, u_max, v_min, v_max = f.ParameterRange
            try:
                n = f.normalAt(0.5*(u_min+u_max), 0.5*(v_min+v_max))
            except Exception:
                n = App.Vector(0,0,0)
            if bb.ZMin < 45.0 and f.Area > 100.0:
                print(f"  Face {idx+1}: Type={type(f.Surface).__name__}, Area={f.Area:.1f} mm2, BB_X=({bb.XMin:.1f}..{bb.XMax:.1f}), BB_Y=({bb.YMin:.1f}..{bb.YMax:.1f}), BB_Z=({bb.ZMin:.1f}..{bb.ZMax:.1f}), CM=({cm.x:.1f},{cm.y:.1f},{cm.z:.1f}), N=({n.x:.2f},{n.y:.2f},{n.z:.2f})")
        print(f"Joint faces at X=+-70 ({len(joint_faces)}): total area = {sum(j[1] for j in joint_faces):.2f} mm2")
