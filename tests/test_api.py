import httpx
from dataclasses import replace
import pytest
import croprec.api
from croprec.crops import Range


def test_invalid_input_with_bad_latitude(client):
    bad_json = {"latitude": 1234.9, "longitude": 32.5, "ph": 8.0, "top": 10}
    response = client.post("/recommendations", json=bad_json)
    error_detail = response.json()["detail"][0]
    assert response.status_code == 422
    assert error_detail["loc"] == ["body", "latitude"]
    assert error_detail["type"] == "less_than_equal"


def test_climate_service_failure(monkeypatch, model_crop, client):
    valid_json = {"latitude": 34.9, "longitude": 32.5, "ph": 8.0, "top": 10}

    def fake_load_crops(path):
        return [model_crop]

    def fake_get(url, params=None, **kwargs):
        request = httpx.Request("GET", url, params=params)
        return httpx.Response(status_code=408, request=request)

    monkeypatch.setattr(httpx, "get", fake_get)
    monkeypatch.setattr(croprec.api, "load_crops", fake_load_crops)
    response = client.post("/recommendations", json=valid_json)
    error_detail = response.json()["detail"]
    assert response.status_code == 502
    assert "[408]" in error_detail


def test_valid_api_response(monkeypatch, model_crop, hand_made_data, client):
    valid_json = {"latitude": 34.9, "longitude": 32.5, "ph": 5.0, "top": 2}
    captured = {}
    crop_1 = replace(
        model_crop,
        name="crop_1",
        scientific_name="scientific_crop_1",
        temperature=Range(10, 20, 30, 40),
    )
    crop_2 = replace(
        model_crop,
        name="crop_2",
        scientific_name="scientific_crop_2",
        temperature=Range(20, 30, 40, 50),
    )
    crops = [crop_1, crop_2, model_crop]

    def fake_load_crops(path):
        return crops

    def fake_get(url, params=None, **kwargs):
        captured["params"] = params
        request = httpx.Request("GET", url, params=params)
        return httpx.Response(status_code=200, json=hand_made_data, request=request)

    monkeypatch.setattr(httpx, "get", fake_get)
    monkeypatch.setattr(croprec.api, "load_crops", fake_load_crops)
    response = client.post("/recommendations", json=valid_json)
    result_list = response.json()
    assert response.status_code == 200
    assert len(result_list) == 2
    assert result_list[1]["name"] == "crop_1"
    assert result_list[1]["scientific_name"] == "scientific_crop_1"
    assert result_list[1]["extra_water_mm"] == pytest.approx(34.0)
    assert result_list[0]["name"] == "flower"
    assert result_list[1]["score"] == pytest.approx(0.2)
    assert result_list[0]["rank"] == 1
    assert captured["params"]["latitude"] == 34.9
    assert captured["params"]["longitude"] == 32.5


def test_the_cache_working(monkeypatch, model_crop, hand_made_data, client):
    valid_json = {"latitude": 34.9, "longitude": 32.5, "ph": 5.0, "top": 2}
    valid_json_next = {
        "latitude": 34.900002,
        "longitude": 32.50002,
        "ph": 5.0,
        "top": 1,
    }
    captured = []

    def fake_load_crops(path):
        return [model_crop]

    def fake_get(url, params=None, **kwargs):
        captured.append("api_call")
        request = httpx.Request("GET", url, params=params)
        return httpx.Response(status_code=200, json=hand_made_data, request=request)

    monkeypatch.setattr(httpx, "get", fake_get)
    monkeypatch.setattr(croprec.api, "load_crops", fake_load_crops)
    response = client.post("/recommendations", json=valid_json)
    response_next = client.post("/recommendations", json=valid_json_next)
    assert response.status_code == 200
    assert response_next.status_code == 200
    assert len(captured) == 1
