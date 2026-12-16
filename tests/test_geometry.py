"""Run with python -m unittest discover -s tests -v from the repository root."""
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import trimesh as tr
import rhino3dm as r

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
from geometry import compare, thickness, draft, topology, cad
from adapters import align_scan, inventory
from repair import cleanup
from zebra import zebra


class GeometryTests(unittest.TestCase):
    def setUp(self):
        self.box = tr.creation.box(extents=[6,8,2])

    def test_distances(self):
        moved=self.box.copy().apply_translation([0,0,.2])
        with TemporaryDirectory() as tmp:
            out=Path(tmp)/"sample.ply"
            r1=compare(self.box,moved,250,.1,out)
            self.assertTrue(out.stat().st_size>0)
            self.assertFalse(r1["passed"])
            self.assertAlmostEqual(r1["scan_to_model_mm"]["maximum"],.2)
            self.assertTrue(compare(self.box,self.box,500,.001)["passed"])

    def test_wall_and_draft(self):
        self.assertAlmostEqual(thickness(self.box,400,1)["sampled_min_mm"],2,places=4)
        self.assertFalse(thickness(self.box,200,3)["passed"])
        self.assertEqual(draft(self.box,[0,0,1],2)["low"]["faces"],8)

    def test_topology_and_repair(self):
        self.assertTrue(topology(self.box)["passed"])
        self.box.invert()
        self.assertFalse(topology(self.box)["passed"])
        self.assertTrue(cleanup(self.box).is_volume)
        self.assertLess(self.box.volume,0)
        self.box.update_faces(np.arange(11))
        self.assertEqual(topology(self.box)["defects"]["boundary_edges"],3)
        with self.assertRaises(ValueError):
            cleanup(self.box)

    def test_intersection(self):
        pair=tr.util.concatenate([self.box,self.box.copy().apply_translation([1,1,1])])
        self.assertGreater(topology(pair)["defects"]["intersecting_faces"],0)

    def test_icp(self):
        x=np.random.default_rng(2).normal(size=(100,3))
        shift=np.array([.01,.02,-.03])
        T=align_scan(x,x+shift,.4,np.eye(4))
        np.testing.assert_allclose(T[:3,3],shift,atol=1e-7)
        with self.assertRaises(ValueError):
            align_scan(x,x,1,np.diag([-1,1,1,1]))

    def test_guides_and_surface(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            self.box.export(str(root/"box.stl"))
            def run(*a):
                subprocess.run([sys.executable,str(SCRIPTS/a[0]),*a[1:]],cwd=tmp,check=True)
            run("sections.py","box.stl","sections.3dm","--axis","Y","--heel","min","--stations","7")
            self.assertEqual(len((root/"sections.csv").read_text().splitlines()),8)
            doc=r.File3dm()
            doc.Settings.ModelUnitSystem=r.UnitSystem.Millimeters
            for i in range(4):
                c=r.Circle(r.Point3d(0,0,5*i),22-i).ToNurbsCurve()
                if i==1:
                    c.Reverse()
                a=r.ObjectAttributes()
                a.Name=f"RAIL_{i+1:02d}"
                doc.Objects.AddCurve(c,a)
            doc.Write(str(root/"rings.3dm"),7)
            run("sidewall.py","rings.3dm","wall.3dm","--tolerance","0.01","--simplify")
            wall=r.File3dm.Read(str(root/"wall.3dm"))
            surface=wall.Objects[0].Geometry
            self.assertTrue(surface.IsPeriodic(0))
            self.assertFalse(cad(root/"wall.3dm")["passed"])
            self.assertEqual(zebra(surface,100,20,[1,2,3],7).getextrema(),(27,238))

    def test_sources(self):
        rows=inventory()
        self.assertEqual(len(rows),len({item["repo"] for item in rows}))
        for item in rows:
            self.assertRegex(item["sha"],r"^[0-9a-f]{40}$")


if __name__=="__main__":
    unittest.main()
