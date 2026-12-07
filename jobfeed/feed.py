"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re
from datetime import date, datetime
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

# Words that mean "no experience needed". Checked before any numbers.
FRESHER_WORDS = ("fresher", "intern", "entry level", "entry-level", "no experience")

_RANGE = re.compile(r"(\d+)\s*(?:-|–|—|to)\s*(\d+)")   # "0-2", "1 - 3", "1–3", "0 to 1"
_PLUS = re.compile(r"(\d+)\s*\+")                        # "2+", "5 +"


def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _clean(text):
    """Trim and collapse inner whitespace; None becomes ''."""
    return " ".join(str(text).split()) if text is not None else ""


def normalize_city(city):
    """'  PUNE ' -> 'Pune', 'Bangalore' -> 'Bengaluru'. Alias lookup ignores case."""
    c = _clean(city)
    if not c:
        return ""
    return CITY_ALIASES.get(c.casefold(), c.title())


def parse_experience(experience):
    """Experience text -> (min_years, max_years); max is None for '2+'. Unknown -> None."""
    e = _clean(experience).casefold()
    if not e:
        return None
    if any(w in e for w in FRESHER_WORDS):
        return (0, 0)
    m = _RANGE.search(e)
    if m:
        lo, hi = sorted((int(m.group(1)), int(m.group(2))))
        return (lo, hi)
    m = _PLUS.search(e)
    if m:
        return (int(m.group(1)), None)
    nums = [int(n) for n in re.findall(r"\d+", e)]
    return (min(nums), max(nums)) if nums else None


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    parsed = parse_experience(experience)
    return parsed[0] if parsed else None


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years. Unknown experience is not fresher."""
    if not isinstance(job, dict):
        return False
    y = min_years(job.get("experience"))
    return y is not None and y <= 1


def _normalize_url(url):
    """Lower-case scheme/host, drop utm_* params, fragment and trailing '/'."""
    u = _clean(url)
    if not u:
        return ""
    try:
        p = urlsplit(u)
    except ValueError:
        return u.casefold()
    query = [(k, v) for k, v in parse_qsl(p.query, keep_blank_values=True) if not k.lower().startswith("utm_")]
    return urlunsplit((p.scheme.lower(), p.netloc.lower(), p.path.rstrip("/"), urlencode(query), ""))


def _posted(job):
    """The post date as a date, or None if missing or unreadable."""
    value = job.get("posted_on") if isinstance(job, dict) else None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    text = _clean(value)
    for parse in (date.fromisoformat, lambda s: datetime.fromisoformat(s).date()):
        try:
            return parse(text)
        except ValueError:
            pass
    return None


def _dedupe_keys(job):
    keys = []
    company, title = _clean(job.get("company")).casefold(), _clean(job.get("title")).casefold()
    if company or title:
        keys.append(("post", company, title, normalize_city(job.get("city")).casefold()))
    url = _normalize_url(job.get("url"))
    if url:
        keys.append(("url", url))
    return keys


def _is_newer(a, b):
    da, db = _posted(a), _posted(b)
    return da is not None and (db is None or da > db)


def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city, ignoring case,
    or the same URL ignoring utm_* tracking params). The newest copy wins and takes
    the place of the first one, so input order is otherwise kept."""
    out, where = [], {}
    for j in jobs:
        if not isinstance(j, dict):
            continue
        keys = _dedupe_keys(j)
        pos = next((where[k] for k in keys if k in where), None)
        if pos is None:
            pos = len(out)
            out.append(j)
        elif _is_newer(j, out[pos]):
            out[pos] = j
        for k in keys:
            where[k] = pos
    return out


def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j.get("city"))) for j in dedupe(jobs) if is_fresher(j)]


def _newest_first(job):
    d = _posted(job)
    return (d is None, -d.toordinal() if d else 0)


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Cleaned, de-duplicated jobs filtered by city (case-insensitive, aliases applied)
    and title substring, newest first. Missing dates sort last; ties keep input order."""
    want_city = normalize_city(city).casefold()
    query = _clean(role_contains).casefold()
    results = []
    for j in dedupe(jobs or []):
        title = _clean(j.get("title"))
        if not title:
            continue
        if fresher_only and not is_fresher(j):
            continue
        job_city = normalize_city(j.get("city"))
        if want_city and job_city.casefold() != want_city:
            continue
        if query and query not in title.casefold():
            continue
        results.append(dict(j, city=job_city))
    return sorted(results, key=_newest_first)
