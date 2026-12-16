---
name: professionalmodeling
description: Reconstruct editable 3D geometry from scans, measured sections or reference photographs. Use for Rhino NURBS surfacing, footwear lasts and outsoles, product modeling, pattern design, surface continuity, solid cleanup, deviation analysis, wall and draft assessment, and revision reviews.
---

# Professional Modeling

Start from the current design. Use its features, construction logic and scale. Never carry over a previous project's texture, motif count, symmetry, heel geometry, lettering or grading rules without evidence.

## Define the work

1. Identify the deliverable. A trimmed patch, an open sidewall, a last, a sole assembly and a one-piece master have different acceptance criteria. Keep the original and approved regions intact. Work in a versioned copy.
2. Check units, coordinate frame, handedness, landmarks, design axes, intended contact surfaces and pull direction. Verify a known dimension before treating STL coordinates as millimetres. Label photographed proportions as estimates. Ask for missing data only if it changes the result.
3. Record the measurements, the artist's intended changes and the uncertain regions separately. Set acceptance thresholds from the brief and scan accuracy. Do not silently use example thresholds as production limits.
4. Read [the modeling workflow](references/workflow.md). For unfamiliar operations inspect [the upstream index](references/upstream.md) and run `python scripts/adapters.py`. Prefer available, tested geometry operations. Do not execute code from linked projects or upload private geometry just because a source is listed.

## Build the form before the detail

- Keep editable layers for raw scan, datums, section curves, cleaned rails, master surfaces, detail cutters, inspection and final geometry. Record local transforms. Compare before and after in the same frame.
- Register scans using stable landmarks. Preserve the transformation and a holdout region. Reject scale drift, mirrored alignment and fits dominated by repetitive detail. Extract transverse and longitudinal sections. Add stations around rapid changes and intentional creases.
- Build a low-complexity master. Use a single trimmed face per continuous plane when appropriate. Align seams and tangents before lofting. For closed circumferential profiles use `scripts/sidewall.py`. Avoid fitting across true discontinuities. Recheck section deviation whenever simplifying a surface. Keep control curves editable.
- Use Rhino tools on geometry copies. Merge only compatible faces. Test positional continuity at joins, tangency where the design flows and curvature continuity where reflections must cross smoothly. Preserve deliberate breaks. The number of faces is a reporting metric, never the sole objective.
- Read pattern boundaries as design constraints. Distinguish intended contact, prescribed clearance, overlap, sharp edges, soft returns, emboss and recess. Place repeats by physical arc length with a stable local frame. Check the full boundary, orientation, pitch and depth across transitions. Do not populate intentional blank areas.
- For footwear, identify toe spring, heel seat, waist, ball line, medial and lateral boundaries. Local symmetry needs evidence. Grade the base from size-specific dimensions, then re-evaluate detail spacing. Preserve attachment surfaces and interior volume according to the brief.

## Evaluate and revise

- Diagnose a shading change using sections, wireframe, normals, denser display tessellation and moving reflection bands. Inspect narrow trims and duplicate faces before changing the master. A global smoothing pass can erase design intent.
- Run [the applicable checks](references/workflow.md) on reopened deliverables. A sidewall alone is an open surface. A full solid requires separate closure and topology checks. Report CAD faces, underlying surfaces and mesh triangles separately.
- When defects appear, locate them and correct their source. Recheck the changed area and unaffected controls. Use `scripts/repair.py` only for its narrowly defined mesh cleanup. Never accept a failed or unmeasured revision by raising the tolerance.
- For critical mesh comparisons with libigl available, use `--cross-check` with a justified numerical agreement limit. Review both directions and any tolerance classification changes. Keep numerical agreement separate from fit to the reference.
- Keep a [revision record](references/revisions.md). Generalize validated techniques, keep local decisions within the project and explain what persists. Never publish a private model, its measurements or examples without authorization.
- Deliver the requested geometry, construction curves, comparable views and a concise report of actual measurements, skipped checks, assumptions and unresolved risks. Respond in the user's language. Keep project text and code in English unless requested otherwise.
