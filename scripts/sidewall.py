"""Interpolate one circumferentially periodic NURBS sidewall from ordered closed rails."""
import argparse
from pathlib import Path
import numpy as np
import rhino3dm as r
from scipy.interpolate import make_interp_spline


def resample(c, count):
    if not isinstance(c, r.Curve) or not c.IsValid or not c.IsClosed:
        raise ValueError("Each rail must be a valid closed curve")
    t = np.linspace(c.Domain.T0, c.Domain.T1, max(4097, count*20+1))
    pts = np.array([[p.X, p.Y, p.Z] for p in map(c.PointAt, t)])
    dist = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    if dist[-1] <= 0:
        raise ValueError("Zero-length rail")
    params = np.interp(np.linspace(0, dist[-1], count+1), dist, t)
    q = np.array([[p.X, p.Y, p.Z] for p in map(c.PointAt, params)])
    q[-1] = q[0]
    return q


def fit(q, u, v):
    along = make_interp_spline(u, q, k=3, bc_type="periodic")
    across = make_interp_spline(v, along.c.transpose(1,0,2), k=min(3,len(v)-1))
    net = across.c.transpose(1,0,2)
    s = r.NurbsSurface.Create(3, False, along.k+1, across.k+1, *net.shape[:2])
    for dst, src in [(s.KnotsU, along.t), (s.KnotsV, across.t)]:
        for i, val in enumerate(src[1:-1]):
            dst[i] = float(val)
    for i,j in np.ndindex(net.shape[:2]):
        s.Points[i,j] = r.Point4d(*net[i,j], 1)
    if not (s.IsValid and s.IsClosed(0) and s.IsPeriodic(0)):
        raise ValueError("Could not create a valid periodic seam")
    return s


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path, help="Millimetre 3DM with RAIL_01, RAIL_02, ...")
    p.add_argument("output", type=Path)
    p.add_argument("--tolerance", type=float, required=True, help="Allowed sampled rail deviation in mm")
    p.add_argument("--stations", type=int, default=96, help="Initial samples per rail")
    p.add_argument("--simplify", action="store_true", help="Try fewer control points under the same sample tolerance")
    a = p.parse_args()
    if (a.output.exists() or a.output.suffix.lower() != ".3dm" or
            not 12 <= a.stations <= 2048 or not 0 < a.tolerance < np.inf):
        p.error("Use a new .3dm path, 12 to 2048 stations and positive finite tolerance")
    doc = r.File3dm.Read(str(a.source))
    if not doc or doc.Settings.ModelUnitSystem != r.UnitSystem.Millimeters:
        p.error("Expected a 3DM in millimetres")
    items = [o for o in doc.Objects if (o.Attributes.Name or "").startswith("RAIL_")]
    items.sort(key=lambda o:o.Attributes.Name)
    if not 2 <= len(items) <= 40 or any(o.Attributes.Name != f"RAIL_{i:02d}"
                                        for i,o in enumerate(items, 1)):
        p.error("Name between 2 and 40 rails in order starting with RAIL_01")
    n = a.stations
    sample = np.stack([resample(o.Geometry, 4*n) for o in items], axis=1)
    # Place seams at corresponding landmarks before fitting.
    for j in range(1,len(items)):
        prev, cur = sample[:,j-1], sample[:,j]
        if np.linalg.norm(cur[::-1]-prev) < np.linalg.norm(cur-prev):
            sample[:,j] = cur[::-1].copy()
    gap = np.linalg.norm(np.diff(sample,axis=1),axis=2)
    if gap.min() <= 1e-7:
        p.error("Two rails meet at a sampled station")
    v = np.r_[0, np.cumsum(np.mean(gap,axis=0))]
    # Use the same independent evaluation grid for all candidate fits.
    grid_n = n
    choices = [n]
    if a.simplify:
        while choices[0] % 2 == 0 and choices[0] >= 24:
            choices.insert(0, choices[0]//2)
    for n in choices:
        surf = fit(sample[::4*grid_n//n], np.arange(n+1), v)
        worst = max(surf.PointAt(i*n/(4*grid_n), y).DistanceTo(r.Point3d(*xyz))
                    for j, y in enumerate(v) for i, xyz in enumerate(sample[:,j]))
        if worst <= a.tolerance:
            break
    else:
        p.error(f"Sampled error {worst:.6f} mm exceeds tolerance. Review rails or increase stations.")
    out = r.File3dm()
    out.Settings.ModelUnitSystem = r.UnitSystem.Millimeters
    out.Settings.ModelAbsoluteTolerance = doc.Settings.ModelAbsoluteTolerance
    layer = r.Layer()
    layer.Name = "Sidewall"
    attr = r.ObjectAttributes()
    attr.LayerIndex = out.Layers.Add(layer)
    attr.Name = "Periodic NURBS sidewall"
    out.Objects.AddSurface(surf, attr)
    if not out.Write(str(a.output), 7):
        raise IOError("Could not write surface")
    print("Open side surface. Stations:", n, "Max sampled rail deviation (mm):", round(worst, 7))


if __name__ == "__main__":
    main()
