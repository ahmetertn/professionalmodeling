# Modeling workflow and acceptance tests

## Set the reference

Work in millimetres with Z up. Identify the principal axis and protected landmarks. Keep raw measurements and the transformation into the working frame. To refine a rough registration use `adapters.align_scan(moving, fixed, max_pair_mm, initial)`. It accepts two point arrays and a rigid 4 x 4 transform. The default backend trims distant pairs. Verify results on reserved landmarks. Never align away an intentional dimensional change.

## Curves and surface construction

- `sections.py` samples 2 to 98 percent of the length. Inspect the ends separately. CSV width and height are outer envelopes. Holes, multiple contours and isolated scan noise need review. The four cubic guides can overshoot between stations. Check them against additional sections.
- In a millimetre 3DM name two to forty closed, smooth perimeter curve **objects** in vertical order, starting at `RAIL_01`. Transverse scan sections are separate construction information. Choose matching seams and verify the location of important landmarks throughout.
- `sidewall.py` samples approximate arc length, checks direction, uses periodic cubic interpolation around the perimeter and up to cubic interpolation across rails. With `--simplify` it tries progressively denser compatible layouts under the same sampled limit. It checks the supplied rails, not all intermediate geometry. Review twisting, bulges, folds and draft before trimming and joining. Split patches at intentional creases.
- `zebra.py` writes a UV diagnostic with synthetic reflection bands. Try multiple view vectors. Inspect the actual joins in Rhino with Zebra, curvature analysis, a fine display mesh and sections. Check trim boundaries and normals before touching the CAD model.

## Rebuild the pattern

1. **Read the evidence.** Compare several intact repeats and cross sections. Record the motif, pitch direction, relief depth, borders, land widths, draft and returns. Separate measured values from design choices. If a finished CAD example is supplied, inspect its layer visibility, curves, surfaces and solids. Transfer the method only.
2. **Make a fair blank.** Trace editable perimeter templates and longitudinal rocker, seat and side profiles. Preserve asymmetry and mating areas. Inspect sections between stations. Suppress scan noise at the guide stage. Keep measured texture residuals outside the final geometry.
3. **Lay out the applicable features.** Leave smooth zones clear. Use physical spacing, an explicit seam and a consistent frame. For a woven wrap, construct the cord cross section, alternating lay when present, an integer number of twists around the guide, and clean starts and endings at the welt. Use a plain rib profile for parallel fluting. For irregular textures, build a representative clean motif or bounded texture field from the design evidence.
4. **Draw the tread in plan.** Define a border and reserve smooth islands and lettering. Reconstruct the actual motif with closed curves. For diagonal ribs, trace the centre band and its turns, measure normal spacing on both wings and clip to the inner border. Check both sides of each narrow gap. Rework tiny remnants explicitly. Draw each root, drafted flank, small bevel and contact land as separate profile levels. Keep crisp breaks through tessellation. Avoid global smoothing across edges.
5. **Conform and assemble.** Lift each profile level onto the rocker. Keep the flat plan, lifted root and land outlines, and cutters on distinct layers. Build side faces between matched loops. Trim and join the lands, walls and recesses. Avoid coincident internal faces. Redraw legible markings from outlines. Mark missing pocket floors as estimates and keep their depths editable.
6. **Review before export.** Check the crest, valley and land in section, then inspect neutral shaded close-ups at the toe, waist, heel and seam. Verify the relief survives a change of material and display mesh. Check for folded normals even on valid solids, especially at cap transitions. Compare control dimensions and changed relief separately. Record both distance directions and the reason for intentional differences. Preserve failed gates and unresolved unknowns.

### Geometry helpers

Import from `scripts/relief.py` with the scripts directory on the Python path. Supply all dimensions from the current brief or design study. Use the general commands for other geometry. These functions return construction data for the next modeling step.

- `cord_grid(wall, outward, repeats=..., pitch=..., height=..., fade=..., turns=..., stagger=...)` takes a fair XYZ grid and corresponding outward vectors. Include a duplicate closing station. Order levels from upper guide to lower welt. Choose pitch along the wall, height along the supplied vectors and fade length at both edges in mm. Turns and stagger are cycles across and between rows. The first guide sets the repeat spacing. Check crowding at other levels. Feed the returned grid to `sidewall.fit` with increasing perimeter and level parameters, then check between knots. A displaced sleeve still needs trimming and joining.
- `tread_sections(outline, profile, rocker, max_segment=...)` accepts a clipped Shapely polygon and a scalar function of X and Y. For a downward-facing tread use increasing insets and decreasing Z offsets from root to land. Use radii on the input outline where designed. This helper uses in-plane offsets and vertical heights. For normal-depth designs use a local surface frame instead. Inspect corners and minimum widths even when offsets succeed. Recreate analytic arcs and tangencies where required. Sampled loops alone do not establish exact CAD continuity. Match holes by containment and align seams before lofting. Never pair unequal loops by vertex index.
- For a plain side and isolated lugs, omit the cord generator. For a true sharp vertical wall, build matching outlines on separate levels directly. The inset helper expects increasing offsets.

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

Run `python scripts/repair.py input.stl clean.stl --tolerance 0.01` only when exact duplicate or degenerate faces and inconsistent winding are unintended. It refuses open and disconnected candidates, reopens its output and compares sampled distances. It never fills designed gaps. For design reconstruction, correct the generating curves or feature profiles and regenerate the affected geometry. Keep the source and previous revision intact.

Deliver the editable geometry and guides, critical views, approved deviations and JSON report. Label assumptions and skipped checks. Record revisions using [the case template](revisions.md).
