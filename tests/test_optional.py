"""Analytic checks for optional modeling libraries. No model files or services needed."""
import math
import sys
import unittest
from importlib.util import find_spec
from pathlib import Path

import numpy as np
import trimesh as tr

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import adapters


def requires(module):
    return unittest.skipUnless(find_spec(module), f"Optional module {module} is unavailable")


class OptionalGeometry(unittest.TestCase):
    @requires("geomdl")
    def test_cubic_patch(self):
        points = [[float(u), float(v), 1 + 0.5 * u - 0.25 * v]
                  for u in range(7) for v in range(6)]
        surface = adapters.fit_patch(points, 7, 6, 5, 4)
        self.assertEqual((surface.degree_u, surface.degree_v), (3, 3))
        for u, v in [(0, 0), (0.2, 0.8), (0.9, 0.35), (1, 1)]:
            x, y = 6 * u, 5 * v
            np.testing.assert_allclose(surface.evaluate_single((u, v)),
                                       [x, y, 1 + x / 2 - y / 4], atol=1e-8)

    @requires("manifold3d")
    def test_through_slot(self):
        body = tr.creation.box([10, 8, 2])
        tool = tr.creation.box([2, 4, 6])
        cut = adapters.subtract_mesh(body, [tool])
        self.assertTrue(cut.is_volume)
        self.assertAlmostEqual(cut.volume, 144)
        self.assertEqual(cut.euler_number, 0)
        self.assertAlmostEqual(body.volume, 160)

    @requires("igl")
    def test_unsigned_distance(self):
        mesh = tr.creation.box([2, 2, 2])
        points = [[0, 0, 0], [1, 0, 0], [2, 2, 1], [1, 1, 4]]
        np.testing.assert_allclose(adapters.distance_igl(points, mesh),
                                   [1, 0, math.sqrt(2), 3], atol=1e-9)

    @requires("igl")
    def test_cross_check(self):
        from geometry import compare
        from unittest.mock import patch
        mesh = tr.creation.box([2, 2, 2])
        result = compare(mesh, mesh, 200, 0.1, agreement=1e-7)
        self.assertTrue(result["passed"])
        self.assertTrue(result["model_to_scan_mm"]["cross_check"]["passed"])
        with patch.object(adapters, "distance_igl", return_value=np.full(200, 0.11)):
            result = compare(mesh, mesh, 200, 0.1, agreement=0.2)
            self.assertFalse(result["passed"])
            self.assertEqual(result["scan_to_model_mm"]["cross_check"]["classification_changes"], 200)
        with patch.object(adapters, "distance_igl", return_value=np.full(200, 0.01)):
            self.assertFalse(compare(mesh, mesh, 200, 0.1, agreement=0.001)["passed"])

    @requires("open3d")
    def test_registration(self):
        fixed = np.random.default_rng(40).normal(size=(200, 3))
        delta = np.array([0.01, -0.015, 0.02])
        fit = adapters.align_scan(fixed + delta, fixed, 0.15, np.eye(4), backend="open3d")
        np.testing.assert_allclose(fit[:3, :3], np.eye(3), atol=1e-7)
        np.testing.assert_allclose(fit[:3, 3], -delta, atol=1e-7)

    @requires("open3d")
    def test_ambiguous_registration(self):
        line = np.column_stack((np.arange(10), np.zeros((10, 2))))
        for backend in ("open3d", "scipy"):
            with self.subTest(backend=backend), self.assertRaises(ValueError):
                adapters.align_scan(line, line, 0.1, np.eye(4), backend=backend)

    @requires("cadquery")
    def test_loft_volume(self):
        import cadquery as cq
        wires = [cq.Workplane("XY", origin=(0, 0, z)).circle(r).val()
                 for z, r in [(0, 3), (6, 2)]]
        loft = adapters.cadquery_loft(wires)
        self.assertAlmostEqual(loft.Volume(), 38 * math.pi, places=5)

    @requires("cadquery")
    def test_merge_coplanar(self):
        import cadquery as cq
        a = cq.Workplane("XY").box(2, 2, 2).val()
        b = a.translate((2, 0, 0))
        joined = a.fuse(b)
        before = len(joined.Faces())
        merged = cq.Shape.cast(adapters.unify_occt(joined.wrapped))
        self.assertGreater(before, 6)
        self.assertEqual(len(merged.Faces()), 6)
        self.assertAlmostEqual(merged.Volume(), 16)
        self.assertEqual(len(joined.Faces()), before)

    @requires("build123d")
    def test_parametric_box(self):
        from build123d import Box
        self.assertAlmostEqual(Box(2, 3, 4).volume, 24)


if __name__ == "__main__":
    unittest.main()
