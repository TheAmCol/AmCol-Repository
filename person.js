(function () {
  "use strict";

  var people = window.CONTRIBUTORS || [];
  var entries = window.ENTRIES || [];
  var id = new URLSearchParams(window.location.search).get("id");
  var index = -1;
  for (var i = 0; i < people.length; i++) if (people[i].id === id) index = i;
  var $ = function (x) { return document.getElementById(x); };

  if (index < 0) {
    $("person").hidden = true;
    document.querySelector(".person-nav").hidden = true;
    $("missing").hidden = false;
    return;
  }

  var p = people[index];
  var last = p.search || p.name.replace(/ Jr\.$/, "").split(" ").slice(-1)[0];
  document.title = p.name + ": The American Collar Conservative Compendium";

  $("p-img").src = p.image;
  $("p-img").alt = "Portrait of " + p.name;
  $("p-name").textContent = p.name;
  $("p-life").textContent = window.lifeSpan(p);
  $("p-place").textContent = p.place;
  if (p.placeLabel) $("p-place-label").textContent = p.placeLabel;
  $("p-society").textContent = p.society;
  // Schools of thought, grouped by continent, each linking to its place on the Contributors page
  var mine = window.schoolsOf ? window.schoolsOf(p.id) : [];
  if (mine.length) {
    var dd = $("p-schools"), groups = {};
    mine.forEach(function (m) { (groups[m.continent] = groups[m.continent] || []).push(m.school); });
    Object.keys(groups).forEach(function (c, i) {
      var line = document.createElement("span"); line.className = "p-school-line";
      line.appendChild(document.createTextNode(c + ": "));
      groups[c].forEach(function (s, k) {
        if (k) line.appendChild(document.createTextNode(", "));
        var a = document.createElement("a"); a.href = "schools.html#" + s.id; a.textContent = s.name.replace(/^Proto-Conservative: .*/, "Proto-Conservative"); line.appendChild(a);
      });
      dd.appendChild(line);
    });
    $("p-schools-row").hidden = false;
  }
  $("p-map").href = "map.html#" + p.id;
  // Why this person matters (blurbs.js)
  var blurb = (window.BLURBS || {})[p.id];
  if (blurb) {
    // _Title_ marks a title in italics; built as text nodes, never as HTML
    blurb.split(/(_[^_]+_)/).forEach(function (part) {
      if (/^_[^_]+_$/.test(part)) { var em = document.createElement("em"); em.textContent = part.slice(1, -1); $("p-blurb").appendChild(em); }
      else if (part) $("p-blurb").appendChild(document.createTextNode(part));
    });
    $("about-blurb").hidden = false;
  }
  Array.prototype.forEach.call(document.querySelectorAll(".p-short"), function (n) { n.textContent = p.short || last; });

  // Content from them (author), and about or referencing them (named in the title or note)
  var word = new RegExp("\\b" + last.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + "\\b");
  var by = [], about = [];
  entries.forEach(function (e) {
    if (word.test(e.author)) by.push(e);
    else if (word.test(e.title) || word.test(e.note || "")) about.push(e);
  });

  function fill(listId, sectionId, items) {
    if (!items.length) return;
    $(sectionId).hidden = false;
    var ol = $(listId);
    items.sort(function (a, b) { return a.year - b.year; }).forEach(function (e) {
      var li = document.createElement("li");
      var a = document.createElement("a");
      a.href = e.url; if (!e.onsite) { a.target = "_blank"; a.rel = "noopener"; }
      a.className = "person-reading" + (e.book ? " book" : "");
      a.textContent = e.title;
      var meta = document.createElement("span");
      meta.className = "person-reading-meta";
      // a small tag: the full text is here, or the link goes out to the publisher or archive
      var tag = document.createElement("span");
      tag.className = "reading-tag " + (e.onsite ? "is-here" : "is-away");
      if (e.onsite) {
        tag.innerHTML = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M2 3.2c1.9-.7 4-.6 6 .9 2-1.5 4.1-1.6 6-.9v9.6c-1.9-.7-4-.6-6 .9-2-1.5-4.1-1.6-6-.9z M8 4.1v9.6" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linejoin="round"/></svg>' + (e.watch ? "Read and watch here" : "Read here");
      } else {
        tag.textContent = (e.watchUrl ? "Read offsite" : "See offsite") + " \u2197";
        tag.title = "Opens " + e.source + " in a new tab";
      }
      meta.appendChild(tag);
      if (e.watchUrl) {
        // a second link, to a recording kept elsewhere
        var w = document.createElement("a");
        w.className = "reading-tag is-away"; w.href = e.watchUrl; w.target = "_blank"; w.rel = "noopener";
        w.textContent = "Watch offsite \u2197"; w.title = "Opens " + (e.watchSource || "the recording") + " in a new tab";
        meta.appendChild(w);
      }
      meta.appendChild(document.createTextNode(e.author + ", " + e.date + ". " + e.kind + (e.onsite ? "" : ". " + e.source)));
      li.appendChild(a);
      li.appendChild(meta);
      ol.appendChild(li);
    });
  }
  fill("by-list", "by-section", by);
  fill("about-list", "about-section", about);
  if (!by.length && !about.length) $("none").hidden = false;

  // Previous and next contributor, in the gallery's order
  var prev = people[(index - 1 + people.length) % people.length];
  var next = people[(index + 1) % people.length];
  $("prev").href = "person.html?id=" + prev.id;
  $("prev").textContent = "Previous: " + prev.name;
  $("next").href = "person.html?id=" + next.id;
  $("next").textContent = "Next: " + next.name;
})();
