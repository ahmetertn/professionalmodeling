"""Sıralı, kapalı çevre eğrilerinden tek periyodik NURBS yan yüzeyi üretir."""
import argparse
from pathlib import Path
import numpy as np
import rhino3dm as r
from scipy.interpolate import make_interp_spline


def resample(c, count):
    if not isinstance(c, r.Curve) or not c.IsValid or not c.IsClosed:
        raise ValueError("Her çevre geçerli tek kapalı eğri olmalı")
    t = np.linspace(c.Domain.T0, c.Domain.T1, max(4097, count*20+1))
    pts = np.array([[p.X, p.Y, p.Z] for p in map(c.PointAt, t)])
    dist = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    if dist[-1] <= 0:
        raise ValueError("Sıfır uzunluk")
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
        raise ValueError("Çevre dikişinde süreklilik kurulamadı")
    return s


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("girdi", type=Path, help="mm, YAN_01, YAN_02... adlı kapalı eğriler")
    p.add_argument("cikti", type=Path)
    p.add_argument("--sapma", type=float, required=True, help="Örnekleme sapma sınırı, mm")
    p.add_argument("--adet", type=int, default=96, help="Çevre başına istasyon")
    a = p.parse_args()
    if (a.cikti.exists() or a.cikti.suffix.lower() != ".3dm" or
            not 12 <= a.adet <= 2048 or not 0 < a.sapma < np.inf):
        p.error("Yeni .3dm adı, 12–2048 istasyon ve pozitif sonlu sapma ver")
    doc = r.File3dm.Read(str(a.girdi))
    if not doc or doc.Settings.ModelUnitSystem != r.UnitSystem.Millimeters:
        p.error("Geçerli bir milimetre belgesi gerekli")
    items = [o for o in doc.Objects if (o.Attributes.Name or "").startswith("YAN_")]
    items.sort(key=lambda o:o.Attributes.Name)
    if not 2 <= len(items) <= 40 or any(o.Attributes.Name != f"YAN_{i:02d}"
                                        for i,o in enumerate(items, 1)):
        p.error("YAN_01 ile başlayan 2–40 sıralı çevre gerekli")
    n = a.adet
    sample = np.stack([resample(o.Geometry, 4*n) for o in items], axis=1)
    # Tüm başlangıçlar aynı anatomik noktaya önceden yerleştirilmiş olmalı.
    for j in range(1,len(items)):
        prev, cur = sample[:,j-1], sample[:,j]
        if np.linalg.norm(cur[::-1]-prev) < np.linalg.norm(cur-prev):
            sample[:,j] = cur[::-1].copy()
    gap = np.linalg.norm(np.diff(sample,axis=1),axis=2)
    if gap.min() <= 1e-7:
        p.error("Çevreler bir istasyonda çakışıyor")
    v = np.r_[0, np.cumsum(np.mean(gap,axis=0))]
    surf = fit(sample[::4],np.arange(n+1),v)
    worst = 0.0
    for j,y in enumerate(v):
        for i, xyz in enumerate(sample[:,j]):
            worst = max(worst, surf.PointAt(i/4,y).DistanceTo(r.Point3d(*xyz)))
    if worst > a.sapma:
        p.error(f"Örnek sapması {worst:.6f} mm. Eğrileri veya istasyon sayısını düzelt.")
    out = r.File3dm()
    out.Settings.ModelUnitSystem = r.UnitSystem.Millimeters
    out.Settings.ModelAbsoluteTolerance = doc.Settings.ModelAbsoluteTolerance
    layer = r.Layer()
    layer.Name = "Yan yüzey"
    attr = r.ObjectAttributes()
    attr.LayerIndex = out.Layers.Add(layer)
    attr.Name = "Periyodik yan yüzey"
    out.Objects.AddSurface(surf, attr)
    if not out.Write(str(a.cikti), 7):
        raise IOError("Yüzey yazılamadı")
    print("Tek periyodik yan yüzey, örneklerde en büyük sapma (mm)",round(worst,7))
    print("Açık yüzey. Üst ve alt kapanış ile katı kontrolü ayrıca gerekli.")


if __name__ == "__main__":
    main()
