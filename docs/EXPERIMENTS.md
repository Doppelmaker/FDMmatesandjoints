# Experiments

What was printed, what was tried, and what came of it. All on one FDM printer in PLA,
0.4 mm nozzle, tried by hand. The coupons began in the Doppelmaker project, for its
camera rig's arm supports. The library's `coupons.py` is the general version of them.

## Round 1 (2026-12-03)

| Coupon | What | Result |
|---|---|---|
| A1/A2 | tapered drop-in dovetail, 2.5° a side, slots tilted -3.5 / 0 / +3.5°, one with a spring fin; the tongue on a tab printed at 51.5° | the reachable slot worked and held harder the further it was pushed, but the taper locks: pushed in too far it was hard to get out. Needs a stop. The tab's base plate blocked the other slots |
| B1 | octagon pin (12 across corners, lying on a flat) in round upright holes at -0.1 / 0 / +0.1 | -0.1 would not go in; 0 very tight, hard to pull out; **+0.1 good**: turns, slides, stays |
| B1 | square pin (standing) in octagonal holes sized corner to flat | **no engagement at all**: the 90° corners round off. Never locate on them |
| B2 | triangle and teardrop level holes | no pin was made for them, so nothing fit; the octagon was loose in the triangles |
| C1 | grip socket: crush ribs (0.2 clearance, ribs 0.3 past) vs spring fins on two sides | ribs: **the peg could not be pulled out**. Fins: work, but leave play |
| D1 | split snap pin, 8.0 mm, printed on its flats, in 8.2 and 8.4 holes | 8.2 too small; **8.4 a clear win** |

## Round 2 (2026-12-04)

| Coupon | What | Result |
|---|---|---|
| B3 | octagon pins in level 45° teardrops and upright round holes, +0.06 / +0.08 / +0.10 | upright +0.10 right; **teardrops had noticeably more play**: wants a lower roof (35°) and 0.05 less |
| E | slope selector: an 8 mm snap-pin pivot and a removable 8 mm octagon selector pin through one of three hole pairs | works. Wanted: a bigger snap pin, the shallower teardrop, a catch on the through-pin |
| C2 | grip sockets with spring strips held at both ends (0.3 / 0.5 past), strips plus ribs, a sprung peg | **all snapped in and none could be pulled out**: far too strong |
| A3 | tapered dovetail with a ledge stop, 2.5° and 5° | **both seized 2-3 mm short of the ledge**, very tight: the angled tongue prints a little large and the taper wedges |
| F | 10 / 12 / 14 mm snap pins (scaled from 8: flats 0.8 d, slot 0.2 d, nub 0.075 d) in holes 0.4 over; 10 / 14 mm octagon pins 0.1 over | **12 mm octagon pins feel right; 14 mm snap pins feel solid**. Round holes great, teardrops loose (see B3) |

Rules from rounds 1-2: pins stay one size and only the holes change. Teardrop roof 35°.
Removable octagon pin hole +0.10 upright, +0.05 level. Snap pin hole +0.4. Nothing
locates on 90° corners. Crush ribs only for parts that are never taken out. Straight
slides with a pin, not tapers.

## Round 3 (2026-12-05, printing)

| Coupon | What | Result |
|---|---|---|
| A4 | straight dovetail slides, 0.1 / 0.2 / 0.3 a side, a ledge, an 8 mm catch pin through tab, tongue and block | pending |
| C3 | octagonal peg, 4 faces locating, 4 carrying a 0.6 mm detent bump into a groove; 4 x 4 grid: locate 0.05-0.20 by squeeze 0-0.45 | pending |
| B4 | level 35° teardrops for the 12 mm pin at +0 / +0.05 / +0.10, 10 and 14 at +0.05; a 12 mm catch pin | pending |

When the results are in, update `fits.py`'s defaults (`slide_flank`, the octagon socket's
`locate` / `squeeze`) and these tables.
