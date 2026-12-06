(function () {
  "use strict";

  var STORE_KEY = "realizing-conservatism:read";
  var KIND_ORDER = ["Book", "Essay", "Speech", "Document", "Story", "Video"];
  var KIND_PLURAL = { Book: "Books", Essay: "Essays", Speech: "Speeches", Document: "Documents", Story: "Stories", Video: "Video" };

  var entries = (window.ENTRIES || []).map(function (e, i) {
    e.id = e.id || slug(e.author + "-" + e.title);
    e._order = i;
    return e;
  });
  var sections = window.SECTIONS || [];

  var state = {
    section: sections.length ? sections[0].id : null,
    kind: "All",
    q: "",
    hideRead: false,
    read: loadRead()
  };

  var el = {
    sections: document.getElementById("sections"),
    kinds: document.getElementById("kinds"),
    q: document.getElementById("q"),
    hideRead: document.getElementById("hideRead"),
    progress: document.getElementById("progress"),
    timeline: document.getElementById("timeline"),
    empty: document.getElementById("empty")
  };

  function slug(s) {
    return s.toLowerCase().normalize("NFKD").replace(/[^\w\s-]/g, "").trim().replace(/[\s_]+/g, "-").slice(0, 80);
  }

  function loadRead() {
    try {
      var raw = window.localStorage.getItem(STORE_KEY);
      return raw ? JSON.parse(raw) : {};
    } catch (err) {
      return {};
    }
  }

  function saveRead() {
    try { window.localStorage.setItem(STORE_KEY, JSON.stringify(state.read)); } catch (err) { /* storage unavailable */ }
  }

  function text(tag, cls, content) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (content != null) n.textContent = content;
    return n;
  }

  function inSection() {
    return entries.filter(function (e) { return !state.section || e.section === state.section; });
  }

  function renderSections() {
    el.sections.innerHTML = "";
    sections.forEach(function (s) {
      var b = text("button", null, s.name);
      b.type = "button";
      b.setAttribute("aria-pressed", String(s.id === state.section));
      b.addEventListener("click", function () {
        state.section = s.id;
        state.kind = "All";
        renderSections();
        renderKinds();
        renderList();
      });
      el.sections.appendChild(b);
    });
  }

  function renderKinds() {
    var present = {};
    inSection().forEach(function (e) { present[e.kind] = (present[e.kind] || 0) + 1; });
    var kinds = ["All"].concat(KIND_ORDER.filter(function (k) { return present[k]; }));
    el.kinds.innerHTML = "";
    kinds.forEach(function (k) {
      var b = text("button", null, k === "All" ? "Everything" : KIND_PLURAL[k] || k);
      b.type = "button";
      b.setAttribute("aria-pressed", String(k === state.kind));
      b.addEventListener("click", function () {
        state.kind = k;
        renderKinds();
        renderList();
      });
      el.kinds.appendChild(b);
    });
  }

  function matches(e) {
    if (state.kind !== "All" && e.kind !== state.kind) return false;
    if (state.hideRead && state.read[e.id]) return false;
    if (state.q) {
      var hay = [e.title, e.author, e.source, e.note, e.date].join(" ").toLowerCase();
      var terms = state.q.toLowerCase().split(/\s+/).filter(Boolean);
      for (var i = 0; i < terms.length; i++) if (hay.indexOf(terms[i]) === -1) return false;
    }
    return true;
  }

  function renderList() {
    var pool = inSection().slice().sort(function (a, b) { return a.year - b.year || a._order - b._order; });
    var shown = pool.filter(matches);
    el.timeline.innerHTML = "";
    var lastYear = null;

    shown.forEach(function (e) {
      var li = text("li", "entry");
      if (e.year !== lastYear) { li.classList.add("new-year"); li.id = "y" + (e.year < 0 ? "bc" + (-e.year) : e.year); }
      if (state.read[e.id]) li.classList.add("is-read");
      lastYear = e.year;

      var year = text("p", "year", window.yearLabel(e.year));
      year.setAttribute("aria-hidden", li.classList.contains("new-year") ? "false" : "true");

      var body = text("div", "body");
      var h = text("h2", "title" + (e.book ? " book" : ""));
      var a = text("a", null, e.title);
      a.href = e.url;
      if (!e.onsite) { a.target = "_blank"; a.rel = "noopener"; }
      h.appendChild(a);
      body.appendChild(h);

      var by = text("p", "byline");
      by.appendChild(document.createTextNode(e.author + ", "));
      by.appendChild(text("span", "date", e.date));
      body.appendChild(by);

      if (e.note) body.appendChild(text("p", "note", e.note));

      var meta = text("p", "meta");
      meta.appendChild(text("span", null, e.kind));
      var src = text("a", null, e.onsite ? "Read the full text here" : (e.kind === "Video" ? "Watch on " : "Read at ") + e.source);
      src.href = e.url;
      if (!e.onsite) { src.target = "_blank"; src.rel = "noopener"; }
      meta.appendChild(src);
      body.appendChild(meta);

      var mark = text("label", "mark");
      var cb = document.createElement("input");
      cb.type = "checkbox";
      cb.checked = !!state.read[e.id];
      cb.setAttribute("aria-label", "Mark “" + e.title + "” as read");
      cb.addEventListener("change", function () {
        if (cb.checked) state.read[e.id] = true; else delete state.read[e.id];
        saveRead();
        li.classList.toggle("is-read", cb.checked);
        markText.textContent = cb.checked ? "Read" : "Mark as read";
        renderProgress();
        if (state.hideRead && cb.checked) renderList();
      });
      var markText = text("span", null, cb.checked ? "Read" : "Mark as read");
      mark.appendChild(cb);
      mark.appendChild(markText);

      li.appendChild(year);
      li.appendChild(body);
      li.appendChild(mark);
      el.timeline.appendChild(li);
    });

    el.empty.hidden = shown.length > 0;
    renderProgress();
  }

  function renderProgress() {
    var pool = inSection();
    var done = pool.filter(function (e) { return state.read[e.id]; }).length;
    el.progress.textContent = done + " of " + pool.length + " read";
  }

  el.q.addEventListener("input", function () { state.q = el.q.value.trim(); renderList(); });
  el.hideRead.addEventListener("change", function () { state.hideRead = el.hideRead.checked; renderList(); });
  document.addEventListener("keydown", function (ev) {
    if (ev.key === "/" && document.activeElement !== el.q && !/input|textarea/i.test(document.activeElement.tagName)) {
      ev.preventDefault();
      el.q.focus();
    }
  });

  var params = new URLSearchParams(window.location.search);
  if (params.get("q")) { state.q = params.get("q"); el.q.value = state.q; }

  renderSections();
  renderKinds();
  renderList();

  if (window.location.hash) {
    var target = document.getElementById(window.location.hash.slice(1));
    if (target) target.scrollIntoView();
  }
})();
