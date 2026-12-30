import requests


def test_smoke():
    response = requests.get("http://127.0.0.1:8002/", timeout=5)
    assert response.status_code == 200
    assert '<table class="schedule__table"' in response.text

    has_shifts = '<th scope="row">' in response.text
    no_shifts = "No shifts scheduled." in response.text
    assert has_shifts or no_shifts