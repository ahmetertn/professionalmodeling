"""Write a new mesh only after exact cleanup, winding repair and two-way checks."""
import argparse
from pathlib import Path
import numpy as np
import trimesh as tr
from geometry import load_mesh, topology, compare


def cleanup(original):
    m = original.copy()
    # Keep the original triangles as the reference. No smoothing or hole filling.
    keep = (m.area_faces>0) & m.unique_faces()
    if not keep.any():
        raise ValueError("No nondegenerate triangles remain")
    m.update_faces(keep)
    m.remove_unreferenced_vertices()
    if not m.is_watertight or m.body_count != 1:
        raise ValueError("Open or multiple bodies require local reconstruction")
    tr.repair.fix_normals(m, multibody=False)
    if not topology(m)["passed"]:
        raise ValueError("Candidate still has topology defects")
    return m


def main():
    import tempfile
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path)
    p.add_argument("output",type=Path)
    p.add_argument("--tolerance",type=float,required=True)
    a=p.parse_args()
    if a.output.exists() or a.output.suffix.lower()!=".stl" or not 0<a.tolerance<np.inf:
        p.error("Supply a new STL path and positive finite tolerance")
    original=load_mesh(a.source)
    candidate=cleanup(original)
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/"candidate.stl"
        candidate.export(str(path))
        final=load_mesh(path)
        if not topology(final)["passed"]:
            raise ValueError("Reopened candidate failed topology checks")
        result=compare(original,final,2000,a.tolerance)
        if not result["passed"]:
            raise ValueError("Reopened candidate exceeds tolerance")
        with a.output.open("xb") as out:
            out.write(path.read_bytes())
    print("Triangles before / after",len(original.faces),len(final.faces),result)


if __name__=="__main__":
    main()
