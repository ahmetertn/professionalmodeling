"""Inspect geometry and write a machine-readable report. All input lengths must be mm."""
import argparse
import json
import math
from pathlib import Path
from geometry import load_mesh, topology, draft, thickness, compare, cad


def positive(s):
    n = float(s)
    if not 0 < n < math.inf:
        raise argparse.ArgumentTypeError("Use a positive finite number")
    return n


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("model", type=Path)
    p.add_argument("--reference", type=Path, help="Aligned scan mesh")
    p.add_argument("--tolerance", type=positive, help="Two-way sampled distance limit")
    p.add_argument("--cross-check", type=positive, metavar="MM",
                   help="Maximum allowed distance disagreement with libigl")
    p.add_argument("--map", type=Path, help="New scan-to-model .ply heat map")
    p.add_argument("--wall", type=positive, help="Minimum allowed sampled wall")
    p.add_argument("--pull", type=float, nargs=3, help="Draft direction")
    p.add_argument("--angle", type=positive, help="Low draft threshold, degrees")
    p.add_argument("--samples", type=int, default=4000)
    p.add_argument("--report", type=Path)
    a = p.parse_args()
    if not 1 <= a.samples <= 2000000:
        p.error("Specify 1 to 2000000 samples")
    if bool(a.reference) != bool(a.tolerance) or ((a.map or a.cross_check) and not a.reference):
        p.error("Pair --reference and --tolerance before requesting --map or --cross-check")
    if bool(a.pull) != bool(a.angle) or (a.pull and (a.angle>=90 or not all(map(math.isfinite,a.pull)))):
        p.error("Pair --pull and --angle. Use a finite direction and angle below 90")
    for out, suffix in ((a.report,".json"),(a.map,".ply")):
        if out and (out.suffix.lower()!=suffix or out.exists()):
            p.error("Supply a new " + suffix + " path")
    data = dict(model=a.model.name, units="mm", checks={})
    checks = data["checks"]
    try:
        if a.model.suffix.lower()==".3dm":
            if a.wall or a.pull or a.reference:
                raise ValueError("Supply tessellated copies for distance, draft and wall tests")
            checks["single_solid"] = cad(a.model)
        else:
            m = load_mesh(a.model)
            checks["topology"] = topology(m)
            if a.reference:
                checks["deviation"] = compare(load_mesh(a.reference),m,a.samples,a.tolerance,a.map,a.cross_check)
            if a.pull:
                data["draft_screen_only"] = draft(m,a.pull,a.angle)
            if a.wall:
                if not checks["topology"]["passed"]:
                    raise ValueError("Resolve topology before checking thickness")
                checks["normal_rays"] = thickness(m,a.samples,a.wall)
        data["passed"] = all(c["passed"] for c in checks.values())
        data["check_pass_percent"] = round(sum(c["passed"] for c in checks.values())*100/len(checks),2)
        status = 0 if data["passed"] else 1
    except Exception as e:
        data.update(passed=None,error=str(e),error_type=type(e).__name__)
        status = 2
    result = json.dumps(data,ensure_ascii=True,allow_nan=False,indent=2)
    if a.report:
        with a.report.open("x",encoding="utf-8") as stream:
            stream.write(result+"\n")
    print(result)
    return status


if __name__ == "__main__":
    raise SystemExit(main())
