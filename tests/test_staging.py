import requests


def test_smoke():
    response = requests.get("http://127.0.0.1:8002/", timeout=5)
    assert response.status_code == 200
    assert "XYZ Clinic" in response.text