def test_invalid_input_with_bad_latitude(client):
    bad_json = {"latitude": 1234.9, "longitude": 32.5, "ph": 8.0, "top": 10}
    response = client.post("/recommendations", json=bad_json)
    error_detail = response.json()["detail"][0]
    assert response.status_code == 422
    assert error_detail["loc"] == ["body", "latitude"]
    assert error_detail["type"] == "less_than_equal"
