import math

import pytest
from manifold3d import Manifold

import fdmmatesandjoints as fj
from fdmmatesandjoints import coupons

BED = 220.0


def vol(m: Manifold) -> float:
    return 0.0 if m.is_empty() else m.volume()


@pytest.fixture(scope="module")
def all_coupons():
    return coupons.all_coupons()


def test_coupons_are_closed_and_fit_a_bed(all_coupons):
    for name, m in all_coupons.items():
        fj.check_solid(m, name)
        b = fj.on_bed(m).bounding_box()
        assert b[2] == pytest.approx(0.0, abs=1e-6), name
        assert b[3] <= BED and b[4] <= BED, name


def test_multi_piece_coupons_do_not_touch(all_coupons):
    for name in ("B1_pins", "S1_snap_plates", "S1_snap_pins"):
        assert len(all_coupons[name].decompose()) == 2, name


def test_fits_vary_holes_not_pins():
    f = fj.Fits()
    assert f.hole_for_pin(12.0, level=False) == pytest.approx(12.10)
    assert f.hole_for_pin(12.0, level=True) == pytest.approx(12.05)
    assert f.hole_for_snap_pin(8.0) == pytest.approx(8.40)
    assert fj.octagon_pin(12.0, 30.0).bounding_box()[5] == pytest.approx(12.0 * math.cos(math.pi / 8), abs=1e-3)


@pytest.mark.parametrize("level", [False, True])
def test_octagon_pin_clears_its_hole(level):
    pin = fj.octagon(12.0, 20.0)
    if level:
        pin = pin.rotate((-90, 0, 0))                     # along +y, a flat down like the teardrop expects
    assert vol(pin - fj.pin_hole(12.0, 20.0, level)) < 1e-3
    small = fj.pin_hole(11.8, 20.0, level)                # a hole for a smaller pin catches this one
    assert vol(pin - small) > 1.0


def test_teardrop_roof_angle():
    for deg in (35.0, 45.0):
        b = fj.teardrop(10.0, 5.0, deg).bounding_box()
        assert b[5] == pytest.approx(5.0 / math.cos(math.radians(deg)), abs=1e-6)
        assert b[2] == pytest.approx(-5.0, abs=0.01)


def test_octagon_peg_locates_and_clicks_home():
    F, depth = 14.0, 16.0
    sock = fj.octagon_socket(F, depth, locate=0.10, squeeze=0.30)
    block = fj.box([-20, -20, 0], [20, 20, depth]) - sock
    home = fj.octagon_peg_model(F, depth, handle=False).translate((0, 0, 0.5))
    assert vol(home ^ block) < 1e-3                       # at home nothing presses
    halfway = fj.octagon_peg_model(F, depth, handle=False).translate((0, 0, 0.5 + 8.0))
    clash = vol(halfway ^ block)
    assert clash > 0.05                                   # on the way in the bumps squeeze
    body = fj.octagon_across_flats(F, depth).translate((0, 0, 0.5 + 8.0))
    assert vol(body ^ block) < 1e-3                       # ... but the locating faces never do


def test_slide_tongue_clears_its_slot():
    for flank in (0.1, 0.2, 0.3):
        s = fj.slot(30.0, flank=flank)
        t = fj.tongue(30.0).rotate((0, 0, 180))           # into the slot's side of the face
        assert vol(t - s) < 1e-3


def test_snap_pin_sizes_print():
    for d in (8.0, 10.0, 12.0, 14.0):
        p = fj.snap_pin(d)
        b = p.bounding_box()
        assert b[5] - b[2] == pytest.approx(0.8 * d, abs=1e-3)   # lies on a flat


def test_catch_pin_reaches_past_what_it_goes_through():
    p = fj.catch_pin(8.0, 30.0, tab=False)
    b = p.bounding_box()
    assert b[4] - b[1] > 30.0 + 0.3 + 1.0


def test_crush_rib_hole_bites():
    h = fj.crush_rib_hole(10.0, 20.0, 15.0)
    part = fj.box([-5, -10, 2], [5, 10, 12])
    assert vol(part - h) > 0.5                            # the ribs press on the part
