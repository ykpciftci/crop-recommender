import pytest
from fastapi.testclient import TestClient


from croprec.crops import Crop, Range
from croprec.api import app, open_meteo_helper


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


@pytest.fixture
def client():
    open_meteo_helper.cache_clear()
    with TestClient(app) as client:
        yield client
