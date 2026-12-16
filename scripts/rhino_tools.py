"""Rhino 8 Python 3. Pass explicit geometry. No document mutation or selection changes."""
import math
import Rhino.Geometry as G


def dot(a, b):
    return a.X*b.X + a.Y*b.Y + a.Z*b.Z


def merge_planes(brep, tolerance, angle_degrees):
    """Return a candidate duplicate. Caller verifies protected edges and deviation."""
    if not (brep.IsValid and tolerance > 0 and 0 < angle_degrees < 90):
        raise ValueError("Check input and tolerances")
    clone = brep.DuplicateBrep()
    changed = clone.MergeCoplanarFaces(tolerance, math.radians(angle_degrees))
    if not clone.IsValid or clone.IsSolid != brep.IsSolid or clone.IsManifold != brep.IsManifold:
        raise ValueError("Topology changed unexpectedly")
    return clone, dict(changed=bool(changed), before=brep.Faces.Count, after=clone.Faces.Count)


def principal_data(surface, p):
    ok, u, v = surface.ClosestPoint(p)
    if not ok:
        raise ValueError("Projection failed")
    if isinstance(surface, G.BrepFace) and surface.IsPointOnFace(u, v) == G.PointFaceRelation.Exterior:
        raise ValueError("Point projects outside the trimmed face")
    c = surface.CurvatureAt(u, v)
    if c is None or not c.Normal.IsValid or c.Normal.IsTiny():
        raise ValueError("Singular surface sample")
    return c


def seam(a, b, rail, gap_mm, angle_deg, curvature_inv_mm, samples=65):
    """Compare projected points, tangent planes and normal curvature across a joint."""
    if samples < 3 or min(gap_mm, angle_deg, curvature_inv_mm) < 0:
        raise ValueError("Check limits")
    rows = []
    for i in range(samples):
        t = rail.Domain.ParameterAt(i/(samples-1.0))
        p = rail.PointAt(t)
        ca, cb = principal_data(a,p), principal_data(b,p)
        na, nb = ca.Normal, cb.Normal
        sign = 1 if dot(na, nb) >= 0 else -1
        angle = math.degrees(math.acos(min(1, abs(dot(na, nb)))))
        gap = max(ca.Point.DistanceTo(cb.Point), ca.Point.DistanceTo(p), cb.Point.DistanceTo(p))
        # Compare all entries of the shape operator in a common seam-aligned frame.
        def shape(c, orientation):
            normal = c.Normal * float(orientation)
            cross = G.Vector3d.CrossProduct(normal, rail.TangentAt(t))
            if not cross.Unitize():
                raise ValueError("Invalid rail tangent")
            frame = [G.Vector3d.CrossProduct(cross, normal), cross]
            return [orientation * sum(c.Kappa(k)*dot(frame[u], c.Direction(k))*
                    dot(frame[v], c.Direction(k)) for k in (0,1))
                    for u,v in ((0,0),(0,1),(1,1))]
        curvature = max(abs(x-y) for x,y in zip(shape(ca,1),shape(cb,sign)))
        if not all(math.isfinite(x) for x in (gap,angle,curvature)):
            raise ValueError("Non-finite seam sample")
        rows.append((gap,angle,curvature,t))
    g, ang, k = [max(r[j] for r in rows) for j in range(3)]
    g0 = g <= gap_mm
    g1 = g0 and ang <= angle_deg
    return dict(sampled_G0=g0, sampled_G1=g1, sampled_G2=g1 and k<=curvature_inv_mm,
                gap_mm=g, normal_angle_deg=ang, curvature_delta_inv_mm=k, samples=samples,
                worst_parameters=[max(rows,key=lambda row:row[j])[-1] for j in range(3)])


def pattern_check(curves, clearance, tolerance):
    """Exact curve intersection queries and Rhino closest pairs on 3D outlines."""
    if clearance < 0 or tolerance <= 0 or len(curves)<2:
        raise ValueError("Supply two or more curves and valid limits")
    issues = []
    for i,a in enumerate(curves):
        if not a.IsValid:
            raise ValueError("Invalid curve")
        for j in range(i+1,len(curves)):
            b = curves[j]
            hits = G.Intersect.Intersection.CurveCurve(a,b,tolerance,tolerance)
            ok, pa, pb = a.ClosestPoints(b)
            if not ok or hits is None:
                raise ValueError("Indeterminate distance")
            d = pa.DistanceTo(pb)
            if hits.Count or d < clearance:
                issues.append(dict(pair=[i,j],intersections=hits.Count,gap_mm=d))
    return issues


def rails_from_sections(sections):
    """Create editable loft candidates from consistently directed section curves."""
    if len(sections)<2 or not all(c.IsValid for c in sections):
        raise ValueError("Two or more valid sections required")
    result = G.Brep.CreateFromLoft(sections,G.Point3d.Unset,G.Point3d.Unset,G.LoftType.Normal,False)
    if not result or not all(b.IsValid for b in result):
        raise ValueError("Review section order, orientation and seams")
    return list(result)
