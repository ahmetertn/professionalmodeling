"""STL'den gerçek en kesitler, ölçü tablosu ve dört NURBS kılavuzu üret."""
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
    # Ölçüm düzlemlerini tam karşılayan kübik eğri.
    s = make_interp_spline(np.arange(len(points)), np.asarray(points), k=3)
    curve = r.NurbsCurve(3, False, 4, len(s.c))
    for i, xyz in enumerate(s.c):
        curve.Points[i] = r.Point4d(*xyz, 1.0)
    for i, t in enumerate(s.t[1:-1]):
        curve.Knots[i] = float(t)
    err = max(r.Point3d(*p).DistanceTo(curve.PointAt(i)) for i, p in enumerate(points))
    if not curve.IsValid or err > 1e-5:
        raise ValueError("Kılavuz enterpolasyonu bozuldu")
    return curve


def chains(segments):
    # Yalnızca kesit çizimi için sayısal yuvarlama. Kaynak STL değişmez.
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
    p.add_argument("cikti", type=Path, help="Yeni 3DM dosyası, yanına CSV yazılır")
    p.add_argument("--eksen", required=True, choices=["X", "Y"])
    p.add_argument("--topuk", required=True, choices=["min", "max"])
    p.add_argument("--adet", type=int, default=21)
    a = p.parse_args()
    csvfile = a.cikti.with_suffix(".csv")
    if a.stl.suffix.lower() != ".stl" or a.cikti.suffix.lower() != ".3dm":
        p.error("Giriş .stl, çıkış .3dm olmalı")
    if a.cikti.exists() or csvfile.exists() or not 4 <= a.adet <= 501:
        p.error("Yeni çıktı adı ve 4–501 arası istasyon sayısı ver")
    mesh = tr.load_mesh(str(a.stl), process=False)
    i = "XY".index(a.eksen)
    j = 1-i
    coords = mesh.vertices[:, i]
    h = coords[mesh.faces]
    lo, hi = h.min(1), h.max(1)
    start, end = float(coords.min()), float(coords.max())
    if a.topuk == "max":
        start, end = end, start
    normal = np.eye(3)[i]
    doc = r.File3dm()
    doc.Settings.ModelUnitSystem = r.UnitSystem.Millimeters
    labels = ["Ham kesitler", "Plan kılavuzları", "Profil kılavuzları"]
    for name, color in zip(labels, [(92,111,129), (0,142,133), (206,98,29)]):
        layer = r.Layer()
        layer.Name, layer.Color = name, (*color, 255)
        doc.Layers.Add(layer)
    rows, rails = [], [[], [], [], []]
    for k, q in enumerate(np.linspace(0.02, 0.98, a.adet), 1):
        x = start + (end-start)*q
        nearby = np.flatnonzero((lo <= x) & (x <= hi))
        seg = tr.intersections.mesh_plane(mesh, normal, normal*x, local_faces=nearby)
        if not len(seg):
            raise ValueError(f"{k}. istasyonda veri yok. Ölçek ve yönü denetle.")
        paths, closed = chains(seg)
        if not paths:
            raise ValueError(f"{k}. kesit çöktü")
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
    for k, (points, name) in enumerate(zip(rails, ["En min","En max","Alt","Üst"])):
        doc.Objects.AddCurve(guide(points), attr(1+k//2, name))
    if not doc.Write(str(a.cikti), 7):
        raise IOError("3DM yazılamadı")
    with csvfile.open("x", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["no","yuzde","konum_mm","en_min","en_max","genislik_mm",
                         "z_min","z_max","dis_yukseklik_mm","kapali","egri_sayisi"])
        writer.writerows(rows)
    print("Kesit:",len(rows),"Açık kesit:",sum(not row[-2] for row in rows),
          "Kılavuz: 4", a.cikti.name, csvfile.name)


if __name__ == "__main__":
    main()
