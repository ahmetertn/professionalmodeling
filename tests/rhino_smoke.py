"""Synthetic checks for the Rhino 8 Python editor. Put scripts on the import path."""
import Rhino.Geometry as G
from rhino_tools import seam, pattern_check, merge_planes, rails_from_sections

a=G.PlaneSurface(G.Plane.WorldXY,G.Interval(0,2),G.Interval(0,1))
b=G.PlaneSurface(G.Plane.WorldXY,G.Interval(0,2),G.Interval(1,2))
rail=G.LineCurve(G.Point3d(0,1,0),G.Point3d(2,1,0))
assert seam(a,b,rail,.01,.5,.001,9)["sampled_G2"]
line=G.LineCurve(G.Point3d(1,0,0),G.Point3d(1,2,0))
assert len(pattern_check([rail,line],.1,.001))==1
joined=G.Brep.JoinBreps([a.ToBrep(),b.ToBrep()],.001)[0]
assert merge_planes(joined,.001,.1)[1]["after"]==1 and joined.Faces.Count==2
assert len(rails_from_sections([rail,G.LineCurve(G.Point3d(0,0,0),G.Point3d(2,0,0))]))==1
plane=G.PlaneSurface(G.Plane.WorldXY,G.Interval(-2,2),G.Interval(-2,2))
rail=G.LineCurve(G.Point3d(0,0,0),G.Point3d(0,0,2))
plane=G.PlaneSurface(G.Plane.WorldYZ,G.Interval(-2,2),G.Interval(0,2))
cyl=G.Cylinder(G.Circle(G.Point3d(4,0,0),4),2).ToNurbsSurface()
result=seam(plane,cyl,rail,.01,.1,.002,9)
print(result)
assert result['sampled_G1'] and not result['sampled_G2']
perp=G.PlaneSurface(G.Plane.WorldZX,G.Interval(0,2),G.Interval(-2,2))
result=seam(plane,perp,rail,.01,.1,.002,9)
assert result['sampled_G0'] and not result['sampled_G1']
print('Right angle detected')
print("Rhino checks passed")
