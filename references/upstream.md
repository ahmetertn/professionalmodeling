# Upstream projects

Each source is pinned in [sources.json](sources.json) and in the public repository as a Git submodule under `upstream/`. The pins identify reviewed source locations. They do not install applications, enable paid services, or guarantee runtime compatibility. Use each project's own build instructions and license. Keep model files out of the dependency directories.

| Project | Connection | Modeling use |
| --- | --- | --- |
| [FreeCAD/FreeCAD](https://github.com/FreeCAD/FreeCAD/tree/a0659e0f9d7b04e08549308fed7f3911e0911843) | Desktop tool | Rebuild constrained sections in Sketcher and compare Part lofts. |
| [isl-org/Open3D](https://github.com/isl-org/Open3D/tree/d40a92d1f0631093bb624a79da2f56242b1be72b) | Optional Python adapter | Rigid registration using align_scan with the open3d backend. |
| [PointCloudLibrary/pcl](https://github.com/PointCloudLibrary/pcl/tree/24cd10c256f381353e0aa9cd4a7732f3379348ad) | Method reference | Fit individual, locally planar B-spline patches with surface_on_nurbs. |
| [CadQuery/cadquery](https://github.com/CadQuery/cadquery/tree/037c089c891b346ef7522dafad7cbea5d933f960) | Optional Python adapter | Build a loft from closed wires with cadquery_loft. |
| [wjakob/instant-meshes](https://github.com/wjakob/instant-meshes/tree/7b3160864a2e1025af498c84cfed91cbfb613698) | Desktop tool | Use a field-aligned mesh as a topology guide, preserve the source. |
| [CGAL/cgal](https://github.com/CGAL/cgal/tree/172aae39f218cfe9bb05b58dc1190b9f40b8f9b8) | Method reference | Run Polygon Mesh Processing self-intersection and bounded Hausdorff checks. |
| [cnr-isti-vclab/meshlab](https://github.com/cnr-isti-vclab/meshlab/tree/71e7b0b53cd98f520f84cb17b31bac6f1ef947cc) | Desktop tool | Visually isolate mesh defects and inspect connected components. |
| [libigl/libigl](https://github.com/libigl/libigl/tree/fef4d6da6a192c91eed6b269c3e9c420c495907a) | Optional Python adapter | Cross-check point-to-triangle distances with distance_igl. |
| [CloudCompare/CloudCompare](https://github.com/CloudCompare/CloudCompare/tree/5a641750bb552cd4338b386d135f35ede65e5c4e) | Desktop tool | Inspect signed cloud-to-mesh distances after rigid registration. |
| [Open-Cascade-SAS/OCCT](https://github.com/Open-Cascade-SAS/OCCT/tree/e9852726ce12451b667fa3f35cd72380b108970e) | Optional Python adapter | Use unify_occt through OCP with explicit post-validation. |
| [elalish/manifold](https://github.com/elalish/manifold/tree/109f27b81085efb04e04e21b19290db238225ac7) | Optional Python adapter | Subtract closed mesh tools through subtract_mesh. |
| [orbingol/NURBS-Python](https://github.com/orbingol/NURBS-Python/tree/2d19713a5e097ae99fda38b02b9b35d58c2aeb13) | Optional Python adapter | Fit a cubic patch from a rectangular sample grid with fit_patch. |
| [mcneel/compute.rhino3d](https://github.com/mcneel/compute.rhino3d/tree/f7c4be13857d3543b6d4130f4646fe311d7c22f2) | Method reference | Optional RhinoCommon automation on an authorized local compute host. |
| [tomate44/CurvesWB](https://github.com/tomate44/CurvesWB/tree/304dec2999b252d04a03ce0976675f84b9636c9b) | Method reference | Interpolate crossing profiles and guides using Gordon Surface. |
| [mcneel/rhino3dm](https://github.com/mcneel/rhino3dm/tree/0fee4d8914752223dbdf7da78bc8758ff1cb12b0) | Core Python library | Read, construct and inspect native 3DM geometry. |
| [mikedh/trimesh](https://github.com/mikedh/trimesh/tree/b185452cfbb1059bb17349df0f5f41c30d44d582) | Core Python library | Extract sections, measure proximity, evaluate rays and inspect meshes. |
| [cnr-isti-vclab/PyMeshLab](https://github.com/cnr-isti-vclab/PyMeshLab/tree/9c30334547750bcbe7126278b16739349643d04b) | Core Python library | Select self-intersections and non-manifold vertices. |
| [build123d/build123d](https://github.com/build123d/build123d/tree/1b696a95e791140e7546b49b4eb3717601f9bca3) | Method reference | Use parametric sketches and ordered section lofts as an alternate CAD route. |
| [peterzask/freecad-shoe-last-wb](https://github.com/peterzask/freecad-shoe-last-wb/tree/59d1db3b48b460634f1504ddab7d1a1f33be05d7) | Method reference | Review footwear last landmarks and cross-section constraints. |
| [dnewcome/3dp-shoes](https://github.com/dnewcome/3dp-shoes/tree/ee5a925d2482a5b4ebe0301317b5ae26707b4f11) | Method reference | Review perimeter, sidewall and motif parameter separation for footwear. |

## Working with dependencies

- Run `python scripts/adapters.py` to check module discovery and PATH. A module being found only establishes availability to that interpreter. Check the version and run a smoke test before accepting output.
- Fetch an individual source from a Git clone with `git submodule update --init --depth 1 -- upstream/Open3D`. Replace the directory name with the last part of the GitHub repository name. Source checkouts and installed packages are independent. The standalone agent copy can use the pinned links directly.
- For optional backends, follow the [extended setup](../README.md#extended-checks). The [version list](../requirements-optional.txt) targets Windows x64 with Python 3.10. Use a clean environment. CadQuery 2.7 and build123d 0.10 share a single OCP 7.8 binding in this profile. Keep other versions in separate environments and test them independently.
- For PCL, use the on_nurbs build option and fit a locally planar subset. For CloudCompare, use the aligned cloud as compared data and a tessellated reference as target. Check target normals before interpreting signs. For CGAL, use a bounded two-way mesh distance when a sampled maximum is inadequate.
- Keep Rhino Compute disabled unless an authorized host is available. The Rhino helper runs locally. Check external code, data handling and licenses before redistribution.

## Verification status

The initial verification exercised RhinoCommon in Rhino 8, the default SciPy rigid alignment, rhino3dm, Trimesh, PyMeshLab, the image renderer and the geometry test suite. Run [the optional test suite](../tests/test_optional.py) to verify local backends. It checks known geometry and rejected inputs. Application discovery, source availability and successful import alone do not establish correct geometry. Desktop applications and remote services require separate verification.
