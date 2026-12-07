from jobfeed.feed import is_fresher, load, search

JOBS = [
    {"id": "a", "title": "Data Analyst", "company": "Acme", "city": "pune", "experience": "0-2 yrs", "posted_on": "2026-11-02"},
    {"id": "b", "title": "Senior Analyst", "company": "Beta", "city": "PUNE", "experience": "5+ years", "posted_on": "2026-11-09"},
    {"id": "c", "title": "Frontend Developer", "company": "Gamma", "city": "Bangalore", "experience": "Fresher", "posted_on": "2026-11-05"},
    {"id": "d", "title": "Data Analyst", "company": "ACME", "city": "Pune ", "experience": "0-2 yrs", "posted_on": "2026-11-07"},
    {"id": "e", "title": "Tester", "company": "Delta", "city": "Pune", "experience": "Internship"},
    {"id": "f", "title": "", "company": "Bad", "city": "Pune", "experience": "Fresher", "posted_on": "2026-11-30"},
    {"id": "g", "title": "QA Intern", "company": "Eps", "city": None, "experience": None, "posted_on": "not a date"},
]


def ids(rows):
    return [r["id"] for r in rows]


def test_default_is_fresher_only_newest_first_deduped():
    # d replaces its older duplicate a; e has no date so it sorts last; f has no title.
    assert ids(search(JOBS)) == ["d", "c", "e"]


def test_city_is_case_insensitive_and_uses_aliases():
    assert ids(search(JOBS, city="pune")) == ids(search(JOBS, city=" PUNE ")) == ["d", "e"]
    assert ids(search(JOBS, city="bengaluru")) == ids(search(JOBS, city="BANGALORE")) == ["c"]
    assert search(JOBS, city="Atlantis") == []


def test_role_contains_and_fresher_only_false():
    assert ids(search(JOBS, role_contains="  ANALYST ")) == ["d"]
    assert ids(search(JOBS, city="Pune", role_contains="analyst", fresher_only=False)) == ["b", "d"]
    assert search(JOBS, city="", role_contains="") == search(JOBS)


def test_returns_new_dicts_with_clean_city_and_never_raises():
    raw = [dict(j) for j in JOBS]
    out = search(raw, fresher_only=False)
    assert raw == JOBS
    assert {r["city"] for r in out} <= {"Pune", "Bengaluru", ""}
    assert search([]) == [] and search(None) == []


def test_real_data():
    rows = search(load(), city="pune", role_contains="analyst")
    assert rows and all(is_fresher(r) and r["city"] == "Pune" and "analyst" in r["title"].lower() for r in rows)
    dates = [r["posted_on"] for r in rows]
    assert dates == sorted(dates, reverse=True)
