from dataclasses import replace
import pytest

from croprec.crops import Crop, Range
from croprec.score import (
    Conditions,
    score_crop,
    score_range,
    rank_crops,
    season_months,
    best_window_temperature,
)
from croprec.climate import Climate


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
    cs = score_crop(crop=model_crop, conditions=Conditions(15, 250, 5))
    assert cs.score == pytest.approx(0.5)
    assert cs.limiting_factors == ("rainfall",)


def test_only_ph_limiting(model_crop):
    cs = score_crop(crop=model_crop, conditions=Conditions(15, 150, 3))
    assert cs.score == pytest.approx(0.5)
    assert cs.limiting_factors == ("ph",)


def test_two_limiting_equal_score(model_crop):
    cs = score_crop(crop=model_crop, conditions=Conditions(5, 250, 5))
    assert cs.score == pytest.approx(0.5)
    assert cs.limiting_factors == ("temperature", "rainfall")


def test_two_limiting_unequal_score(model_crop):
    cs = score_crop(crop=model_crop, conditions=Conditions(5, 230, 5))
    assert cs.score == pytest.approx(0.5)
    assert cs.limiting_factors == ("temperature",)


def test_rainfall_lower_than_opt_min(model_crop):
    cs = score_crop(crop=model_crop, conditions=Conditions(15, 50, 5))
    assert cs.extra_water == pytest.approx(50.0)
    assert cs.score == 1.0
    assert cs.limiting_factors == ()


def test_rainfall_equals_opt_min(model_crop):
    cs = score_crop(model_crop, conditions=Conditions(15, 100, 5))
    assert cs.extra_water == pytest.approx(0.0)


def test_rainfall_higher_than_opt_min(model_crop):
    cs = score_crop(model_crop, conditions=Conditions(15, 170, 5))
    assert cs.extra_water == pytest.approx(0.0)


def test_impossible_crop(model_crop):
    cs = score_crop(crop=model_crop, conditions=Conditions(-5, 80, 5))
    assert cs.score == 0.0
    assert cs.limiting_factors == ("temperature",)


def test_all_three_limiting_equal_score(model_crop):
    cs = score_crop(crop=model_crop, conditions=Conditions(5, 250, 3))
    assert cs.score == pytest.approx(0.5)
    assert cs.limiting_factors == ("temperature", "rainfall", "ph")


def create_climate_with_same_temp(temperature, rainfall):
    return Climate(
        temperature=temperature,
        rainfall=rainfall,
        monthly_temperature={k: temperature for k in range(1, 13)},
    )


def test_rank_crops_with_different_scores(model_crop):
    wheat = replace(model_crop, name="wheat", temperature=Range(0, 15, 20, 30))
    apple = replace(model_crop, name="apple", temperature=Range(0, 20, 25, 30))
    crops = [apple, model_crop, wheat]
    climate = create_climate_with_same_temp(temperature=5, rainfall=150)
    ranked_crops = rank_crops(crops=crops, climate=climate, ph=5.0)
    assert ranked_crops[0].crop == model_crop
    assert ranked_crops[1].crop == wheat
    assert ranked_crops[2].crop == apple


def test_rank_crops_ties_sorted_by_name(model_crop):
    wheat = replace(model_crop, name="wheat")
    apple = replace(model_crop, name="apple")
    crops = [model_crop, wheat, apple]
    climate = create_climate_with_same_temp(temperature=5, rainfall=150)
    ranked_crops = rank_crops(crops=crops, climate=climate, ph=5.0)
    assert ranked_crops[0].crop == apple
    assert ranked_crops[1].crop == model_crop
    assert ranked_crops[2].crop == wheat


def test_rank_crops_sorted_by_extra_water(model_crop):
    crop_1 = replace(model_crop, name="crop_1", rainfall=Range(0, 180, 200, 300))
    crop_2 = replace(model_crop, name="crop_2", rainfall=Range(0, 170, 200, 300))
    crops = [model_crop, crop_1, crop_2]
    climate = create_climate_with_same_temp(temperature=15, rainfall=150)
    ranked_crops = rank_crops(crops=crops, climate=climate, ph=5.0)
    assert ranked_crops[0].crop == model_crop
    assert ranked_crops[1].crop == crop_2
    assert ranked_crops[2].crop == crop_1


def test_rank_crops_keep_zero_scores(model_crop):
    wheat = replace(model_crop, name="wheat", temperature=Range(0, 15, 20, 30))
    apple = replace(model_crop, name="apple", temperature=Range(0, 20, 25, 30))
    crops = [apple, wheat, model_crop]
    climate = create_climate_with_same_temp(temperature=31, rainfall=150)
    ranked_crops = rank_crops(crops=crops, climate=climate, ph=5.0)
    assert len(ranked_crops) == 3
    assert all(item.score == 0 for item in ranked_crops)


def test_rank_crops_return_empty_list():
    climate = create_climate_with_same_temp(temperature=20, rainfall=150)
    assert rank_crops([], climate=climate, ph=5.0) == []


def test_season_months_rounding():
    assert season_months(10) == 1
    assert season_months(31) == 2


def test_season_months_boundary():
    assert season_months(30) == 1
    assert season_months(90) == 3
    assert season_months(240) == 8


def test_season_months_over_cap():
    assert season_months(365) == 12


@pytest.fixture
def hand_written_monthly():
    return {
        1: -5.0,
        2: 0.0,
        3: 5.0,
        4: 10.0,
        5: 15.0,
        6: 20.0,
        7: 25.0,
        8: 25.0,
        9: 15.0,
        10: 10.0,
        11: 0.0,
        12: -5.0,
    }


def test_best_window_summer_loving_crop(model_crop, hand_written_monthly):
    summer_crop = replace(
        model_crop,
        name="summer_crop",
        season_min_days=90,
        season_max_days=120,
        temperature=Range(15, 20, 21, 30),
    )
    best_temp = best_window_temperature(crop=summer_crop, monthly=hand_written_monthly)
    assert best_temp == pytest.approx(20.0)


def test_best_window_cold_loving_crop(model_crop, hand_written_monthly):
    cold_crop = replace(
        model_crop,
        name="cold_crop",
        season_min_days=90,
        season_max_days=120,
        temperature=Range(2, 5, 7, 15),
    )
    best_temp = best_window_temperature(crop=cold_crop, monthly=hand_written_monthly)
    assert best_temp == pytest.approx(5.0)


def test_best_window_all_year_crop(model_crop, hand_written_monthly):
    all_year_crop = replace(
        model_crop,
        name="all_year_crop",
        season_min_days=365,
        season_max_days=365,
        temperature=Range(4, 9, 15, 26),
    )
    best_temp = best_window_temperature(
        crop=all_year_crop, monthly=hand_written_monthly
    )
    assert best_temp == pytest.approx(115 / 12)


def test_rank_crops_uses_best_season(model_crop, hand_written_monthly):
    min_temp_above_avg_crop = replace(
        model_crop,
        name="min_temp_above_avg",
        season_min_days=90,
        season_max_days=120,
        temperature=Range(10, 15, 20, 25),
    )
    climate = Climate(
        temperature=115 / 12, rainfall=150, monthly_temperature=hand_written_monthly
    )
    ranked = rank_crops(crops=[min_temp_above_avg_crop], climate=climate, ph=5.0)
    assert score_crop(
        min_temp_above_avg_crop, conditions=Conditions(115 / 12, 150, 5)
    ).score == pytest.approx(0)
    assert ranked[0].score == pytest.approx(1.0)
