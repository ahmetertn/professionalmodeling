"""Read-only geometry checks. Distances are millimetres after input scale verification."""
from pathlib import Path
import numpy as np
import trimesh as tr


def load_mesh(path):
    raw = tr.load_mesh(str(path), process=False)
    if not len(raw.faces) or not np.isfinite(raw.vertices).all():
        raise ValueError("Invalid coordinates or empty mesh")
    # STL repeats vertices. Never weld near but distinct coordinates.
    v, inv = np.unique(np.asarray(raw.vertices), axis=0, return_inverse=True)
    return tr.Trimesh(v, inv.ravel()[raw.faces], process=False)


def cad(path):
    import rhino3dm as r
    doc = r.File3dm.Read(str(path))
    if doc is None:
        raise ValueError("Unreadable 3DM")
    layers = {str(l.Id): l for l in doc.Layers}
    bodies, other, hidden, curves = [], [], 0, 0
    for obj in doc.Objects:
        a = obj.Attributes
        layer = doc.Layers[a.LayerIndex] if 0 <= a.LayerIndex < len(doc.Layers) else None
        visible, seen = a.Visible, set()
        while layer is not None:
            if str(layer.Id) in seen:
                raise ValueError("Layer cycle")
            seen.add(str(layer.Id))
            visible = visible and layer.Visible
            layer = layers.get(str(layer.ParentLayerId))
        if not visible:
            hidden += 1
            continue
        geo = obj.Geometry
        if isinstance(geo, r.Brep):
            bodies.append(dict(faces=len(geo.Faces), valid=geo.IsValid,
                               solid=geo.IsSolid, manifold=geo.IsManifold))
        elif isinstance(geo, r.Curve):
            curves += 1
        else:
            other.append(type(geo).__name__)
    units = doc.Settings.ModelUnitSystem
    ok = (units == r.UnitSystem.Millimeters and len(bodies) == 1 and not other
          and all(bodies[0].values()))
    return dict(passed=ok, units=str(units), breps=bodies, hidden=hidden,
                curves=curves, other=other, tolerance=doc.Settings.ModelAbsoluteTolerance)


def topology(m):
    import pymeshlab as ml
    f = np.asarray(m.faces)
    count = np.bincount(m.edges_unique_inverse.ravel())
    bad = dict(boundary_edges=int((count == 1).sum()), multi_edges=int((count > 2).sum()),
               zero_area=int((m.area_faces <= 0).sum()),
               duplicates=int(len(f)-len(np.unique(np.sort(f, axis=1), axis=0))))
    bad['intersecting_faces'] = bad['nonmanifold_vertices'] = None
    locations = []
    if not bad["zero_area"]:
        ms = ml.MeshSet()
        ms.add_mesh(ml.Mesh(np.asarray(m.vertices), f.astype(np.int32)))
        ms.compute_selection_by_self_intersections_per_face()
        ids = np.flatnonzero(ms.current_mesh().face_selection_array())
        bad['intersecting_faces'] = len(ids)
        if len(ids):
            locations = m.vertices[f[ids[:10]]].mean(axis=1).tolist()
        ms.compute_selection_by_non_manifold_per_vertex()
        bad['nonmanifold_vertices'] = int(ms.current_mesh().vertex_selection_array().sum())
    parts = int(m.body_count)
    passed = bool(m.is_volume and parts == 1 and all(x == 0 for x in bad.values()))
    return dict(passed=passed, xyz_mm=m.extents.tolist(), triangles=len(f), components=parts,
                defects=bad, sample_intersection_centroids_mm=locations,
                winding=bool(m.is_winding_consistent), watertight=bool(m.is_watertight),
                positive_volume=bool(m.is_volume))


def measure(points, target, chunk=512):
    """Unsigned distance to triangles, not to their vertices."""
    distances = []
    for i in range(0, len(points), chunk):
        distances.append(tr.proximity.closest_point(target, points[i:i+chunk])[1])
    return np.concatenate(distances)


