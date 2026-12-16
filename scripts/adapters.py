"""Local adapters. Import optional libraries only when their operations are requested."""
from importlib.util import find_spec
from pathlib import Path
import json
import shutil


def inventory():
    table = json.loads((Path(__file__).resolve().parents[1]/"references"/"sources.json").read_text(encoding="utf-8"))
    for row in table:
        module, exe = row.get("module"), row.get("command")
        if module:
            row["status"] = "module found" if find_spec(module) else "module missing"
        elif exe:
            row["status"] = "on PATH" if shutil.which(exe) else "check application path"
        else:
            row["status"] = "source reference"
    return table


def align_scan(moving, fixed, max_pair_mm, initial, backend="scipy", rounds=25):
    """Trimmed rigid ICP. Inputs are Nx3 arrays already close in the same mm frame."""
    import numpy as np
    from scipy.spatial import cKDTree
    from scipy.spatial.transform import Rotation
    a,b,T = (np.asarray(x, float).copy() for x in (moving,fixed,initial))
    if not all(x.ndim==2 and x.shape[1]==3 and len(x)>=4 and np.isfinite(x).all() for x in (a,b)):
        raise ValueError("Need finite Nx3 point sets")
    if T.shape!=(4,4) or not np.isfinite(T).all() or not np.allclose(T[3],[0,0,0,1]):
        raise ValueError("Expected finite 4x4 initial transform")
    if not np.allclose(T[:3,:3].T@T[:3,:3],np.eye(3)) or np.linalg.det(T[:3,:3])<=0:
        raise ValueError("Scale and reflection are not allowed")
    if not 0 < max_pair_mm < np.inf or rounds < 1:
        raise ValueError("Invalid distance or iteration count")
    if backend == "open3d":
        import open3d as o
        reg = o.pipelines.registration
        clouds = [o.geometry.PointCloud(o.utility.Vector3dVector(x)) for x in (a,b)]
        fit = reg.registration_icp(*clouds,max_pair_mm,T,reg.TransformationEstimationPointToPoint(False),
                                   reg.ICPConvergenceCriteria(max_iteration=rounds))
        pairs = np.asarray(fit.correspondence_set)
        if len(pairs) < 4:
            raise ValueError("Insufficient matches")
        for pts in (a[pairs[:, 0]], b[pairs[:, 1]]):
            if np.linalg.matrix_rank(pts - pts.mean(0)) < 2:
                raise ValueError("Insufficient non-collinear inliers")
        transform = np.asarray(fit.transformation).copy()
        rotation = transform[:3, :3]
        if (not np.isfinite(transform).all() or np.linalg.det(rotation) <= 0 or
                not np.allclose(rotation.T @ rotation, np.eye(3))):
            raise ValueError("Registration did not produce a finite rigid transform")
        return transform
    if backend != "scipy":
        raise ValueError("Unknown backend")
    tree = cKDTree(b)
    for step in range(rounds):
        moved = a@T[:3,:3].T + T[:3,3]
        d, ids = tree.query(moved)
        keep = np.flatnonzero(d <= max_pair_mm)
        keep = keep[np.argsort(d[keep])[:max(4,int(.9*len(keep)))]]
        x, y = moved[keep], b[ids[keep]]
        if len(x)<4 or min(np.linalg.matrix_rank(q-q.mean(0)) for q in (x,y)) < 2:
            raise ValueError("Insufficient non-collinear inliers")
        R = Rotation.align_vectors(y-y.mean(0), x-x.mean(0))[0].as_matrix()
        delta = np.eye(4)
        delta[:3,:3] = R
        delta[:3,3] = y.mean(0) - R@x.mean(0)
        T = delta@T
        if np.linalg.norm(delta-np.eye(4)) < 1e-10:
            break
    return T


def subtract_mesh(body, tools):
    """Mesh-only boolean via Manifold. Keep every input unchanged."""
    import trimesh as tr
    items = [body,*tools]
    if len(items)<2 or not all(m.is_volume for m in items):
        raise ValueError("Supply valid oriented volumes")
    result = tr.boolean.difference(items, engine="manifold",check_volume=True)
    if not result.is_volume:
        raise ValueError("Boolean failed")
    return result


def cadquery_loft(sections):
    """Inputs are pre-aligned CadQuery Wire objects in depth order."""
    import cadquery as cq
    solid = cq.Solid.makeLoft(list(sections), ruled=False)
    if not solid.isValid() or solid.Volume()<=0:
        raise ValueError("Loft failed")
    return solid


def unify_occt(shape):
    """Only on a copy without protected edges. Validate against original sections afterwards."""
    from OCP.ShapeUpgrade import ShapeUpgrade_UnifySameDomain
    from OCP.BRepCheck import BRepCheck_Analyzer
    op = ShapeUpgrade_UnifySameDomain(shape,True,True,False)
    op.Build()
    out = op.Shape()
    if out.IsNull() or not BRepCheck_Analyzer(out).IsValid():
        raise ValueError("Invalid unified shape")
    return out


def distance_igl(points, mesh):
    import igl
    import numpy as np
    squared, _, _ = igl.point_mesh_squared_distance(np.asarray(points,float),
                                                    np.asarray(mesh.vertices,float),
                                                    np.asarray(mesh.faces,np.int32))
    return np.sqrt(np.maximum(0,squared))


def fit_patch(points, nu, nv, controls_u, controls_v):
    """Order samples by u, then v. Use a regular rectangular patch without holes."""
    from geomdl import fitting
    if len(points)!=nu*nv or not (4<=controls_u<nu and 4<=controls_v<nv):
        raise ValueError("Check grid size and cubic patch control counts")
    return fitting.approximate_surface(list(points),nu,nv,3,3,
           ctrlpts_size_u=controls_u,ctrlpts_size_v=controls_v,centripetal=True)


if __name__ == "__main__":
    for item in inventory():
        print(item["repo"], item["status"], sep=" | ")
