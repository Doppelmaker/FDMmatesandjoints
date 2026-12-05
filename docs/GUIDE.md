# Joining FDM printed parts: the rules, and why they hold

This guide comes from printing calibration coupons and trying each joint by hand
(docs/EXPERIMENTS.md). Whatever the printer, the rules hold. The numbers in them are
from one printer and one material (PLA), so print the coupons (§5) and measure your own.

## 1. Rules

1. **Pins stay nominal, holes carry the fit.** A 12 mm pin is always 12 mm, so any pin
   fits any hole cut for it. The allowance belongs to the hole, because the hole is what
   the printer gets wrong and how wrong depends on how the hole lies on the bed.
   `Fits.hole_for_pin(pin, level=...)`.
2. **Know each hole's print orientation, and size it for that orientation.**
   * Upright hole (axis along z): the walls are true, so the measured hole is close to
     the modelled one. Octagon pin in a round hole: +0.10 mm (turns, slides, stays put
     when let go). At 0 mm it fits very tight and is hard to pull out. At -0.10 mm it will
     not go in.
   * Level hole (axis in the bed's plane): it cannot be a plain circle, because its top
     would be an unsupported bridge that sags. Use a **teardrop**: a circle with a roof.
     With a 45° roof the hole can rattle slightly. A **35° roof** is still above most slicers' support
     threshold (30° and under) and sits closer. Level holes print slightly large, so
     their allowance is **+0.05 mm**.
3. **Avoid locating on a 90° corner in the XY plane.** The nozzle rounds it off by a few
   tenths of a millimetre, so a square pin in an octagonal hole, sized to touch at the
   square's corners, has no engagement at all. The 135° corners of an octagon print
   almost true. That is why an **octagon pin in a round hole** works: the octagon's
   corners touch the circle.
4. **Crush ribs are single-use.** A rib crushed by a part does not spring back. Ribs
   biting 0.2 to 0.3 mm hold a peg so hard that it can not be pulled out, and the
   plastic can crack when forced. Use crush ribs only for parts assembled once.
5. **Separate locating from retaining.** Give the joint faces that locate it, with a
   small clearance and no interference, and a different feature that keeps it in: a
   detent bump into a groove, a catch pin, or gravity. Alignment and strength then never
   depend on the part that deforms. (During development, we tried spring strips held at both ends: they
   pressed on the same faces that locate, and were far too strong.)
6. **Spring features need short springs held at both ends.** A fin rooted at one end
   acts as a long cantilever: it gives play at the mouth and pushes hard deeper in.
   Fins that hold the peg along its whole depth (fixed at top and bottom) are stiff, so
   make them reach only a tenth or two past the peg.
7. **Tapers below the friction angle lock.** A dovetail tapered 2.5° or 5° a side
   wedged wherever the printed sizes happened to meet. The tongue, printed at an angle,
   came out a little large, so it wedged 2 to 3 mm short of its stop and was very tight.
   Use **straight slides with clearance** that drop onto a ledge, and a **pin** or a **catch-tab** to hold
   them down.
8. **Snap pins retain themselves well, but can still be removed.** A split snap pin (`snap_pin`) clicks in and holds
   firmly, and once in it will tend not to fall out. Use it for pivots and for parts
   assembled infrequently. Its hole is **+0.4 mm** (+0.2 mm was too small).
9. **Removable pins: an octagon, with a catch when needed.** Use an octagon pin
   (`octagon_pin`) in a round or teardrop hole at the allowances above. If it must stay
   put until pulled, use a `catch_pin`: an octagon with a short split end whose two
   0.3 mm nubs click past the far face.
10. **Size for feel as well as strength.** 12 mm octagon pins and 14 mm snap pins felt
    solid in hand. 8 mm pins work, but feel like hardware.
11. **Printed pins, not metal.** A printed pin wears into its printed hole and shares
    its shrinkage. If one side must be fixed, glue the pin into it.

## 2. What to use for what

| Need | Use | Fit |
|---|---|---|
| pivot, assembled infrequently | `snap_pin(d)` through two plates | hole `d + 0.4` |
| pick one of N positions, by hand | `octagon_pin` / `catch_pin` through a pair of holes | `pin_hole` (+0.10 upright, +0.05 level) |
| part dropped into a seat, pulled out by hand | `octagon_peg` in `octagon_socket` (4 faces locate, 4 carry a detent) | being measured (C1) |
| part slid in along a line, held | straight `tongue` in `slot`, plus a `catch_pin` across | slide clearance being measured (D1) |
| part pressed in, never removed | `crush_rib_hole` | 0.4 oversize, ribs 0.2 into the part |
| part glued in | any of the above at the removable fit | glue line ~0.1 mm |

When choosing between options, prefer the one with fewer printed features whose fit
depends on orientation.

## 3. Shapes and functions

All units are millimetres. Every part function returns a `manifold3d.Manifold`, already
in its print orientation (resting on z = 0 where that matters). Every hole function
returns a solid to subtract.

* `teardrop(d, length, roof_deg=35)`: a level hole along +y with its roof toward +z.
* `octagon(across_corners, length)`, `octagon_across_flats(...)`: a prism with flats
  facing ±x and ±y.
* `dovetail(...)`: the profile used by `slot` / `tongue`. It also takes a `taper_deg`,
  but see rule 7.
* `pin_hole(pin, depth, level, fits)`, `snap_hole(d, depth, level, fits)`.
* `octagon_pin`, `snap_pin`, `catch_pin`: pins printed lying on a flat.
* `octagon_peg` / `octagon_peg_model` and `octagon_socket`.
* `slot` / `tongue`.
* `crush_rib_hole`.
* `Fits`: the allowances, in one object. Build one for your printer:
  `Fits(upright_hole=0.12)` or `DEFAULT.with_(level_hole=0.0)`.
* `write_stl(m, path)`.

Text labels (engraved on coupons) need matplotlib (`pip install FDMmatesandjoints[labels]`).
Without it, coupons print unlabelled.

## 4. Print orientation notes

* Pins lie on a flat, so the layer lines run along the pin and it does not snap at a
  layer. Snap pins lie with their split standing up, so the prongs flex in the bed's
  plane.
* Plan every level hole as a teardrop with its roof up, and decide early which way up
  the part prints.
* An undercut steeper than about 60° from vertical needs support. A dovetail flank at
  18° (12 mm root, 16 mm tip, 6 mm deep) prints fine.

## 5. Calibrating your printer

```
pip install "FDMmatesandjoints[labels]"
fdm-coupons coupons/ --pin 12
```

| Coupon | Try | Record |
|---|---|---|
| B1 upright holes + B1 pins | each pin in each round hole, +0 to +0.20 | the smallest hole that turns, slides and stays put → `upright_hole` |
| B1 level holes | the same pin in each teardrop | → `level_hole` |
| S1 snap plates + pins | stack the plates; one pin through each pair | the smallest that clicks home → `snap_hole` |
| C1 octagon sockets + peg | each socket: rows A-D locate 0.05-0.20, columns 1-4 detent squeeze 0-0.45 | the row with no wobble that still goes in by hand; the column that clicks and pulls out by hand |
| D1 slide block + tongue + lock pin | the tongue in each slot (0.1 / 0.2 / 0.3), then the catch pin | → `slide_flank`; whether the catch pin holds |

Then use `Fits(...)` with those numbers everywhere. If the material changes (PETG
shrinks less and strings more; TPU is a different problem), calibrate again.

## 6. Prior art worth knowing

* **BOSL2** (the Belfry OpenSCAD Library v2, github.com/BelfrySCAD/BOSL2):
  `snap_pin`, dovetails, `joiner`, teardrops. The snap pin here follows its idea.
* **Crush ribs** in design-for-3D-printing guides: oversize the bore about 0.4 mm and
  let the ribs reach about 0.2 mm into the part.
* **Octagon press-fit pins**: an octagon in a round hole tolerates printed holes that
  are not quite round.
* **Multiconnect / openConnect**: wall systems built on a tapered slot with a detent.
* **Gridfinity**: a tapered seat with gravity retention, and magnets where wanted.
* **French cleats**: a 45° hook. It locates by gravity in one direction and lifts out
  in the other.
