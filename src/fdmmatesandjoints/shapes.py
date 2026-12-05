"""Basic shapes for mating features: teardrops, octagons, dovetails."""

from __future__ import annotations

import math

from manifold3d import Manifold

from fdmmatesandjoints._geom import cyl, hull, union
from fdmmatesandjoints.fits import DEFAULT


def teardrop(d: float, length: float, roof_deg: float | None = None) -> Manifold:
    """A level hole along +y, from y = -1 to `length` + 1, centred on x = z = 0: a circle of diameter `d`
    with a roof whose faces rise `roof_deg` from level (z up as printed), so it prints without a
    bridge. A round or octagonal pin bears on the circle; the roof is clearance."""
    roof_deg = DEFAULT.teardrop_roof_deg if roof_deg is None else roof_deg
    r = d / 2
    a = math.radians(roof_deg)
    circ = cyl(length + 2, r).rotate((-90, 0, 0)).translate((0, -1, 0))
    roof = hull([[sx * r * math.sin(a), y, r * math.cos(a)] for sx in (-1, 1) for y in (-1, length + 1)] +
                [[0, y, r / math.cos(a)] for y in (-1, length + 1)])
    return union([circ, roof])


def octagon(across_corners: float, length: float) -> Manifold:
    """A regular octagonal prism along +z from 0 to `length`, `across_corners` corner to corner, with
    flats facing +-x and +-y (so lying on its side it rests on a flat)."""
    return cyl(length, across_corners / 2, seg=8).rotate((0, 0, 22.5))


def octagon_across_flats(across_flats: float, length: float) -> Manifold:
    return octagon(across_flats / math.cos(math.pi / 8), length)


def dovetail(length: float, root_w: float = 12.0, tip_w: float = 16.0, depth: float = 6.0,
             taper_deg: float = 0.0, grow: float = 0.0, extend: float = 0.0) -> Manifold:
    """A dovetail in its own frame: along +z from its leading end (z = 0) to z = `length`; across x;
    its depth along +y from the face it stands on (y = 0, `root_w` wide) to its tip (y = `depth`,
    `tip_w` wide: the undercut). `taper_deg` per side narrows it toward the leading end (keep it 0:
    tapers below the plastic's friction angle seize, docs/GUIDE.md). `grow` enlarges every face (a
    slot's clearance); `extend` runs it past both ends and back through the face (a slot to cut)."""
    k = math.tan(math.radians(taper_deg))
    pts = []
    for z in (-extend, length + extend):
        dz = k * (z - length)
        for y in (-extend, depth + grow):
            half = (root_w + (tip_w - root_w) * min(y, depth) / depth) / 2 + dz + grow
            pts += [[-half, y, z], [half, y, z]]
    return hull(pts)
