import re
import pytest
import json
import httpx
from pathlib import Path

from croprec.climate import (
    summarize_climate,
    fetch_climate_data,
    monthly_means,
    window_means,
    ClimateAPIError,
)

FIXTURE_PATH = (
    Path(__file__).resolve().parent / "data" / "open_meteo_mugla_2023_2024.json"
)


@pytest.fixture
def hand_made_data():
    return {
        "daily": {
            "time": [
                "2025-01-15",
                "2024-02-15",
                "2025-03-15",
                "2024-04-15",
                "2025-05-15",
                "2024-06-15",
                "2025-07-15",
                "2024-08-15",
                "2025-09-15",
                "2024-10-15",
                "2025-11-15",
                "2024-12-15",
            ],
            "temperature_2m_mean": [
                1.0,
                2.0,
                3.0,
                4.0,
                5.0,
                6.0,
                7.0,
                8.0,
                9.0,
                10.0,
                11.0,
                12.0,
            ],
            "precipitation_sum": [
                10.0,
                12.0,
                8.0,
                15.0,
                20.0,
                5.0,
                2.0,
                3.0,
                9.0,
                14.0,
                18.0,
                16.0,
            ],
        }
    }


def test_summarize_climate_valid_dict(hand_made_data):
    climate = summarize_climate(hand_made_data)
    assert climate.temperature == pytest.approx(6.5)
    assert climate.rainfall == pytest.approx(66.0)
    assert climate.monthly_temperature == pytest.approx(
        {m: float(m) for m in range(1, 13)}
    )


def test_summarize_real_response_is_plausible():

    with open(FIXTURE_PATH, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    climate = summarize_climate(data)
    assert 5.0 < climate.temperature < 25.0
    assert 500.0 < climate.rainfall < 1200.0
    assert set(climate.monthly_temperature.keys()) == set(range(1, 13))
    assert climate.monthly_temperature[6] > climate.monthly_temperature[1]


def test_missing_temp_value_raises(hand_made_data):
    hand_made_data["daily"]["temperature_2m_mean"][2] = None
    with pytest.raises(ValueError, match="Temperature"):
        summarize_climate(hand_made_data)


def test_missing_month_value_raises(hand_made_data):
    hand_made_data["daily"]["time"][2] = "2025-05-05"
    with pytest.raises(ValueError, match=re.escape("month(s): 3")):
        summarize_climate(hand_made_data)


def test_missing_rainfall_value_raises(hand_made_data):
    hand_made_data["daily"]["precipitation_sum"][2] = None
    with pytest.raises(ValueError, match="Rainfall"):
        summarize_climate(hand_made_data)


def test_unequal_lengths_raise(hand_made_data):
    hand_made_data["daily"]["temperature_2m_mean"].append(22.0)
    with pytest.raises(ValueError, match="Value counts"):
        summarize_climate(hand_made_data)


def test_missing_daily_key_from_data(hand_made_data):
    hand_made_data.pop("daily")
    with pytest.raises(ValueError, match="Missing"):
        summarize_climate(hand_made_data)


def test_multiple_missing_keys_from_data(hand_made_data):
    hand_made_data["daily"].pop("temperature_2m_mean")
    hand_made_data["daily"].pop("time")
    with pytest.raises(ValueError) as excinfo:
        summarize_climate(hand_made_data)
    message = str(excinfo.value)
    assert "time" in message
    assert "temperature_2m_mean" in message


def test_valid_response_fetch_climate(monkeypatch):
    captured = {}

    def fake_get(url, params=None, **kwargs):
        captured["params"] = params
        request = httpx.Request("GET", url)
        return httpx.Response(
            status_code=200, json={"fake_key": "fake_value"}, request=request
        )

    monkeypatch.setattr(httpx, "get", fake_get)
    result = fetch_climate_data(latitude=20, longitude=20)
    assert captured["params"]["latitude"] == 20
    assert "precipitation_sum" in captured["params"]["daily"]
    assert result == {"fake_key": "fake_value"}


def test_timeout_fetch_climate(monkeypatch):
    def fake_get(url, params=None, **kwargs):
        request = httpx.Request("GET", url, params=params)
        raise httpx.ConnectTimeout("timed out", request=request)

    monkeypatch.setattr(httpx, "get", fake_get)
    with pytest.raises(ClimateAPIError, match="service timed out"):
        fetch_climate_data(latitude=20, longitude=20)


def test_no_connection_fetch_climate(monkeypatch):
    def fake_get(url, params=None, **kwargs):
        request = httpx.Request("GET", url, params=params)
        raise httpx.ConnectError("Could not connect to server.", request=request)

    monkeypatch.setattr(httpx, "get", fake_get)
    with pytest.raises(ClimateAPIError, match="Could not reach"):
        fetch_climate_data(latitude=20, longitude=20)


def test_status_400_bad_request_fetch_climate(monkeypatch):
    def fake_get(url, params=None, **kwargs):
        request = httpx.Request("GET", url, params=params)
        return httpx.Response(
            status_code=400, text="Error, bad request", request=request
        )

    monkeypatch.setattr(httpx, "get", fake_get)
    with pytest.raises(ClimateAPIError, match="returned error") as excinfo:
        fetch_climate_data(latitude=20, longitude=20)
    assert excinfo.value.status_code == 400


def test_invalid_json_response_fetch_climate(monkeypatch):
    def fake_get(url, params=None, **kwargs):
        request = httpx.Request("GET", url, params=params)
        return httpx.Response(status_code=200, content=b"invalid json", request=request)

    monkeypatch.setattr(httpx, "get", fake_get)
    with pytest.raises(ClimateAPIError, match="returned invalid"):
        fetch_climate_data(latitude=20, longitude=20)


@pytest.fixture
def hand_written_dates_and_values():
    return {
        "daily": {
            "time": [
                "2023-01-01",
                "2023-01-02",
                "2024-01-01",
                "2023-02-01",
            ],
            "temperature_2m_mean": [8.0, 10.0, 12.0, 3.0],
        }
    }


def test_mean_months_for_appeared_values(hand_written_dates_and_values):
    data = hand_written_dates_and_values
    returned_dict = monthly_means(
        dates=data["daily"]["time"], values=data["daily"]["temperature_2m_mean"]
    )
    assert returned_dict[1] == pytest.approx(10.0)
    assert returned_dict[2] == pytest.approx(3.0)


def test_mean_months_for_months_not_appeared(hand_written_dates_and_values):
    data = hand_written_dates_and_values
    returned_dict = monthly_means(
        dates=data["daily"]["time"], values=data["daily"]["temperature_2m_mean"]
    )
    assert set(returned_dict) == {1, 2}


@pytest.fixture
def sample_monthly_data():
    return {m: float(m) for m in range(1, 13)}


def test_window_means_length_1_unchanged(sample_monthly_data):
    result_list = window_means(monthly=sample_monthly_data, length=1)
    assert result_list == list(sample_monthly_data.values())


def test_window_means_length_3_wrap(sample_monthly_data):
    result_list = window_means(monthly=sample_monthly_data, length=3)
    assert result_list[0] == pytest.approx(2.0)
    assert result_list[10] == pytest.approx(8.0)
    assert result_list[11] == pytest.approx(5.0)


def test_window_means_length_12_yearly_mean(sample_monthly_data):
    result_list = window_means(monthly=sample_monthly_data, length=12)
    assert len(result_list) == 12 and all(x == pytest.approx(6.5) for x in result_list)
