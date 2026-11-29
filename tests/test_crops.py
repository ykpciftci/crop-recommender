from dataclasses import FrozenInstanceError

import pandas as pd
import pytest

from croprec import config
from croprec.crops import Crop, Range, clean_crops_df, crops_from_df, load_crops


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


@pytest.fixture
def good_row():
    return {
        "NAME": "Good",
        "SCIENTNAME": "Gramineae",
        "GMIN": 90,
        "GMAX": 250,
        "TMIN": 5,
        "TOPMN": 15,
        "TOPMX": 23,
        "TMAX": 27,
        "RMIN": 300,
        "ROPMN": 750,
        "ROPMX": 900,
        "RMAX": 1600,
        "PHMIN": 5.5,
        "PHOPMN": 6.0,
        "PHOPMX": 7.0,
        "PHMAX": 8.5,
        "KTMP": 0,
    }


@pytest.fixture
def mock_df(good_row):
    broken_order = {**good_row, "NAME": "Broken", "TMAX": 10}
    missing_needed_value = {**good_row, "NAME": "Missing Needed", "TMIN": None}
    missing_unneeded_value = {**good_row, "NAME": "Missing Unneeded", "KTMP": None}
    return pd.DataFrame(
        [good_row, broken_order, missing_needed_value, missing_unneeded_value]
    )


def test_clean_crops_df_keeps_only_needed_columns(mock_df):
    df = clean_crops_df(mock_df)
    assert list(df.columns) == [
        "NAME",
        "SCIENTNAME",
        "GMIN",
        "GMAX",
        "TMIN",
        "TOPMN",
        "TOPMX",
        "TMAX",
        "RMIN",
        "ROPMN",
        "ROPMX",
        "RMAX",
        "PHMIN",
        "PHOPMN",
        "PHOPMX",
        "PHMAX",
    ]


def test_clean_crops_df_drops_broken_and_incomplete_rows(mock_df):
    df = clean_crops_df(mock_df)
    assert list(df["NAME"]) == ["Good", "Missing Unneeded"]


def test_crops_from_df_builds_expected_crop(good_row):
    df = pd.DataFrame([good_row])
    crops = crops_from_df(df)
    expected = Crop(
        name="Good",
        scientific_name="Gramineae",
        season_min_days=90,
        season_max_days=250,
        temperature=Range(5.0, 15.0, 23.0, 27.0),
        rainfall=Range(300, 750, 900, 1600),
        ph=Range(5.5, 6.0, 7.0, 8.5),
    )
    assert crops[0] == expected
    assert isinstance(crops[0].temperature.min, float)
    assert isinstance(crops[0].season_min_days, int)


@pytest.mark.skipif(not config.ECOCROP_PATH.exists(), reason="Data file does not exist")
def test_load_crops_creates_list_of_dataclasses():
    crops = load_crops()
    expected = Crop(
        name="Wheat, common",
        scientific_name="Triticum aestivum L.",
        season_min_days=90,
        season_max_days=250,
        temperature=Range(5.0, 15.0, 23.0, 27.0),
        rainfall=Range(300, 750, 900, 1600),
        ph=Range(5.5, 6.0, 7.0, 8.5),
    )
    target = next(
        (
            crop
            for crop in crops
            if crop.name == "Wheat, common"
            and crop.scientific_name == "Triticum aestivum L."
        ),
        None,
    )
    assert len(crops) == 1696
    assert expected == target
