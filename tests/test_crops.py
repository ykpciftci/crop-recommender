from dataclasses import FrozenInstanceError

import pytest

from croprec.crops import Crop, Range


def test_valid_range_keeps_values():
    r = Range(1, 2, 3, 4)
    assert r.min == 1
    assert r.opt_low == 2
    assert r.opt_high == 3
    assert r.max == 4


@pytest.mark.parametrize(
    "lo,opt_lo,opt_hi,hi,expected_msg",
    [(3, 2, 5, 6, "^min"), (1, 3, 2, 5, "^opt_low"), (2, 3, 6, 5, "^opt_high")],
)
def test_invalid_range_inputs(lo, opt_lo, opt_hi, hi, expected_msg):
    with pytest.raises(ValueError, match=expected_msg):
        Range(min=lo, opt_low=opt_lo, opt_high=opt_hi, max=hi)


def test_equal_range_inputs():
    r = Range(5, 5, 5, 5)
    assert r.min == 5


@pytest.fixture
def valid_range():
    return Range(1, 2, 3, 4)


def test_range_is_immutable(valid_range):

    with pytest.raises(FrozenInstanceError):
        valid_range.max = 12


def test_crop_season_min_above_max_raises(valid_range):
    with pytest.raises(ValueError, match="season"):
        Crop(
            name="flower",
            scientific_name="science_flower",
            season_min_days=30,
            season_max_days=20,
            temperature=valid_range,
            rainfall=valid_range,
            ph=valid_range,
        )


def test_crops_equal_season_days_allowed(valid_range):
    c = Crop(
        name="flower",
        scientific_name="science_flower",
        season_min_days=30,
        season_max_days=30,
        temperature=valid_range,
        rainfall=valid_range,
        ph=valid_range,
    )
    assert c.season_max_days == 30
