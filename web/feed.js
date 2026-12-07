/* Job feed rules: a mirror of jobfeed/feed.py. Keep both in step. */
(function (root) {
  "use strict";

  var CITY_ALIASES = { bangalore: "Bengaluru", gurgaon: "Gurugram", delhi: "New Delhi", "navi mumbai": "Mumbai" };
  var FRESHER_WORDS = ["fresher", "intern", "entry level", "entry-level", "no experience"];
  var RANGE = /(\d+)\s*(?:-|–|—|to)\s*(\d+)/;
  var PLUS = /(\d+)\s*\+/;

  function clean(text) {
    return text == null ? "" : String(text).split(/\s+/).filter(Boolean).join(" ");
  }

  function titleCase(s) {
    return s.replace(/[A-Za-z]+/g, function (w) { return w[0].toUpperCase() + w.slice(1).toLowerCase(); });
  }

  function normalizeCity(city) {
    var c = clean(city);
    if (!c) return "";
    var alias = CITY_ALIASES[c.toLowerCase()];
    return alias || titleCase(c);
  }

  function parseExperience(exp) {
    var e = clean(exp).toLowerCase();
    if (!e) return null;
    if (FRESHER_WORDS.some(function (w) { return e.indexOf(w) !== -1; })) return [0, 0];
    var m = e.match(RANGE);
    if (m) { var a = +m[1], b = +m[2]; return [Math.min(a, b), Math.max(a, b)]; }
    m = e.match(PLUS);
    if (m) return [+m[1], null];
    var nums = (e.match(/\d+/g) || []).map(Number);
    return nums.length ? [Math.min.apply(null, nums), Math.max.apply(null, nums)] : null;
  }

  function minYears(exp) {
    var p = parseExperience(exp);
    return p ? p[0] : null;
  }

  function isFresher(job) {
    if (!job || typeof job !== "object") return false;
    var y = minYears(job.experience);
    return y !== null && y <= 1;
  }

  function normalizeUrl(url) {
    var u = clean(url);
    if (!u) return "";
    try {
      var p = new URL(u);
      var keep = new URLSearchParams();
      p.searchParams.forEach(function (v, k) { if (k.toLowerCase().indexOf("utm_") !== 0) keep.append(k, v); });
      var q = keep.toString();
      return p.protocol + "//" + p.host + p.pathname.replace(/\/+$/, "") + (q ? "?" + q : "");
    } catch (e) {
      return u.toLowerCase();
    }
  }

  /* "YYYY-MM-DD..." -> Date at local midnight, or null. */
  function posted(job) {
    var m = /^(\d{4})-(\d{2})-(\d{2})/.exec(clean(job && job.posted_on));
    if (!m) return null;
    var d = new Date(+m[1], +m[2] - 1, +m[3]);
    return d.getMonth() === +m[2] - 1 && d.getDate() === +m[3] ? d : null;
  }

  function dedupeKeys(job) {
    var keys = [];
    var company = clean(job.company).toLowerCase(), title = clean(job.title).toLowerCase();
    if (company || title) keys.push("post|" + company + "|" + title + "|" + normalizeCity(job.city).toLowerCase());
    var url = normalizeUrl(job.url);
    if (url) keys.push("url|" + url);
    return keys;
  }

  function isNewer(a, b) {
    var da = posted(a), db = posted(b);
    return da !== null && (db === null || da > db);
  }

  function dedupe(jobs) {
    var out = [], where = new Map();
    (jobs || []).forEach(function (j) {
      if (!j || typeof j !== "object") return;
      var keys = dedupeKeys(j);
      var hit = keys.find(function (k) { return where.has(k); });
      var pos;
      if (hit === undefined) { pos = out.length; out.push(j); }
      else { pos = where.get(hit); if (isNewer(j, out[pos])) out[pos] = j; }
      keys.forEach(function (k) { where.set(k, pos); });
    });
    return out;
  }

  function search(jobs, city, roleContains, fresherOnly) {
    if (fresherOnly === undefined) fresherOnly = true;
    var wantCity = normalizeCity(city).toLowerCase();
    var query = clean(roleContains).toLowerCase();
    var results = [];
    dedupe(jobs).forEach(function (j) {
      var title = clean(j.title);
      if (!title) return;
      if (fresherOnly && !isFresher(j)) return;
      var jobCity = normalizeCity(j.city);
      if (wantCity && jobCity.toLowerCase() !== wantCity) return;
      if (query && title.toLowerCase().indexOf(query) === -1) return;
      results.push(Object.assign({}, j, { city: jobCity }));
    });
    return results
      .map(function (j, i) { return { j: j, i: i, d: posted(j) }; })
      .sort(function (a, b) {
        if (!a.d !== !b.d) return a.d ? -1 : 1;          // missing dates last
        return (a.d && b.d && b.d - a.d) || a.i - b.i;  // newest first, stable
      })
      .map(function (x) { return x.j; });
  }

  var api = { normalizeCity: normalizeCity, parseExperience: parseExperience, minYears: minYears,
              isFresher: isFresher, dedupe: dedupe, search: search, posted: posted };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.JobFeed = api;
})(this);
