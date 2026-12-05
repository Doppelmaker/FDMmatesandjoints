# FDMmatesandjoints

Printable mates and joints for FDM 3D printing, as Python on top of
[manifold3d](https://github.com/elalish/manifold): pins, teardrop holes, snap pins,
removable catch pins, detent sockets and straight dovetail slides. It also includes the
calibration coupons that produced their fit numbers.

These are the library's rules (the reasoning is in [docs/GUIDE.md](docs/GUIDE.md), the
evidence in [docs/EXPERIMENTS.md](docs/EXPERIMENTS.md)):

* Pins stay nominal; **holes carry the fit**, sized for how they lie on the bed.
* Upright round hole for an octagon pin: **+0.10 mm**. Level hole: a **35° teardrop** at **+0.05 mm**.
* Split snap pins: hole **+0.4 mm**. These can be removed, but don't fall out unintentionally, and work great for pivots.
* Never locate on 90° corners in the XY plane. Crush ribs are single-use. Tapers below
  the friction angle lock, so use straight slides with a pin.

## Install

```
pip install "FDMmatesandjoints[labels] @ git+https://github.com/Doppelmaker/FDMmatesandjoints"
```

`labels` (matplotlib) engraves text on coupons. The library works without it.

## Use

```python
import fdmmatesandjoints as fj

fits = fj.Fits()                                   # or your own calibrated numbers
plate = fj.box([0, 0, 0], [60, 30, 8])
plate -= fj.pin_hole(12.0, 8.0, level=False, fits=fits).translate((15, 15, 0))
plate -= fj.snap_hole(14.0, 8.0, level=False, fits=fits).translate((45, 15, 0))
fj.write_stl(plate, "plate.stl")
fj.write_stl(fj.octagon_pin(12.0, 30.0, tab=True), "pin.stl")
fj.write_stl(fj.snap_pin(14.0, plate=8.0), "snap.stl")
```

## Calibrate your printer

```
fdm-coupons coupons/ --pin 12
```

Print, try each fit, and set the results in `Fits(...)`. The table of what to try is in
docs/GUIDE.md §5.

## Develop

```
pip install -e ".[dev]"
pytest -q
```

The tests check that every part is a closed solid that fits a 220 mm bed, that each pin
clears its hole, that a peg at home in its socket is free and squeezes on the way in,
and that each tongue clears its slot.

MIT licence.
