# job-feed-starter (practice repo for a hiring task)

**Live fresher feed:** https://web-two-mocha-695afu6onp.vercel.app

**Code:** https://github.com/Sohank0610/job-feed-starter

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed: posts that accept 0–1 years of experience, with cities cleaned and duplicates removed. See `ISSUE.md` for the brief and `NOTES.md` for what changed.

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1        # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

## Tests

```powershell
python -m pytest -q                 # runs tests/ (given) and tests_extra/ (added)
```

## API

```powershell
uvicorn jobfeed.api:app --reload    # http://127.0.0.1:8000/docs
```

`GET /jobs?city=Pune&q=analyst` returns a JSON array, newest first. The parameters:

| Param | Meaning | Default |
|---|---|---|
| `city` | City, any case; aliases apply (`bangalore` = `Bengaluru`) | all cities |
| `q` | Case-insensitive text in the job title | no filter |
| `fresher_only` | `true/false/1/0` | `true` |

Set `JOBS_PATH` to read a different jobs file. In Python, use `search(jobs, city=None, role_contains=None, fresher_only=True)` from `jobfeed.feed`.

## Frontend

A static page in `web/` (vanilla HTML/CSS/JS, no build step). It reads `web/jobs.json`, a copy of `data/jobs.json`, and applies the same rules as the Python code (`web/feed.js`).

```powershell
python -m http.server 8080 --directory web     # http://127.0.0.1:8080
```

- Filters live in the URL (`?city=Pune&q=analyst`), so a filtered view can be shared.
- Add `?api=http://127.0.0.1:8000` to read from the API instead of the JSON file.
- If `data/jobs.json` changes, copy it again: `Copy-Item data\jobs.json web\jobs.json`.
- Deploy: `vercel deploy web --prod`.
