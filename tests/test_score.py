import pytest

from croprec.crops import Crop, Range
from croprec.score import Conditions, score_crop, score_range


@pytest.mark.parametrize(
    "val, expected",
    [
        (3, 0),
        (5, 0),
        (10, 0.5),
        (15, 1),
        (20, 1),
        (23, 1),
        (25, 0.5),
        (27, 0),
        (30, 0),
    ],
)
def test_score_regular_range(val, expected):
    assert score_range(val, Range(5, 15, 23, 27)) == pytest.approx(expected)


@pytest.mark.parametrize(
    "val, test_range, expected",
    [
        (9, Range(10, 10, 12, 15), 0),
        (10, Range(10, 10, 12, 15), 1),
        (20, Range(10, 15, 20, 20), 1),
        (21, Range(10, 15, 20, 20), 0),
        (5, Range(5, 5, 5, 5), 1),
        (6, Range(5, 5, 5, 5), 0),
    ],
)
def test_score_equal_value_edges(val, test_range, expected):
    assert score_range(val, test_range) == expected


@pytest.fixture
def model_crop():
    return Crop(
        name="flower",
        scientific_name="scientific flower",
        season_min_days=20,
        season_max_days=30,
        temperature=Range(0, 10, 20, 30),
        rainfall=Range(0, 100, 200, 300),
        ph=Range(2, 4, 6, 8),
    )


def test_optimal_conditions(model_crop):
    cs = score_crop(crop=model_crop, conditions=Conditions(15, 150, 5))
    assert cs.crop == model_crop
    assert cs.score == 1.0
    assert cs.limiting_factors == ()


def test_only_temp_limiting(model_crop):
    cs = score_crop(crop=model_crop, conditions=Conditions(5, 150, 5))
    assert cs.score == pytest.approx(0.5)
    assert cs.limiting_factors == ("temperature",)


def test_only_rainfall_limiting(model_crop):
    cs = score_crop(crop=model_crop, conditions=Conditions(15, 50, 5))
    assert cs.score == pytest.approx(0.5)
    assert cs.limiting_factors == ("rainfall",)


def test_only_ph_limiting(model_crop):
    cs = score_crop(crop=model_crop, conditions=Conditions(15, 150, 3))
    assert cs.score == pytest.approx(0.5)
    assert cs.limiting_factors == ("ph",)


def test_two_limiting_equal_score(model_crop):
    cs = score_crop(crop=model_crop, conditions=Conditions(5, 50, 5))
    assert cs.score == pytest.approx(0.5)
    assert cs.limiting_factors == ("temperature", "rainfall")


def test_two_limiting_unequal_score(model_crop):
    cs = score_crop(crop=model_crop, conditions=Conditions(5, 80, 5))
    assert cs.score == pytest.approx(0.5)
    assert cs.limiting_factors == ("temperature",)


def test_impossible_crop(model_crop):
    cs = score_crop(crop=model_crop, conditions=Conditions(-5, 80, 5))
    assert cs.score == 0.0
    assert cs.limiting_factors == ("temperature",)


def test_all_three_limiting_equal_score(model_crop):
    cs = score_crop(crop=model_crop, conditions=Conditions(5, 50, 3))
    assert cs.score == pytest.approx(0.5)
    assert cs.limiting_factors == ("temperature", "rainfall", "ph")
