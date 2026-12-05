"""Calibration coupons: print these once per printer and material, try each fit by hand, and record the
allowances that feel right in a Fits (fits.py). Pins are always nominal; only holes vary.

    python -m fdmmatesandjoints.coupons OUT_DIR [--pin 12]
"""

from __future__ import annotations

import argparse
import math
from pathlib import Path

from manifold3d import Manifold

from fdmmatesandjoints._geom import box, check_solid, cyl, engrave_top, on_bed, union
from fdmmatesandjoints.fits import DEFAULT, Fits
from fdmmatesandjoints.io import write_stl
from fdmmatesandjoints.pins import catch_pin, octagon_pin, snap_pin
from fdmmatesandjoints.shapes import teardrop
from fdmmatesandjoints.slides import slot, tongue
from fdmmatesandjoints.sockets import octagon_peg, octagon_socket

LADDER = (0.0, 0.05, 0.10, 0.15, 0.20)


def _tag(f: float) -> str:
    return f"+{f:.2f}".replace("0.", ".")


def upright_holes(pin: float = 12.0, allowances=LADDER, depth: float = 15.0) -> Manifold:
    """Round holes standing upright for an octagon pin `pin` across its corners, at pin + each
    allowance. Through holes; labels on top."""
    pitch = pin + 8.0
    W, L = pitch * len(allowances) + 4.0, pin + 16.0
    m = box([0, 0, 0], [W, L, depth])
    xs = [pitch * (i + 0.5) + 2.0 for i in range(len(allowances))]
    m = m - union([cyl(depth + 2, (pin + a) / 2, seg=128).translate((x, pin / 2 + 4.0, -1)) for x, a in zip(xs, allowances)])
    for x, a in zip(xs, allowances):
        m = engrave_top(m, _tag(a), x, L - 4.0, depth, height=3.0)
    return check_solid(m, "upright holes")


def level_holes(pin: float = 12.0, allowances=LADDER, depth: float = 16.0, fits: Fits = DEFAULT) -> Manifold:
    """Teardrops lying level (roof fits.teardrop_roof_deg) for the same pin, at pin + each allowance."""
    pitch = pin + 10.0
    W, H, z0 = pitch * len(allowances) + 2.0, pin + 14.0, pin / 2 + 4.0
    m = box([0, 0, 0], [W, depth, H])
    xs = [pitch * (i + 0.5) + 1.0 for i in range(len(allowances))]
    m = m - union([teardrop(pin + a, depth, fits.teardrop_roof_deg).translate((x, 0, z0)) for x, a in zip(xs, allowances)])
    for x, a in zip(xs, allowances):
        m = engrave_top(m, _tag(a), x, depth / 2, H, height=3.0)
    return check_solid(m, "level holes")


def snap_holes(d: float = 8.0, plate: float = 6.0, allowances=(0.2, 0.3, 0.4, 0.5)) -> Manifold:
    """Two identical plates `plate` thick, each with upright holes at d + each allowance: stack them and
    push a snap pin through a pair."""
    pitch = d + 10.0
    W, L = pitch * len(allowances) + 4.0, d + 14.0
    one = box([0, 0, 0], [W, L, plate])
    xs = [pitch * (i + 0.5) + 2.0 for i in range(len(allowances))]
    one = one - union([cyl(plate + 2, (d + a) / 2, seg=128).translate((x, d / 2 + 3.0, -1)) for x, a in zip(xs, allowances)])
    for x, a in zip(xs, allowances):
        one = engrave_top(one, _tag(a), x, L - 3.0, plate, height=2.6)
    return check_solid(union([one, one.translate((0, L + 4.0, 0))]), "snap plates")


