# Modeling workflow and acceptance tests

## Set the reference

Work in millimetres with Z up. Identify the principal axis and protected landmarks. Keep raw measurements and the transformation into the working frame. To refine a rough registration use `adapters.align_scan(moving, fixed, max_pair_mm, initial)`. It accepts two point arrays and a rigid 4 x 4 transform. The default backend trims distant pairs. Verify results on reserved landmarks. Never align away an intentional dimensional change.

## Curves and surface construction

- `sections.py` samples 2 to 98 percent of the length. Inspect the ends separately. CSV width and height are outer envelopes. Holes, multiple contours and isolated scan noise need review. The four cubic guides can overshoot between stations. Check them against additional sections.
- In a millimetre 3DM name two to forty closed, smooth perimeter curve **objects** in vertical order, starting at `RAIL_01`. Transverse scan sections are separate construction information. Choose matching seams and verify the location of important landmarks throughout.
- `sidewall.py` samples approximate arc length, checks direction, uses periodic cubic interpolation around the perimeter and up to cubic interpolation across rails. With `--simplify` it tries progressively denser compatible layouts under the same sampled limit. It checks the supplied rails, not all intermediate geometry. Review twisting, bulges, folds and draft before trimming and joining. Split patches at intentional creases.
- `zebra.py` writes a UV diagnostic with synthetic reflection bands. Try multiple view vectors. Inspect the actual joins in Rhino with Zebra, curvature analysis, a fine display mesh and sections. Check trim boundaries and normals before touching the CAD model.

## Rhino 8 helpers

Load `scripts/rhino_tools.py` in Rhino's Python 3 editor or put that scripts directory on the Python path. Pass explicit geometry objects. The functions return candidates in memory. Add an accepted result to a new layer only after comparison. The synthetic Rhino test can run from the Python 3 editor with the scripts directory on the path.

| Operation | Checks and limits |
| --- | --- |
| `merge_planes(brep, tolerance, angle_degrees)` | Returns a duplicate and face counts. Protect parting lines and trim edges before accepting global coplanar merges. |
| `seam(a, b, rail, gap_mm, angle_deg, curvature_inv_mm)` | Supply adjacent faces and their intended common curve. Check paired positions, aligned normals and shape operators at sampled points. Projection to a nearby surface does not establish adjacency. Verify trimmed topology separately. |
| `pattern_check(curves, clearance, tolerance)` | Checks intersections and closest distances between pairs of 3D curves. Use small neighboring groups. Check nested regions, overlap of filled areas and actual cutter volumes separately. |
| `rails_from_sections(sections)` | Returns loft candidates from ordered profiles. Inspect all returned pieces and their seams. |

## Model inspection

Use `inspect_model.py --help`. Exit codes are 0 for passed requested gates, 1 for measurable failure and 2 for an incomplete inspection or invalid command. A draft screen provides information outside the pass calculation.

- A 3DM solid check requires one visible, valid, manifold solid Brep in millimetres. Curves are counted separately. Isolate a designated assembly part for this test. A 3DM containing just the open sidewall is expected to fail.
- Mesh checks merge only exactly coincident coordinates. They flag open edges, multi-use edges, non-manifold vertices, duplicate faces, zero-area triangles, inconsistent orientation, disconnected components and intersecting faces. Face numbers describe the loaded mesh.
- `--reference scan.stl --tolerance 0.1 --samples 5000 --map review.ply` compares both directions using deterministic area-weighted samples and closest triangles. The output map shows the reference-to-model direction, green at zero and red at or above the limit. Inspect missing coverage, protected small features and changed regions separately. These statistics are unsigned sample estimates.
- `--wall 1.2` casts inward normal rays on a closed mesh. A short hit flags a candidate for review. Check endpoints and opposition cosine in the report. Values near one suggest opposing faces. Oblique hits at grooves may indicate edges. Use perpendicular sections to confirm. This is not an exact global minimum.
- `--pull 0 0 1 --angle 2` groups signed draft angles relative to the specified pull vector. Inspect each mold half, parting line and actual visibility along the pull. Negative normals alone do not prove undercuts.
- The pass percentage counts passed test groups divided by requested measurable groups. One failed group rejects the result. Missing checks are never converted to a score. Choose limits from the job rather than copying examples.

## Correction and delivery

Run `python scripts/repair.py input.stl clean.stl --tolerance 0.01` only when exact duplicate or degenerate faces and inconsistent winding are unintended. It refuses open and disconnected candidates, reopens its output and compares sampled distances. It never fills designed gaps. Rebuild missing or intersecting faces on the source geometry. Keep original details until a measured revision passes.

Deliver the editable geometry and guides, critical views, approved deviations and JSON report. Label assumptions and skipped checks. Record revisions using [the case template](revisions.md).
