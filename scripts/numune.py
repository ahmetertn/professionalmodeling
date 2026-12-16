"""Dişi pıtıkare için birden çok derinliği aynı levhada karşılaştır. Birim mm."""
import argparse
from pathlib import Path
import numpy as np
import trimesh as tr


def build(pitch, opening, thickness, depths, columns, rows):
    verts, faces = [], []
    nx = len(depths)*(columns+1)+1
    ny = rows+2

    def add(x, y, z):
        verts.append((x, y, z))
        return len(verts)-1

    def patch(ids):
        a, b, c, d = ids
        faces.extend([[a,b,c],[a,c,d]])

    def band(outer, inner):
        for k in range(4):
            j = (k+1) % 4
            patch([outer[k], outer[j], inner[j], inner[k]])

    grid = np.array([[add(i*pitch, j*pitch, thickness) for j in range(ny+1)]
                     for i in range(nx+1)])
    for x in range(nx):
        zone, pos = divmod(x, columns+1)
        for y in range(ny):
            outer = [grid[x,y], grid[x+1,y], grid[x+1,y+1], grid[x,y+1]]
            if pos == 0 or y == 0 or y == ny-1:
                patch(outer)
                continue
            cx, cy = (x+0.5)*pitch, (y+0.5)*pitch
            for side, z in ((opening,thickness),(opening*0.48,thickness-depths[zone])):
                inner = [add(cx+u*side/2,cy+v*side/2,z)
                         for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
                band(outer, inner)
                outer = inner
            patch(outer)
    ring = np.r_[grid[:-1,0],grid[-1,:-1],grid[:0:-1,-1],grid[0,:0:-1]]
    base = [add(*verts[i][:2], 0.0) for i in ring]
    mid = add(nx*pitch/2,ny*pitch/2,0.0)
    for i, t in enumerate(ring):
        patch([base[i-1],base[i],t,ring[i-1]])
        faces.append([mid,base[i],base[i-1]])
    return tr.Trimesh(verts, faces, process=False)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cikti", type=Path)
    p.add_argument("--adim", type=float, required=True, help="Kare merkezleri arası mesafe")
    p.add_argument("--agiz", type=float, required=True, help="Kare ağzının kenarı")
    p.add_argument("--kalinlik", type=float, default=2)
    p.add_argument("--derinlik", type=float, nargs="+", required=True)
    p.add_argument("--sutun", type=int, default=12)
    p.add_argument("--sira", type=int, default=20)
    a = p.parse_args()
    if a.cikti.suffix.lower() != ".stl" or a.cikti.exists():
        p.error("Yeni bir .stl yolu ver")
    if not np.isfinite([a.adim, a.agiz, a.kalinlik, *a.derinlik]).all():
        p.error("Ölçüler sonlu olmalı")
    if not 0 < a.agiz < a.adim or not all(0 < d < a.kalinlik for d in a.derinlik):
        p.error("Ağız adımdan, derinlik kalınlıktan küçük ve tüm ölçüler pozitif olmalı")
    if min(a.sutun, a.sira) < 1 or a.sutun*a.sira*len(a.derinlik) > 100000:
        p.error("Örnek için 1–100000 hücre seç")
    m = build(a.adim, a.agiz, a.kalinlik, a.derinlik, a.sutun, a.sira)
    if not m.is_volume or m.euler_number != 2 or min(m.area_faces) <= 0:
        raise ValueError("Numune hacmi doğrulanamadı")
    with a.cikti.open("xb") as out:
        out.write(m.export(file_type="stl"))
    print("XYZ (mm)", m.extents.round(4).tolist(), "X arttıkça derinlik (mm)", a.derinlik)
    print("Kalan et (mm)", round(a.kalinlik - max(a.derinlik), 6))


if __name__ == "__main__":
    main()
