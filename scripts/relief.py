"""Construct fresh relief on fair design geometry. All lengths are millimetres."""
from numbers import Integral

import numpy as np
from shapely.geometry import Polygon


def _distance(q, axis):
    steps = np.linalg.norm(np.diff(q, axis=axis), axis=-1)
    if np.any(steps <= 0):
        raise ValueError("Coincident stations or collapsed wall strip")
    shape = list(steps.shape)
    shape[axis] = 1
    return np.concatenate([np.zeros(shape), np.cumsum(steps, axis=axis)], axis=axis)


def cord_grid(wall, outward, *, repeats, pitch, height, fade, turns, stagger=0.0):
    """Return a displaced grid for alternating rope courses on an ordered wall.

    wall and outward are (stations + 1, levels, 3), upper edge first.
    Repeat the first station at the end. The first rail sets the phase.
    turns gives twist cycles across one course. stagger is in cycles per row.
    """
    q = np.asarray(wall, dtype=float)
    n = np.asarray(outward, dtype=float)
    if (q.ndim != 3 or q.shape[-1] != 3 or q.shape != n.shape or
            q.shape[0] < 5 or q.shape[1] < 4 or
            not np.isfinite(q).all() or not np.isfinite(n).all()):
        raise ValueError("Expected two finite matching XYZ grids")
    if not (np.array_equal(q[0], q[-1]) and np.array_equal(n[0], n[-1])):
        raise ValueError("Close both grids at the same landmark")
    if (isinstance(repeats, bool) or not isinstance(repeats, Integral) or repeats < 1
            or not np.isfinite([pitch, height, fade, turns, stagger]).all()
            or min(pitch, height, fade) <= 0 or turns == 0):
        raise ValueError("Check repeat count, dimensions and twist")
    magnitude = np.linalg.norm(n, axis=-1, keepdims=True)
    if np.any(magnitude <= 1e-12):
        raise ValueError("Undefined outward vector")

    s = _distance(q[:, 0], 0)
    d = _distance(q, 1)
    length = d[:, -1:]
    if np.any(length < 2 * fade):
        raise ValueError("Fades overlap on the shortest wall section")
    # Guard against aliasing. Inspect the fitted result again at higher resolution.
    if (np.diff(s).max() * repeats > s[-1] / 8 or
            np.diff(d, axis=1).max() > min(fade / 2, pitch / (8 * max(1, abs(turns))))):
        raise ValueError("Refine the wall grid before laying the cord")

    row, t = np.divmod(d, pitch)
    hand = 1 - 2 * (row % 2)
    phase = repeats * s[:, None] / s[-1] + hand * turns * (t - .5) + stagger * row
    # Smooth lobe with a narrow valley. Value and slope vanish at row limits.
    crown = np.sqrt(.04 + np.sin(np.pi * t)**2) - .2
    crown /= np.sqrt(1.04) - .2
    twist = (np.sqrt(.04 + np.cos(np.pi * phase)**2) - .2) / (np.sqrt(1.04) - .2)
    v = np.clip(np.minimum(d, length - d) / fade, 0, 1)
    relief = height * crown * (.6 + .4 * twist) * v**2 * (3 - 2 * v)
    out = q + relief[..., None] * n / magnitude
    out[-1] = out[0]
    return out


def tread_sections(outline, profile, rocker, *, max_segment):
    """Lift nested root-to-land contours onto z = rocker(x, y).

    Pass one clean Shapely Polygon per clipped rib, including any holes.
    profile holds (inset, height above rocker) pairs from outer root to land.
    Return a list of levels, each a tuple of closed XYZ arrays, exterior first.
    The loops at different levels can have different knot and vertex counts.
    """
    if (not isinstance(outline, Polygon) or outline.is_empty or not outline.is_valid
            or outline.has_z):
        raise ValueError("Provide a valid nonempty planar XY polygon")
    profile = np.asarray(profile, dtype=float)
    if (profile.ndim != 2 or profile.shape[1] != 2 or len(profile) < 2 or
            not np.isfinite(profile).all() or profile[0, 0] != 0 or
            np.any(np.diff(profile[:, 0]) <= 0) or
            not np.isfinite(max_segment) or max_segment <= 0):
        raise ValueError("Start at zero inset and increase it at each level")
    dz = np.diff(profile[:, 1])
    if not (np.all(dz >= 0) or np.all(dz <= 0)) or not dz.any():
        raise ValueError("Use one relief direction with nonzero depth")

    levels = []
    previous = None
    for inset, height in profile:
        region = outline if inset == 0 else outline.buffer(-inset, join_style="mitre")
        if (not isinstance(region, Polygon) or region.is_empty or not region.is_valid
                or len(region.interiors) != len(outline.interiors)
                or (previous is not None and
                    (not previous.contains(region) or previous.boundary.intersects(region.boundary)))):
            raise ValueError(f"Profile splits, touches or collapses at inset {inset:g}")
        loops = []
        for ring in (region.exterior, *region.interiors):
            xy = np.asarray(ring.segmentize(max_segment).coords)
            z = np.array([rocker(x, y) for x, y in xy], dtype=float) + height
            if z.shape != (len(xy),) or not np.isfinite(z).all() or z[0] != z[-1]:
                raise ValueError("Rocker must return a finite, repeatable scalar height")
            loops.append(np.column_stack((xy, z)))
        levels.append(tuple(loops))
        previous = region
    return levels
