"""Pegs and sockets that locate a part and keep it in.

* octagon_peg / octagon_socket: four of the octagon's faces locate the peg (a slip fit), the other
  four carry only a small detent (a bump into a groove) that keeps it from falling out. Alignment and
  strength never depend on the deformable bit. Being measured (coupon C3, docs/EXPERIMENTS.md): the
  defaults are the middle of the grid until the results are in.
* crush_rib_hole: ribs that are crushed by the part pushed in. For parts that go in ONCE: a
  crushed rib does not spring back, and as measured, a peg pressed into ribs could not be pulled
  out at all.
"""

from __future__ import annotations

import math

from manifold3d import Manifold

from fdmmatesandjoints._geom import box, check_solid, cyl, hull, on_bed, union
from fdmmatesandjoints.shapes import octagon_across_flats


def _diag_square(half: float, z0: float, z1: float) -> Manifold:
    return box([-half, -half, z0], [half, half, z1]).rotate((0, 0, 45))


def octagon_peg(across_flats: float = 14.0, length: float = 16.0, bump: float = 0.6, bump_at: float = 4.0,
                bump_w: float = 4.0, handle: bool = True) -> Manifold:
    """A peg: a regular octagon `across_flats`, `length` long, with a small bump on each of its four
    diagonal faces, `bump` high, centred `bump_at` from the tip, ramped both ways so it clicks in and
    out. `handle` adds a pull handle at the far end. Returned as it prints: lying on a locating flat,
    its axis along y. octagon_peg_model gives it upright, tip at z = 0."""
    peg = octagon_peg_model(across_flats, length, bump, bump_at, bump_w, handle)
    return check_solid(on_bed(peg.rotate((90, 0, 0))), "octagon peg")


def octagon_peg_model(across_flats: float = 14.0, length: float = 16.0, bump: float = 0.6, bump_at: float = 4.0,
                      bump_w: float = 4.0, handle: bool = True) -> Manifold:
    """octagon_peg standing upright, its tip at z = 0, centred on the z axis (to place it in a socket
    in a model: lift it 0.5 to its home in octagon_socket)."""
    F = across_flats
    peg = octagon_across_flats(F, length)
    bumps = []
    for k in range(4):
        a = math.radians(45 + 90 * k)
        nx, ny = math.cos(a), math.sin(a)
        tx, ty = -ny, nx
        w = bump_w / 2
        pts = []
        for z, h in ((bump_at - 2.0, 0.0), (bump_at - 0.6, bump), (bump_at + 0.6, bump), (bump_at + 2.0, 0.0)):
            pts += [[nx * (F / 2 + h - 0.01) + tx * s * w, ny * (F / 2 + h - 0.01) + ty * s * w, z] for s in (-1, 1)]
        pts += [[nx * (F / 2 - 1.0) + tx * s * w, ny * (F / 2 - 1.0) + ty * s * w, z] for s in (-1, 1) for z in (bump_at - 2.0, bump_at + 2.0)]
        bumps.append(hull(pts))
    peg = union([peg, *bumps])
    if handle:
        peg = union([peg, box([-17.0, -F / 2, length - 0.2], [17.0, -F / 2 + 22.0, length + 7.0])])
    return peg


def octagon_socket(across_flats: float = 14.0, depth: float = 16.0, locate: float = 0.10, squeeze: float = 0.30,
                   bump: float = 0.6, bump_at: float = 4.0, groove_clear: float = 0.15) -> Manifold:
    """The socket for octagon_peg, to subtract, standing upright: its bottom at z = 0, open above
    z = `depth` (+1). The four locating faces (+-x, +-y) stand `locate` off the peg; the four diagonal
    faces stand so the peg's bump must squeeze `squeeze` past them on the way in, and a groove at the
    bottom (`groove_clear` deeper than the bump) lets it click home. The peg's tip sits 0.5 mm off the
    bottom."""
    F = across_flats
    d = bump - squeeze
    sock = box([-F / 2 - locate, -F / 2 - locate, 0], [F / 2 + locate, F / 2 + locate, depth + 1.5]) ^ _diag_square(F / 2 + d, 0, depth + 1.5)
    zg = 0.5 + bump_at
    g = F / 2 + bump + groove_clear
    groove = box([-F / 2 - locate, -F / 2 - locate, zg - 2.0], [F / 2 + locate, F / 2 + locate, zg + 2.0]) ^ _diag_square(g, zg - 2.0, zg + 2.0)
    return union([sock, groove])


def crush_rib_hole(w: float, l: float, depth: float, clearance: float = 0.4, rib_r: float = 1.0, bite: float = 0.2,
                   lead_in: float = 1.0) -> Manifold:
    """A rectangular hole `w` x `l` for a part pushed in once and left: open at z = `depth` (its mouth),
    the part's size plus `clearance` all round, and one rib down the middle of each wall reaching
    `bite` past the part (Rahix's rule: oversize the bore 0.4, ribs 0.2 into the part). The ribs
    stop below a lead-in chamfer at the mouth."""
    a, b = (w + clearance) / 2, (l + clearance) / 2
    hole = box([-a, -b, 0], [a, b, depth + 1])
    reach = clearance / 2 + bite
    h = depth - 2 * lead_in
    ribs = [cyl(h, rib_r, seg=24).translate((sx * (a + rib_r - reach), 0, 0)) for sx in (-1, 1)]
    ribs += [cyl(h, rib_r, seg=24).translate((0, sy * (b + rib_r - reach), 0)) for sy in (-1, 1)]
    mouth = hull([[sx * a, sy * b, depth - 1.5 * lead_in] for sx in (-1, 1) for sy in (-1, 1)] +
                 [[sx * (a + lead_in), sy * (b + lead_in), depth + 0.5] for sx in (-1, 1) for sy in (-1, 1)])
    return union([hole - union(ribs), mouth])
