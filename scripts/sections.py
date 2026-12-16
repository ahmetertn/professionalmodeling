"""Extract cross sections, four NURBS guides and a station table from a scan STL."""
import argparse
import csv
from pathlib import Path
import numpy as np
import rhino3dm as r
from scipy.interpolate import make_interp_spline
import trimesh as tr


def attr(layer, name):
    a = r.ObjectAttributes()
    a.LayerIndex, a.Name = layer, name
    return a


def guide(points):
    # Interpolate cubic guides through the stations.
    s = make_interp_spline(np.arange(len(points)), np.asarray(points), k=3)
    curve = r.NurbsCurve(3, False, 4, len(s.c))
    for i, xyz in enumerate(s.c):
        curve.Points[i] = r.Point4d(*xyz, 1.0)
    for i, t in enumerate(s.t[1:-1]):
        curve.Knots[i] = float(t)
    err = max(r.Point3d(*p).DistanceTo(curve.PointAt(i)) for i, p in enumerate(points))
    if not curve.IsValid or err > 1e-5:
        raise ValueError("Invalid guide interpolation")
    return curve


def chains(segments):
    # Round for segment connectivity only. Keep the source intact.
    _, first, inv = np.unique(segments.reshape(-1, 3).round(8), axis=0,
                              return_index=True, return_inverse=True)
    xyz = segments.reshape(-1, 3)[first]
    adj = {}
    for a, b in inv.reshape(-1, 2):
        if a == b:
            continue
        adj.setdefault(a, set()).add(b)
        adj.setdefault(b, set()).add(a)
    closed = bool(adj) and all(len(v) == 2 for v in adj.values())
    order = sorted(adj, key=lambda k: len(adj[k]) == 2)
    result = []
    for a in order:
        while adj[a]:
            path = [a]
            while adj[path[-1]]:
                u = path[-1]
                v = adj[u].pop()
                adj[v].remove(u)
                path.append(v)
                if v == a:
                    break
            result.append(xyz[path])
    return result, closed


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("stl", type=Path)
    p.add_argument("output", type=Path, help="New 3DM path. The companion CSV shares its stem.")
    p.add_argument("--axis", required=True, choices=["X", "Y"])
    p.add_argument("--heel", required=True, choices=["min", "max"])
    p.add_argument("--stations", type=int, default=21)
    a = p.parse_args()
    csvfile = a.output.with_suffix(".csv")
    if a.stl.suffix.lower() != ".stl" or a.output.suffix.lower() != ".3dm":
        p.error("Expected .stl input and .3dm output")
    if a.output.exists() or csvfile.exists() or not 4 <= a.stations <= 501:
        p.error("Use new output names and 4 to 501 stations")
    mesh = tr.load_mesh(str(a.stl), process=False)
    i = "XY".index(a.axis)
    j = 1-i
    coords = mesh.vertices[:, i]
    h = coords[mesh.faces]
    lo, hi = h.min(1), h.max(1)
    start, end = float(coords.min()), float(coords.max())
    if a.heel == "max":
        start, end = end, start
    normal = np.eye(3)[i]
    doc = r.File3dm()
    doc.Settings.ModelUnitSystem = r.UnitSystem.Millimeters
    labels = ["Raw sections", "Plan guides", "Profile guides"]
    for name, color in zip(labels, [(92,111,129), (0,142,133), (206,98,29)]):
        layer = r.Layer()
        layer.Name, layer.Color = name, (*color, 255)
        doc.Layers.Add(layer)
    rows, rails = [], [[], [], [], []]
    for k, q in enumerate(np.linspace(0.02, 0.98, a.stations), 1):
        x = start + (end-start)*q
        nearby = np.flatnonzero((lo <= x) & (x <= hi))
        seg = tr.intersections.mesh_plane(mesh, normal, normal*x, local_faces=nearby)
        if not len(seg):
            raise ValueError(f"Missing station {k}. Check scale and direction.")
        paths, closed = chains(seg)
        if not paths:
            raise ValueError(f"Collapsed section {k}")
        for n, e in enumerate(paths):
            pts = [r.Point3d(*pt) for pt in e]
            doc.Objects.AddPolyline(pts, attr(0, f"K{k:03d}_{n:03d}"))
        pts = seg.reshape(-1, 3)
        left, right = pts[:, j].min(), pts[:, j].max()
        low, high = pts[:, 2].min(), pts[:, 2].max()
        for rail, axis, val in zip(rails, [j, j, 2, 2], [left, right, low, high]):
            rail.append(normal*x + np.eye(3)[axis]*val)
        rows.append([k, round(100*q, 3), *np.round(
            [x, left, right, right-left, low, high, high-low], 5),
            int(closed), len(paths)])
    for k, (points, name) in enumerate(zip(rails, ["Width min","Width max","Lower","Upper"])):
        doc.Objects.AddCurve(guide(points), attr(1+k//2, name))
    if not doc.Write(str(a.output), 7):
        raise IOError("Could not write 3DM")
    with csvfile.open("x", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["no","percent","position_mm","width_min","width_max","width_mm",
                         "z_min","z_max","envelope_height_mm","closed","chains"])
        writer.writerows(rows)
    print("Sections:",len(rows),"Open:",sum(not row[-2] for row in rows),
          "Guides: 4", a.output.name, csvfile.name)


if __name__ == "__main__":
    main()
