import math
from dataclasses import asdict, dataclass

from croprec.crops import Crop, Range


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


def season_months(days: int) -> int:
    return min(12, math.ceil(days / 30))


def score_crop(crop: Crop, conditions: Conditions) -> CropScore:
    scores = {
        factor: score_range(value=value, r=getattr(crop, factor))
        for factor, value in asdict(conditions).items()
    }
    score = min(scores.values())
    limiting_factors = (
        ()
        if score == 1.0
        else tuple(factor for factor, s in scores.items() if s == score)
    )
    return CropScore(crop=crop, score=score, limiting_factors=limiting_factors)


def rank_crops(crops: list[Crop], conditions: Conditions) -> list[CropScore]:
    scored = [score_crop(crop, conditions) for crop in crops]
    scored.sort(key=lambda s: (-s.score, s.crop.name))
    return scored
