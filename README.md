# Professional Modeling

Use scans as dimensional references. Rebuild the fair body, sidewall and tread from editable design curves. Inspect shape changes, joins and mesh defects before accepting a revision. Developed around Rhino and footwear design, with no fixed pattern or model-specific dimensions.

**[Modeling instructions](SKILL.md)** · **[Tool guide](references/workflow.md)** · **[20 source projects](references/upstream.md)** · **[Revision log template](references/revisions.md)**

## What you can run

| Task | Tool | Output |
| --- | --- | --- |
| Extract sections | `scripts/sections.py` | A layered 3DM, four NURBS guides and station measurements in CSV |
| Build a sidewall | `scripts/sidewall.py` | One periodic NURBS surface from ordered closed rails, with optional control reduction |
| Rebuild relief | [Pattern construction](references/workflow.md#rebuild-the-pattern) · `scripts/relief.py` | A periodic cord grid or nested tread outlines lifted onto a rocker |
| Review a joint | `scripts/rhino_tools.py` | Sampled G0, G1 and G2 results, pattern intersection pairs, lofts and coplanar merge candidates in Rhino 8 |
| Examine reflections | `scripts/zebra.py` | UV reflection bands on one complete surface |
| Evaluate the model | `scripts/inspect_model.py` | JSON checks and an optional PLY deviation map |
| Clean up a mesh | `scripts/repair.py` | A new file after exact cleanup, orientation repair and two-way distance checks |
| Select a backend | `scripts/adapters.py` | Local availability checks, rigid ICP and optional library adapters |

## Quick start

Use a clean Python environment with compatible wheels. The core was exercised with Python 3.10 on Windows. Rhino-specific functions run inside Rhino 8 Python 3.

```sh
git clone https://github.com/ahmetertn/professionalmodeling.git
cd professionalmodeling
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python scripts/adapters.py
```

To use the instructions in a compatible agent, place the repository under its skills directory as `professionalmodeling`, or open `SKILL.md` from the project. The core commands do not depend on a specific assistant.

## Extended checks

In a fresh Windows x64 Python 3.10 virtual environment, run the commands below from the repository root. The optional list includes the core packages. Keep the CAD bindings together at compatible versions. Installing a second OCP distribution into the same environment can replace shared files even when `pip check` passes.

```sh
python -m pip install -r requirements-optional.txt
python -m pip check
python -m unittest discover -s tests -v
```

Check the test summary for skips. The optional tests use synthetic geometry to exercise spline fitting, a through-slot cut, point-to-triangle distances, rigid alignment, a frustum loft, coplanar merging and parametric construction. Missing modules are skipped. Installed modules that fail to load count as errors.

## Example session

Start with a scan aligned along X with the heel at the maximum X coordinate. Verify its units first.

```sh
python scripts/sections.py scan.stl sections.3dm --axis X --heel max --stations 31
```

Review the stations in Rhino. Draw and name the closed perimeter rails in a separate millimetre document. Align the seam on each rail with the same landmark. Save as `rails.3dm`.

```sh
python scripts/sidewall.py rails.3dm wall.3dm --stations 192 --simplify --tolerance 0.05
python scripts/zebra.py wall.3dm bands.png --view 1 1 1
```

Redraw the intended relief on the fair blank. Inspect the land edges, terminations and borders on the actual geometry. Review protected dimensions separately from intended texture changes. A small scan distance alone cannot establish finish quality.

After joining the full master and exporting a mesh copy in the original frame, inspect both. Example limits must be replaced by project tolerances.

```sh
python scripts/inspect_model.py master.3dm --report solid.json
python scripts/inspect_model.py model.stl --reference scan.stl --tolerance 0.15 --map deviation.ply --report review.json
```

### Independent distance check

With libigl available, measure the same points with Trimesh and libigl in both directions. The example uses a 0.15 mm shape tolerance and a separate 0.00001 mm numerical agreement limit. Choose both limits for the project.

```sh
python scripts/inspect_model.py model.stl --reference scan.stl --tolerance 0.15 --cross-check 0.00001 --report checked.json
```

The report flags any sample where the engines disagree on acceptance, even if their numerical difference is small. Inspect `cross_check.worst_xyz` in each direction. Agreement between algorithms cannot establish registration accuracy or rule out defects between samples.

## Scope

The tools assist an operator with reconstruction and geometric checks. An incomplete scan, an intentional design change or a sharp crease requires interpretation. A passing sample check cannot establish exact continuity everywhere. Keep private scans, reference images and case notes outside the public source tree.

The upstream projects are pinned independently. They retain their own licenses and installation requirements. Only initialize the sources you intend to inspect. No external service receives model data through the included scripts.

## License

This project's original code and documentation are available under the [MIT License](LICENSE). Third-party projects and dependencies retain their own licenses.
