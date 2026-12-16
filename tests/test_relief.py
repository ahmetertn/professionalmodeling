"""Synthetic relief fixtures, independent of a particular shoe or scan."""
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import rhino3dm as r
from shapely.geometry import Polygon, box

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from relief import cord_grid, tread_sections
from sidewall import fit


class ReliefTests(unittest.TestCase):
    def setUp(self):
        theta = np.linspace(0, 2 * np.pi, 129)
        outward = np.column_stack((np.cos(theta), np.sin(theta), np.zeros_like(theta)))
        outward[-1] = outward[0]
        self.normal = np.repeat(outward[:, None, :], 81, axis=1)
        self.wall = self.normal * 25
        self.wall[:, :, 2] = np.linspace(12, 0, 81)
        self.spec = dict(repeats=8, pitch=3, height=.7, fade=.9, turns=.5)

    def test_wrap_seam_edges_and_alternating_lay(self):
        out = cord_grid(self.wall, self.normal, **self.spec)
        np.testing.assert_array_equal(out[0], out[-1])
        np.testing.assert_array_equal(out[:, [0, -1]], self.wall[:, [0, -1]])
        relief = np.linalg.norm(out - self.wall, axis=2)
        self.assertAlmostEqual(relief.max(), self.spec["height"])
        np.testing.assert_allclose(relief[:, 20::20], 0, atol=1e-12)
        # Compare the two inner courses away from the end fades.
        np.testing.assert_allclose(relief[:, 25], relief[::-1, 45], atol=1e-12)
        self.assertGreater(np.ptp(relief[:, 25] - relief[:, 45]), .05)
        # At 0.75 mm the first course is still in the 0.9 mm blend.
        t = .75 / self.spec["fade"]
        np.testing.assert_allclose(relief[:, 5], relief[:, 45] * t*t*(3-2*t), atol=1e-12)

    def test_periodic_surface_round_trip(self):
        grid = cord_grid(self.wall, self.normal, **self.spec)
        surf = fit(grid, np.arange(len(grid)), np.arange(grid.shape[1]))
        with TemporaryDirectory() as folder:
            path = str(Path(folder) / "wrap.3dm")
            doc = r.File3dm()
            doc.Settings.ModelUnitSystem = r.UnitSystem.Millimeters
            doc.Objects.AddSurface(surf)
            self.assertTrue(doc.Write(path, 7))
            loaded = r.File3dm.Read(path)
            s = loaded.Objects[0].Geometry
            self.assertTrue(s.IsValid and s.IsPeriodic(0))
            for i, j in [(0, 0), (31, 25), (128, 79)]:
                self.assertLess(s.PointAt(i, j).DistanceTo(r.Point3d(*grid[i, j])), 1e-8)

    def test_invalid_wrap(self):
        for override in [dict(repeats=2.5), dict(repeats=100), dict(fade=7), dict(height=-1)]:
            with self.assertRaises(ValueError):
                cord_grid(self.wall, self.normal, **(self.spec | override))
        with self.assertRaises(ValueError):
            cord_grid(self.wall[:-1], self.normal[:-1], **self.spec)
        with self.assertRaises(ValueError):
            cord_grid(self.wall, self.normal * 0, **self.spec)

    def test_rib_flanks_hole_and_rocker(self):
        rib = box(-10, -4, 10, 4).difference(box(-1, -1, 1, 1))
        profile = [(0, 1.3), (.2, .25), (.3, .05), (.4, 0)]
        levels = tread_sections(rib, profile, lambda x, y: .01*x*x, max_segment=.75)
        self.assertEqual(len(levels), 4)
        for (outer, hole), (inset, height) in zip(levels, profile):
            self.assertAlmostEqual(np.ptp(outer[:, 1]), 8 - 2*inset)
            self.assertAlmostEqual(np.ptp(hole[:, 0]), 2 + 2*inset)
            for ring in (outer, hole):
                np.testing.assert_array_equal(ring[0], ring[-1])
                np.testing.assert_allclose(ring[:, 2], height + .01*ring[:, 0]**2)

    def test_bad_ribs(self):
        for p in [box(0, 0, 5, .5), Polygon([(0, 0), (5, 4), (0, 4), (5, 0)]),
                  box(0, 0, 4, 4).union(box(4, 1.9, 6, 2.1)).union(box(6, 0, 10, 4))]:
            with self.assertRaises(ValueError):
                tread_sections(p, [(0, 1), (.3, 0)], lambda x, y: 0, max_segment=.2)
        for bad in [[(0, 1), (.3, .2), (.4, .5)], [(0, 1), (0, .5)], [(.1, 0), (.2, 1)]]:
            with self.assertRaises(ValueError):
                tread_sections(box(0, 0, 8, 8), bad, lambda x, y: 0, max_segment=.5)


if __name__ == "__main__":
    unittest.main()
