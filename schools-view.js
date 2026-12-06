(function () {
  "use strict";
  // Contributors page: schools of thought, grouped by continent (data in schools.js).
  var root = document.getElementById("schools");
  if (!root || !window.SCHOOLS) return;
  var byId = {};
  (window.CONTRIBUTORS || []).forEach(function (p) { byId[p.id] = p; });
  function el(tag, cls, txt) { var n = document.createElement(tag); if (cls) n.className = cls; if (txt != null) n.textContent = txt; return n; }
  function slug(s) { return s.toLowerCase().replace(/[^a-z]+/g, "-"); }

  var nav = el("nav", "schools-nav"); nav.setAttribute("aria-label", "Continents");
  root.appendChild(nav);
  window.SCHOOLS.forEach(function (c) {
    var cid = "continent-" + slug(c.continent);
    var jump = el("a", null, c.continent); jump.href = "#" + cid; nav.appendChild(jump);
    var sec = el("div", "continent"); sec.id = cid;
    sec.appendChild(el("h3", "continent-name", c.continent));
    var grid = el("div", "school-grid");
    c.schools.forEach(function (s) {
      var card = el("article", "school"); card.id = s.id;
      card.appendChild(el("h4", null, s.name));
      card.appendChild(el("p", "school-about", s.about));
      if (!s.members.length) { card.appendChild(el("p", "school-empty", "No thinkers added yet.")); card.classList.add("is-empty"); }
      else {
        var ul = el("ul", "school-members");
        s.members.map(function (id) { return byId[id]; }).filter(Boolean)
          .sort(function (a, b) { return a.born - b.born; })
          .forEach(function (p) {
            var li = el("li"), a = el("a"); a.href = "person.html?id=" + encodeURIComponent(p.id);
            if (p.image) { var img = el("img"); img.src = p.image; img.alt = ""; img.loading = "lazy"; img.decoding = "async"; a.appendChild(img); }
            a.appendChild(el("span", null, p.name));
            li.appendChild(a); ul.appendChild(li);
          });
        card.appendChild(ul);
      }
      grid.appendChild(card);
    });
    sec.appendChild(grid);
    root.appendChild(sec);
  });
  // arriving from a thinker's page at #school-id: mark that school
  function mark() {
    var t = location.hash && document.getElementById(location.hash.slice(1));
    document.querySelectorAll(".school.is-target").forEach(function (n) { n.classList.remove("is-target"); });
    if (t && t.classList.contains("school")) t.classList.add("is-target");
  }
  window.addEventListener("hashchange", mark);
  if (location.hash) { mark(); var t = document.getElementById(location.hash.slice(1)); if (t) t.scrollIntoView(); }
})();
