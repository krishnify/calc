from fastapi.testclient import TestClient

from calculator import app


client = TestClient(app)


def test_root_serves_calculator_ui():
    response = client.get("/")
    assert response.status_code == 200
    assert "Modern Calculator" in response.text


def test_calc_endpoint_returns_json_result():
    response = client.post("/api/calc", json={"expression": "2 + 3 * 4"})
    assert response.status_code == 200
    assert response.json()["result"] == 14.0
