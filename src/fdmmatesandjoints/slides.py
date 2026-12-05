"""Straight dovetail slides: a tongue that drops into a slot, held down by a pin.

Straight, not tapered: a tapered slide seats wherever the printed sizes say, and below the plastic's
friction angle (a few degrees) it seizes there (docs/EXPERIMENTS.md, rounds 1-2). A straight slide
with a clearance slides freely to a ledge, and a catch pin through tongue and block holds it.
"""

from __future__ import annotations

from manifold3d import Manifold

from fdmmatesandjoints.fits import DEFAULT, Fits
from fdmmatesandjoints.shapes import dovetail


def slot(length: float, root_w: float = 12.0, tip_w: float = 16.0, depth: float = 6.0, fits: Fits = DEFAULT,
         flank: float | None = None) -> Manifold:
    """A straight dovetail slot to subtract: along +z from 0 to `length` (run through both ends), cut
    into a face at y = 0 from the +y side... i.e. its depth goes toward -y, so place the face you cut
    into at y = 0 with the material on the -y side. `flank` (default fits.slide_flank) is the
    clearance on every face."""
    g = fits.slide_flank if flank is None else flank
    return dovetail(length, root_w, tip_w, depth, 0.0, grow=g, extend=3.0).rotate((0, 0, 180))


def tongue(length: float, root_w: float = 12.0, tip_w: float = 16.0, depth: float = 6.0) -> Manifold:
    """The matching tongue at its nominal size: along +z from 0 to `length`, standing on a face at
    y = 0 and reaching to y = `depth` (union it with the part that carries it)."""
    return dovetail(length, root_w, tip_w, depth, 0.0)
