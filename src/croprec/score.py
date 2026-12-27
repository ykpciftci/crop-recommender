import math
from dataclasses import asdict, dataclass, replace

from croprec.crops import Crop, Range
from croprec.climate import Climate, window_means


def score_range(value: float, r: Range) -> float:
    if r.opt_low <= value <= r.opt_high:
        return 1.0
    if value <= r.min or value > r.max:
        return 0.0
    if r.min < value < r.opt_low:
        return (value - r.min) / (r.opt_low - r.min)
    return (r.max - value) / (r.max - r.opt_high)


@dataclass(frozen=True)
class Conditions:
    temperature: float
    rainfall: float
    ph: float


@dataclass(frozen=True)
class CropScore:
    crop: Crop
    score: float
    limiting_factors: tuple[str, ...]
    extra_water: float


def season_months(days: int) -> int:
    return min(12, math.ceil(days / 30))


def score_crop(crop: Crop, conditions: Conditions) -> CropScore:
    extra_water = max(0, crop.rainfall.opt_low - conditions.rainfall)

    fixed_conditions = replace(
        conditions, rainfall=max(crop.rainfall.opt_low, conditions.rainfall)
    )
    scores = {
        factor: score_range(value=value, r=getattr(crop, factor))
        for factor, value in asdict(fixed_conditions).items()
    }
    score = min(scores.values())
    limiting_factors = (
        ()
        if score == 1.0
        else tuple(factor for factor, s in scores.items() if s == score)
    )

    return CropScore(
        crop=crop,
        score=score,
        limiting_factors=limiting_factors,
        extra_water=extra_water,
    )


def best_window_temperature(crop: Crop, monthly: dict[int, float]) -> float:
    window_length = season_months(crop.season_min_days)
    candidate_temperatures = window_means(monthly=monthly, length=window_length)
    return max(
        candidate_temperatures,
        key=lambda temp: score_range(value=temp, r=crop.temperature),
    )


def rank_crops(crops: list[Crop], climate: Climate, ph: float) -> list[CropScore]:
    scored = []
    for crop in crops:
        conditions = Conditions(
            temperature=best_window_temperature(
                crop=crop, monthly=climate.monthly_temperature
            ),
            rainfall=climate.rainfall,
            ph=ph,
        )
        scored.append(score_crop(crop, conditions=conditions))
    scored.sort(key=lambda s: (-s.score, s.extra_water, s.crop.name))
    return scored
