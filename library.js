/* The library: every entry in entries.js, oldest first, with a search by words and by where the text lives. */
(function () {
  "use strict";
  var entries = (window.ENTRIES || []).slice().sort(function (a, b) { return a.year - b.year || a.title.localeCompare(b.title); });
  var people = window.CONTRIBUTORS || [];
  var $ = function (x) { return document.getElementById(x); };

  // the contributors each entry belongs to, by the same rule as their pages (author, then title or note)
  var words = people.map(function (p) {
    var last = p.search || p.name.replace(/ Jr\.$/, "").split(" ").slice(-1)[0];
    return { p: p, re: new RegExp("\\b" + last.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + "\\b") };
  });
  function fold(s) { return (s || "").normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase(); }
  entries.forEach(function (e) {
    e._by = words.filter(function (w) { return w.re.test(e.author); }).map(function (w) { return w.p; });
    e._about = words.filter(function (w) { return e._by.indexOf(w.p) < 0 && (w.re.test(e.title) || w.re.test(e.note || "")); }).map(function (w) { return w.p; });
    e._hay = fold([e.title, e.author, e.date, e.kind, e.note, e.source, e.year].join(" ") + " " +
                  e._about.map(function (p) { return p.name; }).join(" "));
  });

  function item(e) {
    var li = document.createElement("li");
    var a = document.createElement("a");
    a.href = e.url; if (!e.onsite) { a.target = "_blank"; a.rel = "noopener"; }
    a.className = "person-reading" + (e.book ? " book" : "");
    a.textContent = e.title;
    var meta = document.createElement("span"); meta.className = "person-reading-meta";
    var tag = document.createElement("span");
    tag.className = "reading-tag " + (e.onsite ? "is-here" : "is-away");
    if (e.onsite) {
      tag.innerHTML = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M2 3.2c1.9-.7 4-.6 6 .9 2-1.5 4.1-1.6 6-.9v9.6c-1.9-.7-4-.6-6 .9-2-1.5-4.1-1.6-6-.9z M8 4.1v9.6" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linejoin="round"/></svg>' + (e.watch ? "Read and watch here" : "Read here");
    } else {
      tag.textContent = (e.watchUrl ? "Read offsite" : "See offsite") + " ↗";
      tag.title = "Opens " + e.source + " in a new tab";
    }
    meta.appendChild(tag);
    if (e.watchUrl) {
      var w = document.createElement("a");
      w.className = "reading-tag is-away"; w.href = e.watchUrl; w.target = "_blank"; w.rel = "noopener";
      w.textContent = "Watch offsite ↗"; w.title = "Opens " + (e.watchSource || "the recording") + " in a new tab";
      meta.appendChild(w);
    }
    // author, linked to their page when they are a contributor
    if (e._by.length === 1) {
      var pa = document.createElement("a"); pa.href = "person.html?id=" + e._by[0].id; pa.textContent = e.author;
      pa.className = "library-person"; meta.appendChild(pa);
    } else meta.appendChild(document.createTextNode(e.author));
    meta.appendChild(document.createTextNode(", " + e.date + ". " + e.kind + (e.onsite ? "" : ". " + e.source)));
    if (e._about.length) {
      var ab = document.createElement("span"); ab.className = "library-about";
      ab.appendChild(document.createTextNode(" About: "));
      e._about.forEach(function (p, i) {
        if (i) ab.appendChild(document.createTextNode(", "));
        var x = document.createElement("a"); x.href = "person.html?id=" + p.id; x.textContent = p.name; x.className = "library-person";
        ab.appendChild(x);
      });
      meta.appendChild(ab);
    }
    li.appendChild(a); li.appendChild(meta);
    return li;
  }

  var list = $("library-list"), input = $("library-search");
  var items = entries.map(function (e) { var li = item(e); list.appendChild(li); return { e: e, li: li }; });

  function where() { var r = document.querySelector('input[name="where"]:checked'); return r ? r.value : "all"; }
  function update() {
    var terms = fold(input.value).split(/\s+/).filter(Boolean), w = where(), shown = 0;
    items.forEach(function (it) {
      var ok = terms.every(function (t) { return it.e._hay.indexOf(t) >= 0; }) &&
               (w === "all" || (w === "here") === !!it.e.onsite);
      it.li.hidden = !ok; if (ok) shown++;
    });
    var here = items.filter(function (it) { return !it.li.hidden && it.e.onsite; }).length;
    $("library-count").textContent = shown === items.length ? items.length + " works, " + here + " with the full text on this site." :
      shown + " of " + items.length + " works" + (shown ? ", " + here + " with the full text here." : ".");
    $("library-none").hidden = shown > 0;
    try { history.replaceState(null, "", input.value || w !== "all" ? "?q=" + encodeURIComponent(input.value) + (w !== "all" ? "&show=" + w : "") : location.pathname); } catch (err) {}
  }
  var q = new URLSearchParams(location.search);
  if (q.get("q")) input.value = q.get("q");
  if (q.get("show")) { var r = document.querySelector('input[name="where"][value="' + q.get("show") + '"]'); if (r) r.checked = true; }
  input.addEventListener("input", update);
  Array.prototype.forEach.call(document.querySelectorAll('input[name="where"]'), function (r) { r.addEventListener("change", update); });
  update();
})();
