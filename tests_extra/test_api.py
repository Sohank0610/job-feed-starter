from fastapi.testclient import TestClient

from jobfeed.api import JOBS, app
from jobfeed.feed import search

client = TestClient(app)


def get(params=None):
    r = client.get("/jobs", params=params or {})
    assert r.status_code == 200
    assert r.headers["content-type"].startswith("application/json")
    return r.json()


def test_no_filters_returns_fresher_feed():
    body = get()
    assert body == search(JOBS) and len(body) > 0


def test_city_only_and_case_insensitive():
    assert get({"city": "Pune"}) == get({"city": "pune"}) == get({"city": "PUNE"}) == search(JOBS, city="Pune")


def test_city_and_query():
    body = get({"city": "Pune", "q": "analyst"})
    assert body == search(JOBS, city="Pune", role_contains="analyst")
    assert all("analyst" in j["title"].lower() for j in body)


def test_unknown_city_is_empty_list_and_fresher_only_flag():
    assert get({"city": "Atlantis"}) == []
    assert len(get({"fresher_only": "false"})) > len(get({"fresher_only": "1"}))
    assert get({"fresher_only": "0"}) == get({"fresher_only": "false"})


def test_cors_header():
    r = client.get("/jobs", headers={"Origin": "https://example.com"})
    assert r.headers["access-control-allow-origin"] == "*"