def stats(x):
    x = np.asarray(x)
    if not x.size or not np.isfinite(x).all():
        raise ValueError("No finite sample set")
    return dict(n=len(x), median=float(np.median(x)), p95=float(np.percentile(x, 95)),
                rms=float(np.sqrt(np.mean(x*x))), maximum=float(np.max(x)))


def compare(src, dst, count, tol, heatmap=None, agreement=None):
    if agreement is not None and not 0 < agreement < np.inf:
        raise ValueError("Supply a positive finite agreement limit in mm")
    sides = []
    for i,(a,b) in enumerate(((src, dst), (dst, src))):
        points = tr.sample.sample_surface(a, count, seed=715+i)[0]
        d = measure(points, b)
        sides.append(dict(**stats(d), outside=int((d>tol).sum()),
                          worst_xyz=points[np.argmax(d)].tolist()))
        if agreement is not None:
            from adapters import distance_igl
            other = distance_igl(points, b)
            if other.shape != d.shape or not np.isfinite(other).all():
                raise ValueError("Invalid second measurement")
            delta = np.abs(d - other)
            sides[-1]["cross_check"] = dict(
                backend="libigl", limit_mm=agreement, maximum_mm=float(delta.max()),
                worst_xyz=points[np.argmax(delta)].tolist(),
                outside=int((delta > agreement).sum()),
                classification_changes=int(np.count_nonzero((d > tol) != (other > tol))),
                passed=bool(np.all(delta <= agreement) and np.all((d > tol) == (other > tol))))
        if i == 0 and heatmap:
            color = np.zeros((len(d), 4), dtype=np.uint8)
            color[:,0] = np.clip(d/tol*255,0,255)
            color[:,1] = 255-color[:,0]
            color[:,3] = 255
            with Path(heatmap).open("xb") as out:
                out.write(tr.points.PointCloud(points, colors=color).export(file_type="ply"))
    return dict(passed=all(s["outside"] == 0 and s.get("cross_check", {}).get("passed", True)
                           for s in sides), limit_mm=tol,
                scan_to_model_mm=sides[0], model_to_scan_mm=sides[1])


def draft(m, pull, angle):
    axis = np.array(pull, dtype=float)
    if np.linalg.norm(axis) == 0:
        raise ValueError("Specify a nonzero pull direction")
    axis /= np.linalg.norm(axis)
    degrees = np.degrees(np.arcsin(np.clip(m.face_normals @ axis, -1, 1)))
    masks = {"negative": degrees < -angle, "low": np.abs(degrees) <= angle,
             "positive": degrees > angle}
    return {key:dict(area_mm2=float(m.area_faces[mask].sum()), faces=int(mask.sum()),
                     example_faces=np.flatnonzero(mask)[:10].tolist()) for key,mask in masks.items()}


def thickness(m, count, limit):
    if not m.is_volume:
        raise ValueError("Normal-ray thickness needs a closed oriented mesh")
    pts, ids = tr.sample.sample_surface(m,count,seed=19)
    ray = -m.face_normals[ids]
    eps = max(1e-7, float(m.scale)*1e-6)
    hits, src, hit_faces = m.ray.intersects_location(pts+eps*ray,ray,multiple_hits=False)
    if len(src) == 0:
        raise ValueError("No ray hits")
    d = np.linalg.norm(hits-pts[src],axis=1)
    opposed = np.einsum("ij,ij->i",ray[src],m.face_normals[hit_faces])
    short = d<limit
    return dict(passed=bool(len(src)==count and d.min()>=limit), missed=count-len(src),
                short_within_30_deg_of_opposite=int((short & (opposed>=np.cos(np.pi/6))).sum()),
                short_samples=[dict(at=pts[src[j]].tolist(),hit=hits[j].tolist(),
                      length_mm=float(d[j]),opposition_cosine=float(opposed[j]))
                      for j in np.argsort(d)[:min(15,int(short.sum()))]],
                below=int((d<limit).sum()), sampled_min_mm=float(d.min()), limit_mm=limit,
                worst_xyz=pts[src[d.argmin()]].tolist(), **stats(d))
