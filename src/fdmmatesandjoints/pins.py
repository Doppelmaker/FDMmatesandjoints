"""Pins, made at their nominal size (the holes carry the fit, fits.py). Every function returns the pin
as it prints: lying on a flat on the bed (z = 0), its axis along y."""

from __future__ import annotations

import math

from manifold3d import Manifold

from fdmmatesandjoints._geom import box, check_solid, cyl, hull, on_bed, union
from fdmmatesandjoints.shapes import octagon


def _lay_down(m: Manifold) -> Manifold:
    """A part modelled along +z, turned to lie along y on one of its +-y faces."""
    return on_bed(m.rotate((90, 0, 0)))


def octagon_pin(across_corners: float, length: float, tab: bool = False, chamfer: float = 0.6) -> Manifold:
    """A removable pin: a regular octagon `across_corners`, chamfered ends; `tab` adds a flat finger tab
    at one end to pull it by. Prints lying on a flat. Its 135-degree corners print true, which is why
    an octagon in a round hole works where a square in anything does not (docs/GUIDE.md)."""
    r, c = across_corners / 2, chamfer
    o = octagon(across_corners, length)
    o = o ^ hull([[x, y, z] for x in (-r, r) for y in (-r, r) for z in (c, length - c)] +
                 [[x, y, z] for x in (-r + c, r - c) for y in (-r + c, r - c) for z in (0, length)])
    if tab:
        af = r * math.cos(math.pi / 8)
        o = union([o, box([-max(8.0, r + 2), -af, -10.0], [max(8.0, r + 2), af, 0.2])])
    return check_solid(_lay_down(o), "octagon pin")


def snap_pin(d: float = 8.0, plate: float = 6.0, preload: float = 0.2, flats: float | None = None,
             slot_w: float | None = None, slot_l: float | None = None, nub: float | None = None) -> Manifold:
    """A double-ended split snap pin joining two plates each `plate` thick (the BOSL2 snap_pin idea).
    Round, cut to `flats` across two flats so it prints lying on one; each end split by a slot
    standing up from the bed, so its prongs lie side by side and flex in the bed's plane; a nub just
    past each plate (`preload` short of its face, so it pulls the plates together): a 45-degree catch
    toward the plate, a 30-degree lead-in toward the tip.

    Effectively permanent once in: use it for pivots and anything assembled once. Defaults scale with
    `d` from the 8 mm pin that was measured (flats 0.8 d, slot 0.2 d, nub 0.075 d); 8, 10, 12 and 14 mm
    print and work. Its hole: Fits.hole_for_snap_pin(d)."""
    flats = 0.8 * d if flats is None else flats
    slot_w = 0.2 * d if slot_w is None else slot_w
    nub = 0.075 * d if nub is None else nub
    r = d / 2
    lead = nub / math.tan(math.radians(30))
    half = plate - preload + nub + lead + 0.8
    if slot_l is None:
        slot_l = 0.875 * d if d <= 8.0 else 0.75 * d                  # as printed and tried
    slot_l = min(slot_l, half - 0.8)                                  # the two slots never meet
    body = cyl(2 * half, r).translate((0, 0, -half))
    ring = union([cyl(nub, r, r + nub), cyl(lead, r + nub, r).translate((0, 0, nub))])
    z0 = plate - preload
    m = union([body, ring.translate((0, 0, z0)), ring.mirror((0, 0, 1)).translate((0, 0, -z0))])
    t = 0.8
    big = r + nub + 1
    m = m ^ hull([[x, y, z] for x in (-big, big) for y in (-big, big) for z in (-half + t, half - t)] +
                 [[x, y, z] for x in (-r + t, r - t) for y in (-r + t, r - t) for z in (-half, half)])
    m = m ^ box([-big, -flats / 2, -half - 1], [big, flats / 2, half + 1])
    m = m - union([box([-slot_w / 2, -big, half - slot_l], [slot_w / 2, big, half + 1]),
                   box([-slot_w / 2, -big, -half - 1], [slot_w / 2, big, -half + slot_l])])
    return check_solid(_lay_down(m), "snap pin")


def catch_pin(across_corners: float, through: float, nub: float = 0.3, play: float = 0.15, tab: bool = True) -> Manifold:
    """A removable through-pin with a mild catch: an octagon `across_corners` with a finger tab at its
    head; past the parts it goes through (`through` thick in all) a short split end with two small
    nubs that click past the far face. It stays in until pulled on purpose; far less than a snap
    pin. Its holes: Fits.hole_for_pin(across_corners, level=...)."""
    r = across_corners / 2
    af = r * math.cos(math.pi / 8)
    lead = nub / math.tan(math.radians(30))
    L = through + play + nub + lead + 1.5
    c = 0.6
    body = octagon(across_corners, L) ^ hull([[x, y, z] for x in (-r, r) for y in (-r, r) for z in (0, L - c)] +
                                             [[x, y, L] for x in (-r + c, r - c) for y in (-r + c, r - c)])
    w = 2 * r * math.sin(math.pi / 8) - 1.0
    z0 = through + play
    nubs = [hull([[sx * (af - 0.4), y, z] for y in (-w / 2, w / 2) for z in (z0 - nub - 0.4, z0 + nub + lead + 0.4)] +
                 [[sx * (af + nub), y, z] for y in (-w / 2, w / 2) for z in (z0, z0 + nub)]) for sx in (-1, 1)]
    m = union([body, *nubs])
    slot_w = max(1.2, 0.18 * across_corners)
    m = m - box([-slot_w / 2, -r - 1, z0 - 4.0], [slot_w / 2, r + 1, L + 1])
    if tab:
        m = union([m, box([-max(11.0, r + 4), -af, -8.0], [max(11.0, r + 4), af, 0.2])])
    return check_solid(_lay_down(m), "catch pin")
