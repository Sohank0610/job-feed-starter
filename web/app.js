(function () {
  "use strict";
  var F = window.JobFeed;
  var $ = function (id) { return document.getElementById(id); };
  var list = $("results"), status = $("status"), citySel = $("city"), q = $("q");
  var stateBox = $("state"), cardTpl = $("card-tpl"), more = $("more");
  var params = new URLSearchParams(location.search);
  var apiBase = (params.get("api") || "").replace(/\/+$/, "");
  var feed = [];
  var rtf = window.Intl && Intl.RelativeTimeFormat ? new Intl.RelativeTimeFormat("en", { numeric: "auto" }) : null;
  var dateFmt = new Intl.DateTimeFormat("en-IN", { day: "numeric", month: "short", year: "numeric" });

  function relative(d) {
    var today = new Date(); today.setHours(0, 0, 0, 0);
    var days = Math.round((d - today) / 86400000);
    if (!rtf) return dateFmt.format(d);
    if (Math.abs(days) < 30) return rtf.format(days, "day");
    if (Math.abs(days) < 365) return rtf.format(Math.round(days / 30), "month");
    return rtf.format(Math.round(days / 365), "year");
  }

  function isoDate(d) {
    return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0");
  }

  function showState(kind, message) {
    stateBox.hidden = !kind;
    stateBox.className = "state" + (kind ? " state--" + kind : "");
    stateBox.textContent = "";
    if (!kind) return;
    var p = document.createElement("p");
    p.textContent = message;
    stateBox.appendChild(p);
    if (kind === "error") {
      var btn = document.createElement("button");
      btn.type = "button"; btn.className = "btn"; btn.textContent = "Retry";
      btn.addEventListener("click", start);
      stateBox.appendChild(btn);
      btn.focus();
    }
  }

  function card(job) {
    var node = cardTpl.content.firstElementChild.cloneNode(true);
    node.querySelector(".card__title").textContent = job.title;
    node.querySelector(".card__company").textContent = job.company || "Company not listed";
    node.querySelector(".card__city").textContent = job.city || "Location not listed";
    node.querySelector(".card__exp").textContent = job.experience || "Experience not listed";
    var time = node.querySelector("time"), d = F.posted(job);
    if (d) { time.dateTime = isoDate(d); time.title = dateFmt.format(d); time.textContent = "Posted " + relative(d); }
    else time.remove();
    var link = node.querySelector(".card__apply");
    if (/^https?:\/\//i.test(job.url || "")) {
      link.href = job.url;
      link.setAttribute("aria-label", "Apply for " + job.title + " at " + (job.company || "this company") + " (opens in a new tab)");
    } else link.remove();
    return node;
  }

  function syncUrl() {
    var p = new URLSearchParams();
    if (citySel.value) p.set("city", citySel.value);
    if (q.value.trim()) p.set("q", q.value.trim());
    if (apiBase) p.set("api", apiBase);
    var s = p.toString();
    history.replaceState(null, "", location.pathname + (s ? "?" + s : ""));
  }

  var PAGE = 24, rows = [], shown = 0;

  function appendCards(count) {
    var frag = document.createDocumentFragment(), first = null;
    rows.slice(shown, shown + count).forEach(function (job) {
      var li = document.createElement("li"), c = card(job);
      li.appendChild(c); frag.appendChild(li);
      if (!first) first = c;
    });
    list.appendChild(frag);
    shown = Math.min(rows.length, shown + count);
    more.hidden = shown >= rows.length;
    more.textContent = "Show more (" + (rows.length - shown) + " left)";
    return first;
  }

  function render() {
    rows = F.search(feed, citySel.value, q.value, true);
    shown = 0;
    syncUrl();
    list.textContent = "";
    list.setAttribute("aria-busy", "false");
    appendCards(PAGE);
    var where = citySel.value ? " in " + citySel.value : " across all cities";
    var what = q.value.trim() ? " matching “" + q.value.trim() + "”" : "";
    status.textContent = rows.length + " fresher job" + (rows.length === 1 ? "" : "s") + where + what;
    showState(rows.length ? null : "empty", "No fresher jobs match — try another city or a shorter search.");
  }

  function fillCities(wanted) {
    var cities = Array.from(new Set(F.search(feed).map(function (j) { return j.city; }).filter(Boolean)))
      .sort(function (a, b) { return a.localeCompare(b); });
    citySel.length = 1;
    cities.forEach(function (c) { citySel.add(new Option(c, c)); });
    var match = F.normalizeCity(wanted);
    citySel.value = cities.indexOf(match) !== -1 ? match : "";
  }

  function skeleton() {
    list.setAttribute("aria-busy", "true");
    list.textContent = "";
    for (var i = 0; i < 6; i++) {
      var li = document.createElement("li");
      li.className = "skeleton"; li.setAttribute("aria-hidden", "true");
      list.appendChild(li);
    }
    status.textContent = "Loading jobs…";
  }

  function start() {
    more.hidden = true;
    showState(null);
    skeleton();
    var url = apiBase ? apiBase + "/jobs?fresher_only=false" : "./jobs.json";
    fetch(url, { cache: "no-cache" })
      .then(function (r) { if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); })
      .then(function (data) {
        if (!Array.isArray(data)) throw new Error("Unexpected data");
        feed = data;
        fillCities(new URLSearchParams(location.search).get("city"));
        render();
      })
      .catch(function () {
        list.textContent = "";
        list.setAttribute("aria-busy", "false");
        status.textContent = "";
        showState("error", "Couldn’t load jobs. Check your connection and try again.");
      });
  }

  var timer;
  more.addEventListener("click", function () {
    var first = appendCards(PAGE);
    if (first) { first.tabIndex = -1; first.focus(); }   // keyboard users land on the first new card
  });
  q.value = params.get("q") || "";
  q.addEventListener("input", function () { clearTimeout(timer); timer = setTimeout(render, 150); });
  citySel.addEventListener("change", render);
  $("filters").addEventListener("submit", function (e) { e.preventDefault(); clearTimeout(timer); render(); });
  start();
})();