def octagon_socket_grid(across_flats: float = 14.0, depth: float = 16.0,
                        locate=(0.05, 0.10, 0.15, 0.20), squeeze=(0.0, 0.15, 0.30, 0.45)) -> Manifold:
    """Upright octagon sockets: rows A.. vary the locating clearance, columns 1.. how far the detent
    bump squeezes in. One octagon_peg tries them all."""
    pitch = across_flats + 11.0
    nr, nc = len(locate), len(squeeze)
    H = depth + 4.0
    m = box([0, 0, 0], [nc * pitch + 10.0, nr * pitch + 12.0, H])
    zb = H - depth - 0.5
    cuts = []
    for i, c in enumerate(locate):
        for j, e in enumerate(squeeze):
            x, y = 10.0 + pitch * (j + 0.5), pitch * (nr - 1 - i + 0.5) + 4.0
            cuts.append(octagon_socket(across_flats, depth, locate=c, squeeze=e).translate((x, y, zb)))
    m = m - union(cuts)
    for i in range(nr):
        m = engrave_top(m, "ABCDEFGH"[i], 5.0, pitch * (nr - 1 - i + 0.5) + 4.0, H)
    for j in range(nc):
        m = engrave_top(m, str(j + 1), 10.0 + pitch * (j + 0.5), nr * pitch + 8.0, H)
    return check_solid(m, "octagon sockets")


def slide_block(length: float = 30.0, flanks=(0.1, 0.2, 0.3), lock: float = 8.0, fits: Fits = DEFAULT) -> Manifold:
    """A block with straight dovetail slots, one per flank clearance, open at the top; a lock hole
    (level teardrop for a catch pin `lock`) through each slot's floor and out the back. The tongue
    drops in from above onto the slot's bottom (closed: the slot stops 4 mm above the bed)."""
    pitch, D = 26.0, 24.0
    H = length + 4.0
    m = box([0, 0, 0], [pitch * len(flanks), D, H])
    cuts = []
    for i, g in enumerate(flanks):
        x = pitch * (i + 0.5)
        s = slot(length + 3.0, flank=g) ^ box([-50, -50, 0], [50, 50, length + 10.0])
        cuts.append(s.translate((x, D, 4.0)))
        cuts.append(teardrop(fits.hole_for_pin(lock, True), D + 2, fits.teardrop_roof_deg)
                    .translate((x, -1, 4.0 + length / 2)))
    m = m - union(cuts)
    for i, g in enumerate(flanks):
        m = engrave_top(m, _tag(g), pitch * (i + 0.5), 5.0, H, height=3.0)
    return check_solid(m, "slide block")


def slide_tongue(length: float = 30.0, lock: float = 8.0, fits: Fits = DEFAULT) -> Manifold:
    """The nominal tongue on a 6 mm plate, printed lying: the plate on the bed, the tongue on top along x
    (its leading end at -x), the plate running 6 mm past its far end as a grip; the lock hole upright
    through tongue and plate, level with the block's when the tongue is home. The pin goes through
    6 (plate) + 24 (block) = 30 mm."""
    plate = box([-length / 2, -14.0, 0], [length / 2 + 6, 14.0, 6.0])
    t = tongue(length).transform([[0, 0, 1, -length / 2], [1, 0, 0, 0], [0, 1, 0, 6.0 - 0.01]])
    m = union([plate, t])
    m = m - cyl(30, fits.hole_for_pin(lock, False) / 2, seg=96).translate((0, 0, -1))
    return check_solid(m, "slide tongue")


def all_coupons(pin: float = 12.0, fits: Fits = DEFAULT) -> dict[str, Manifold]:
    peg = octagon_peg()
    return {
        "B1_upright_holes": upright_holes(pin),
        "B1_level_holes": level_holes(pin, fits=fits),
        "B1_pins": union([octagon_pin(pin, 30.0, tab=True), octagon_pin(pin, 30.0, tab=True).translate((max(24.0, 2 * pin + 4), 0, 0))]),
        "S1_snap_plates": snap_holes(),
        "S1_snap_pins": union([snap_pin(8.0), snap_pin(8.0).translate((14.0, 0, 0))]),
        "C1_octagon_sockets": octagon_socket_grid(),
        "C1_peg": peg,
        "D1_slide_block": slide_block(fits=fits),
        "D1_slide_tongue": slide_tongue(fits=fits),
        "D1_lock_pin": catch_pin(8.0, 6.0 + 24.0),
    }


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(prog="fdmmatesandjoints.coupons", description=__doc__.split("\n\n")[0])
    ap.add_argument("out", type=Path)
    ap.add_argument("--pin", type=float, default=12.0, help="octagon pin size across corners, mm")
    a = ap.parse_args(argv)
    for name, m in all_coupons(a.pin).items():
        print(write_stl(on_bed(m), a.out / f"{name}.stl"))


if __name__ == "__main__":
    main()
