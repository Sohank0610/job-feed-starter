from jobfeed.feed import dedupe, fresher_feed, is_fresher, load, min_years, normalize_city, parse_experience


def test_parse_experience_formats():
    assert parse_experience("0-2 yrs") == (0, 2)
    assert parse_experience("1 - 3 years") == (1, 3)
    assert parse_experience("1–3 Years") == (1, 3)          # en dash
    assert parse_experience("0 to 1 year") == (0, 1)
    assert parse_experience("2 years") == (2, 2)
    assert parse_experience("2+ yrs") == (2, None)
    assert parse_experience("2") == (2, 2)
    assert parse_experience("0") == (0, 0)
    for word in ("Fresher", "Freshers welcome", "Internship", "Entry level", "No experience"):
        assert parse_experience(word) == (0, 0)


def test_unknown_experience_is_none_and_not_fresher():
    for value in (None, "", "   ", "negotiable"):
        assert parse_experience(value) is None
        assert min_years(value) is None
        assert not is_fresher({"experience": value})
    assert not is_fresher({})


def test_fresher_threshold_uses_minimum():
    assert is_fresher({"experience": "0-2 yrs"})
    assert is_fresher({"experience": "1-3 years"})
    assert not is_fresher({"experience": "2+ years"})
    assert not is_fresher({"experience": "3-5 years"})


def test_normalize_city_variants():
    assert normalize_city("  pune ") == normalize_city("PUNE") == normalize_city("Pune") == "Pune"
    assert normalize_city("BANGALORE") == "Bengaluru"
    assert normalize_city("navi   MUMBAI") == "Mumbai"
    assert normalize_city("delhi") == "New Delhi"
    assert normalize_city(None) == ""


def test_dedupe_keeps_newest_in_first_position():
    old = {"company": "Acme", "title": "Analyst", "city": "Pune", "posted_on": "2026-11-01", "url": "https://x/1"}
    other = {"company": "Beta", "title": "Dev", "city": "Pune", "posted_on": "2026-11-05", "url": "https://x/2"}
    new = {"company": "ACME", "title": "analyst", "city": "pune", "posted_on": "2026-11-09", "url": "https://x/9"}
    assert dedupe([old, other, new]) == [new, other]


def test_dedupe_alias_city_and_utm_url():
    a = {"company": "Acme", "title": "Analyst", "city": "Bangalore", "url": "https://X/1?utm_source=a&ref=7"}
    b = {"company": "Acme", "title": "Analyst", "city": "Bengaluru", "url": "https://y/2"}
    c = {"company": "Other", "title": "Other", "city": "Pune", "url": "https://x/1?ref=7&utm_medium=b"}
    assert dedupe([a, b, c]) == [a]


def test_dedupe_does_not_mutate_and_skips_bad_records():
    job = {"company": "Acme", "title": "Analyst", "city": "pune"}
    snapshot = dict(job)
    assert dedupe([job, None, "junk"]) == [job]
    fresher_feed([dict(job, experience="Fresher")])
    assert job == snapshot


def test_real_data_feed_is_clean():
    feed = fresher_feed(load())
    assert feed and all(is_fresher(j) for j in feed)
    assert {"Bangalore", "PUNE", "Gurgaon", "Delhi"}.isdisjoint({j["city"] for j in feed})
