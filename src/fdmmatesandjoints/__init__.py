"""FDMmatesandjoints: printable joints and fits for FDM parts, built on manifold3d.

Pins are nominal; holes carry the fit (Fits). See docs/GUIDE.md for the rules and why.
"""

from fdmmatesandjoints._geom import box, check_solid, cyl, on_bed, union
from fdmmatesandjoints.fits import DEFAULT, Fits
from fdmmatesandjoints.holes import pin_hole, snap_hole
from fdmmatesandjoints.io import write_stl
from fdmmatesandjoints.pins import catch_pin, octagon_pin, snap_pin
from fdmmatesandjoints.shapes import dovetail, octagon, octagon_across_flats, teardrop
from fdmmatesandjoints.slides import slot, tongue
from fdmmatesandjoints.sockets import crush_rib_hole, octagon_peg, octagon_peg_model, octagon_socket

__version__ = "0.1.0"

__all__ = ["DEFAULT", "Fits", "box", "catch_pin", "check_solid", "crush_rib_hole", "cyl", "dovetail", "octagon",
           "octagon_across_flats", "octagon_peg", "octagon_peg_model", "octagon_pin", "octagon_socket", "on_bed", "pin_hole", "slot",
           "snap_hole", "snap_pin", "teardrop", "tongue", "union", "write_stl"]
