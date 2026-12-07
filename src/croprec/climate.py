from dataclasses import dataclass
from statistics import mean
from collections import defaultdict


@dataclass(frozen=True)
class Climate:
    temperature: float
    rainfall: float


def summarize_climate(data: dict) -> Climate:
    dates = data["daily"]["time"]
    temp_values = data["daily"]["temperature_2m_mean"]
    rain_values = data["daily"]["precipitation_sum"]
    if any(val is None for val in temp_values):
        raise ValueError("Temperature data contains missing values")
    if any(val is None for val in rain_values):
        raise ValueError("Rainfall data contains missing values")
    if not (len(dates) == len(temp_values) == len(rain_values)):
        raise ValueError(
            f"Value counts are not equal: dates={len(dates)}, "
            f"temperature={len(temp_values)}, rainfall={len(rain_values)}"
        )
    avg_temp = mean(temp_values)
    yearly_rain_sum: dict[str, float] = defaultdict(float)
    for date, rain in zip(dates, rain_values, strict=True):
        yearly_rain_sum[date[:4]] += rain
    avg_yearly_rain = mean(yearly_rain_sum.values())
    return Climate(temperature=avg_temp, rainfall=avg_yearly_rain)
