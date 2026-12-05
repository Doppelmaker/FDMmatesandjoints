"""Holes to cut, sized from a Fits (the pin stays nominal). Each returns a solid to subtract."""

from __future__ import annotations

from manifold3d import Manifold

from fdmmatesandjoints._geom import cyl
from fdmmatesandjoints.fits import DEFAULT, Fits
from fdmmatesandjoints.shapes import teardrop


def pin_hole(pin_across_corners: float, depth: float, level: bool, fits: Fits = DEFAULT) -> Manifold:
    """A hole for a removable octagon pin. Upright (`level` False): a round hole along +z from z = -1 to
    `depth` + 1. Level: a teardrop along +y from y = -1 to `depth` + 1, its roof toward +z as printed.
    Centred on the origin either way."""
    d = fits.hole_for_pin(pin_across_corners, level)
    if level:
        return teardrop(d, depth, fits.teardrop_roof_deg)
    return cyl(depth + 2, d / 2, seg=128).translate((0, 0, -1))


def snap_hole(pin_d: float, depth: float, level: bool, fits: Fits = DEFAULT) -> Manifold:
    """A hole for a snap pin (snap_pin), upright or level as pin_hole."""
    d = fits.hole_for_snap_pin(pin_d)
    if level:
        return teardrop(d, depth, fits.teardrop_roof_deg)
    return cyl(depth + 2, d / 2, seg=128).translate((0, 0, -1))
