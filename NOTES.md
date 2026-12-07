Broke: min_years took the last number ("0-2 yrs" -> 2, "1-3 years" -> 3), so those posts failed is_fresher (min <= 1).
Broke: normalize_city looked up aliases with raw case ("Bangalore" missed "bangalore"); dedupe keyed on raw company/title/city, so case variants survived.
Changed: feed.py: new parse_experience() -> (min, max) handles ranges, en dash, "to", "2+", words; min_years returns its min (still an int).
Changed: unknown/empty experience stays None = not fresher (kept the existing rule). normalize_city trims, collapses spaces, casefolds before alias lookup.
Changed: dedupe key = casefolded company + title + normalised city, or the URL without utm_* params; the newest copy wins, first position kept.
Added: search() in feed.py; GET /jobs?city=&q=&fresher_only= in jobfeed/api.py (FastAPI, CORS *, JOBS_PATH). Run: uvicorn jobfeed.api:app --reload
Added: web/ vanilla mobile page; web/feed.js mirrors the Python rules (same result on 224 filter combos). Live: https://web-two-mocha-695afu6onp.vercel.app
Tests: 3 given + 18 in tests_extra/ (edge cases, search, API); tests/ untouched. Lighthouse mobile: perf 99-100, a11y 100.
Threw away: a tuple-returning min_years (breaks the given tests) and rendering all 161 cards at once (perf 91); now 24 per page.
Skipped: a DB or build step (one JSON file is enough); the page reads its own copy of jobs.json, or /jobs when ?api=<base> is set.
