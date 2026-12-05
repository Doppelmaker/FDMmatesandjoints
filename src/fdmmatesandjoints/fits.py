"""Fit allowances: how much bigger a hole is than the part that goes into it.

The rule this library follows: **parts that go into holes (pins, pegs, tongues) are always made at
their nominal size, so any pin fits any matching hole. The holes carry the allowance**, because the
holes are what a printer gets wrong, and how wrong depends on how the hole lies on the bed.

The defaults were measured with printed coupons (docs/EXPERIMENTS.md) on one printer. They are a
starting point: print the coupons (`python -m fdmmatesandjoints.coupons`) and make a `Fits` of
your own.
"""

from __future__ import annotations

from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Fits:
    # removable octagon pin (sized across its corners) in a round hole standing upright (axis along z):
    # +0.10 turns, slides in and out, stops turning when let go; 0 is very tight; -0.10 will not go
    upright_hole: float = 0.10
    # ... in a level hole (axis in the bed's plane, a teardrop): level holes came out a little large
    level_hole: float = 0.05
    # split snap pin (snap_pin): its hole over its diameter. 0.4 works; 0.2 is too small
    snap_hole: float = 0.40
    # teardrop roofs rise this far from level. 45 prints anywhere but leaves room to rattle; 35 is
    # still above where slicers add supports (commonly 30 and under) and sits closer
    teardrop_roof_deg: float = 35.0
    # straight dovetail slide: clearance per flank (not yet measured; the coupon tries 0.1 / 0.2 / 0.3)
    slide_flank: float = 0.2

    def hole_for_pin(self, pin_across_corners: float, level: bool) -> float:
        """The diameter of a round hole (or a teardrop's circle) for a removable octagon pin."""
        return pin_across_corners + (self.level_hole if level else self.upright_hole)

    def hole_for_snap_pin(self, pin_d: float) -> float:
        return pin_d + self.snap_hole

    def with_(self, **kw) -> Fits:
        return replace(self, **kw)


DEFAULT = Fits()
