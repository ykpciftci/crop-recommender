import httpx

import croprec.api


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
