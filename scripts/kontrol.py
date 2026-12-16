"""Tek parça taban için salt okunur CAD ve STL denetimi. JSON, 0/1/2 çıkış kodu."""
import argparse
import json
import math
from pathlib import Path


def cad(path):
    import rhino3dm as r
    doc = r.File3dm.Read(str(path))
    if doc is None:
        raise ValueError("3DM okunamadı")
    layers = {str(l.Id): l for l in doc.Layers}
    solids, other, hidden = [], [], 0
    curves = 0
    for obj in doc.Objects:
        attr = obj.Attributes
        idx = attr.LayerIndex
        layer = doc.Layers[idx] if 0 <= idx < len(doc.Layers) else None
        visible = attr.Visible
        seen = set()
        while layer is not None:
            if str(layer.Id) in seen:
                raise ValueError("Katman döngüsü")
            seen.add(str(layer.Id))
            visible = visible and layer.Visible
            layer = layers.get(str(layer.ParentLayerId))
        if not visible:
            hidden += 1
            continue
        geo = obj.Geometry
        if isinstance(geo, r.Brep):
            solids.append(dict(yuzey=len(geo.Faces), gecerli=geo.IsValid,
                               kapali_kati=geo.IsSolid, manifold=geo.IsManifold))
        elif isinstance(geo, r.Curve):
            curves += 1
        else:
            other.append(type(geo).__name__)
    units = doc.Settings.ModelUnitSystem
    ok = (units == r.UnitSystem.Millimeters and len(solids) == 1 and not other
          and all(solids[0].values()))
    return dict(geçti=ok, birim=str(units), brep=solids, gizli=hidden,
                gorunur_egri=curves, diger=other, tolerans=doc.Settings.ModelAbsoluteTolerance)


def sections(v, f, step):
    import numpy as np
    z = v[:, 2]
    low = z[f].min(axis=1)
    high = z[f].max(axis=1)
    n = max(1, math.ceil((z.max() - z.min()) / step - 0.5))
    if n > 25000:
        raise ValueError("25.000'den fazla kesit istendi, ölçeği ve aralığı kontrol et")
    offset = min(step / 2, (z.max() - z.min()) / 2)
    errors = []
    for h in z.min() + offset + step * np.arange(n):
        t = f[(low <= h) & (h < high)]
        above = z[t] > h
        row, col = np.where(above != np.roll(above, -1, axis=1))
        a, b = t[row, col], t[row, (col+1) % 3]
        key = np.minimum(a, b) * np.int64(len(v)) + np.maximum(a, b)
        counts = np.unique(key, return_counts=True)[1]
        if not len(t) or len(key) != 2*len(t) or np.any(counts != 2):
            errors.append(round(float(h), 6))
    return dict(adet=n, aralik_mm=step, hatali=len(errors), ilk_10_z_mm=errors[:10])


def stl(path, step):
    import numpy as np
    import trimesh as tr
    import pymeshlab as ml
    raw = tr.load_mesh(str(path), process=False)
    if not len(raw.faces) or not np.isfinite(raw.vertices).all():
        raise ValueError("Boş veya geçersiz STL koordinatı")
    # STL her üçgende aynı noktaları tekrarlar. Yakın noktaları kaynaştırma.
    v, inv = np.unique(np.asarray(raw.vertices), axis=0, return_inverse=True)
    f = inv.ravel()[raw.faces].astype(np.int64)
    del raw, inv
    mesh = tr.Trimesh(v, f, process=False)
    counts = np.bincount(mesh.edges_unique_inverse.ravel())
    hist = dict(acik_kenar=int((counts == 1).sum()), coklu_kenar=int((counts > 2).sum()),
                sifir_alan=int((mesh.area_faces <= 0).sum()),
                kopya_yuz=len(f) - len(np.unique(np.sort(f, axis=1), axis=0)))
    checks = dict(kapali=bool(mesh.is_watertight), tutarli_yon=bool(mesh.is_winding_consistent),
                  pozitif_hacim=bool(mesh.is_volume and mesh.volume > 0))
    parts = int(mesh.body_count)
    si = None
    bad_vertices = None
    if not hist["sifir_alan"]:
        ms = ml.MeshSet()
        ms.add_mesh(ml.Mesh(v, f.astype(np.int32)))
        ms.compute_selection_by_self_intersections_per_face()
        si = int(ms.current_mesh().face_selection_array().sum())
        ms.compute_selection_by_non_manifold_per_vertex()
        bad_vertices = int(ms.current_mesh().vertex_selection_array().sum())
    slices = sections(v, f, step)
    ok = (all(checks.values()) and parts == 1 and si == 0 and bad_vertices == 0
          and not any(hist.values()) and slices["hatali"] == 0)
    return dict(geçti=ok, birim="mm varsayıldı", xyz_mm=mesh.extents.round(5).tolist(),
                ucgen=len(f), bilesen=parts, hata=hist, **checks, kesisen_yuz=si,
                manifold_disi_kose=bad_vertices, kesit=slices)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dosya", nargs="+", type=Path)
    p.add_argument("--aralik", type=float, default=0.1, help="STL için Z adımı, mm")
    args = p.parse_args()
    if not math.isfinite(args.aralik) or args.aralik <= 0:
        p.error("Aralık pozitif ve sonlu olmalı")
    status = 0
    for path in args.dosya:
        try:
            if path.suffix.lower() == ".3dm":
                report = cad(path)
            elif path.suffix.lower() == ".stl":
                report = stl(path, args.aralik)
            else:
                raise ValueError("Yalnızca STL veya 3DM ver")
            if not report["geçti"]:
                status = max(status, 1)
        except Exception as exc:
            report = dict(geçti=None, hata=f"{type(exc).__name__}: {exc}")
            status = 2
        print(json.dumps(dict(dosya=path.name, **report), ensure_ascii=False), flush=True)
    return status


if __name__ == "__main__":
    raise SystemExit(main())
