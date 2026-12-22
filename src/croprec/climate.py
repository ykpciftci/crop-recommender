from dataclasses import dataclass
from statistics import mean
from collections import defaultdict

import httpx

from croprec import config

REQUIRED_KEYS = ("time", "temperature_2m_mean", "precipitation_sum")


class ClimateAPIError(Exception):
    def __init__(self, message: str, status_code: int | None = None):
        super().__init__(message)
        self.status_code = status_code


@dataclass(frozen=True)
class Climate:
    temperature: float
    rainfall: float
    monthly_temperature: dict[int, float]


def summarize_climate(data: dict) -> Climate:
    if "daily" not in data:
        raise ValueError("Missing required key 'daily'.")
    missing_keys = [key for key in REQUIRED_KEYS if key not in data["daily"]]
    if missing_keys:
        raise ValueError(f"Missing required keys: {', '.join(missing_keys)}.")
    dates = data["daily"]["time"]
    temp_values = data["daily"]["temperature_2m_mean"]
    rain_values = data["daily"]["precipitation_sum"]

    if any(val is None for val in temp_values):
        raise ValueError("Temperature data contains missing values.")
    if any(val is None for val in rain_values):
        raise ValueError("Rainfall data contains missing values.")
    if not (len(dates) == len(temp_values) == len(rain_values)):
        raise ValueError(
            f"Value counts are not equal: dates={len(dates)}, "
            f"temperature={len(temp_values)}, rainfall={len(rain_values)}"
        )
    avg_temp = mean(temp_values)
    yearly_rain_sum: dict[str, float] = defaultdict(float)
    for date, rain in zip(dates, rain_values):
        yearly_rain_sum[date[:4]] += rain
    avg_yearly_rain = mean(yearly_rain_sum.values())
    monthly_temp_data = monthly_means(dates=dates, values=temp_values)
    expected_months = set(range(1, 13))
    missing_months = sorted(expected_months - monthly_temp_data.keys())
    if missing_months:
        missing_str = ", ".join(str(m) for m in missing_months)
        raise ValueError(f"Missing required month(s): {missing_str}")
    return Climate(
        temperature=avg_temp,
        rainfall=avg_yearly_rain,
        monthly_temperature=monthly_temp_data,
    )


def fetch_climate_data(
    latitude: float,
    longitude: float,
    start_date: str = config.CLIMATE_START_DATE,
    end_date: str = config.CLIMATE_END_DATE,
) -> dict:
    url = config.OPEN_METEO_ARCHIVE_URL
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "start_date": start_date,
        "end_date": end_date,
        "daily": "temperature_2m_mean,precipitation_sum",
        "timezone": "auto",
    }
    try:
        response = httpx.get(url, timeout=5.0, params=params)
        response.raise_for_status()
        return response.json()
    except httpx.TimeoutException as err:
        raise ClimateAPIError("Climate service timed out.") from err
    except httpx.RequestError as err:
        raise ClimateAPIError("Could not reach climate service.") from err
    except httpx.HTTPStatusError as err:
        raise ClimateAPIError(
            f"Climate service returned error [{err.response.status_code}]: ({err.response.text[:200]}).",
            status_code=err.response.status_code,
        ) from err
    except ValueError as err:
        raise ClimateAPIError("Climate service returned invalid JSON.") from err


def monthly_means(dates: list[str], values: list[float]) -> dict[int, float]:
    monthly_values = defaultdict(list)
    for date, val in zip(dates, values):
        month = int(date[5:7])
        monthly_values[month].append(val)
    return {month: mean(vals) for month, vals in monthly_values.items()}


def window_means(monthly: dict[int, float], length: int) -> list[float]:
    month_list = range(1, 13)
    window_avgs = []
    for item in month_list:
        list_of_months = range(item, item + length)
        wrapped_months = [(idx - 1) % 12 + 1 for idx in list_of_months]
        mean_of_values = mean([monthly[month] for month in wrapped_months])
        window_avgs.append(mean_of_values)
    return window_avgs
