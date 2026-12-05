"""Small geometry helpers on top of manifold3d. Millimetres; z is up as printed unless a function says
otherwise."""

from __future__ import annotations

from collections.abc import Iterable

import numpy as np
from manifold3d import Manifold, OpType

SEG = 96


def box(lo, hi) -> Manifold:
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    return Manifold.cube(tuple(hi - lo)).translate(tuple(lo))


def cyl(h: float, r0: float, r1: float | None = None, seg: int = SEG) -> Manifold:
    """A cylinder (or cone) along +z from z = 0 to h."""
    return Manifold.cylinder(h, r0, r0 if r1 is None else r1, seg)


def union(parts: Iterable[Manifold]) -> Manifold:
    return Manifold.batch_boolean(list(parts), OpType.Add)


def hull(points) -> Manifold:
    return Manifold.hull_points([list(map(float, p)) for p in points])


def check_solid(m: Manifold, name: str = "part") -> Manifold:
    """Raise unless `m` is a non-empty closed solid (one or more pieces, each without self-contact)."""
    if m.is_empty():
        raise ValueError(f"{name}: empty")
    for piece in m.decompose():
        if piece.genus() < 0:
            raise ValueError(f"{name}: not a valid closed solid")
    return m


def on_bed(m: Manifold) -> Manifold:
    """Move `m` so its lowest point is at z = 0 and its bounding box starts at x = y = 0."""
    b = m.bounding_box()
    return m.translate((-b[0], -b[1], -b[2]))


def text(s: str, height: float, depth: float) -> Manifold:
    """Text as a solid, `height` tall in the XY plane, centred on the origin, extruded `depth` along +z.
    Needs matplotlib (the `labels` extra)."""
    from manifold3d import CrossSection, FillRule
    from matplotlib.font_manager import FontProperties
    from matplotlib.textpath import TextPath

    tp = TextPath((0, 0), s, size=10.0, prop=FontProperties(family="DejaVu Sans", weight="bold"))
    polys = [np.asarray(q, float) for q in tp.to_polygons() if len(q) >= 3]
    allp = np.vstack(polys)
    lo, hi = allp.min(0), allp.max(0)
    k = height / (hi[1] - lo[1])
    c = (lo + hi) / 2
    cs = CrossSection([((q - c) * k).tolist() for q in polys], fillrule=FillRule.EvenOdd)
    return Manifold.extrude(cs, depth)


def engrave_top(m: Manifold, s: str, x: float, y: float, z_top: float, height: float = 4.0, depth: float = 0.6) -> Manifold:
    """Cut `s` `depth` into the top face at z = z_top, read from above. Without matplotlib, returns `m`."""
    try:
        t = text(s, height, 2 * depth)
    except ImportError:
        return m
    return m - t.translate((x, y, z_top - depth))


def engrave_front(m: Manifold, s: str, x: float, y_face: float, z: float, height: float = 4.0, depth: float = 0.6) -> Manifold:
    """Cut `s` `depth` into a face at y = y_face whose outside is +y, read from +y."""
    try:
        t = text(s, height, 2 * depth)
    except ImportError:
        return m
    return m - t.rotate((90, 0, 180)).translate((x, y_face - depth, z))
