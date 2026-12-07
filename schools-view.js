(function () {
  "use strict";
  // Schools page: one column per continent, its map on top, its schools below (data in schools.js).
  var root = document.getElementById("schools");
  if (!root || !window.SCHOOLS) return;
  var byId = {};
  (window.CONTRIBUTORS || []).forEach(function (p) { byId[p.id] = p; });
  function el(tag, cls, txt) { var n = document.createElement(tag); if (cls) n.className = cls; if (txt != null) n.textContent = txt; return n; }
  function slug(s) { return s.toLowerCase().replace(/&/g, "and").replace(/[^a-z]+/g, "-"); }

  var nav = el("nav", "schools-nav"); nav.setAttribute("aria-label", "Continents");
  var cols = el("div", "continent-cols");
  root.appendChild(nav); root.appendChild(cols);

  window.SCHOOLS.forEach(function (c) {
    var cid = "continent-" + slug(c.continent);
    var jump = el("a", null, c.continent); jump.href = "#" + cid;
    jump.addEventListener("click", function (e) { e.preventDefault(); show(document.getElementById(cid)); history.replaceState(null, "", "#" + cid); });
    nav.appendChild(jump);

    var col = el("article", "continent"); col.id = cid;
    if (c.map) {
      var fig = el("figure", "continent-map"), img = el("img");
      img.src = c.map + "?v=" + (window.ASSET_VERSION || ""); img.alt = "Map of " + c.continent; img.loading = "lazy"; img.decoding = "async";
      fig.appendChild(img); col.appendChild(fig);
    }
    col.appendChild(el("h3", "continent-name", c.continent));
    if (!c.schools.length) col.appendChild(el("p", "school-empty", "No thinkers added yet."));
    c.schools.forEach(function (s) {
      var box = el("div", "school" + (s.members.length ? "" : " is-empty")); box.id = s.id;
      // the school's name opens its description, to keep the columns short
      var h = el("h4"), btn = el("button", "school-toggle", s.name);
      btn.type = "button"; btn.setAttribute("aria-expanded", "false");
      var about = el("p", "school-about", s.about); about.id = s.id + "-about"; about.hidden = true;
      btn.setAttribute("aria-controls", about.id);
      btn.addEventListener("click", function () { var open = about.hidden; about.hidden = !open; btn.setAttribute("aria-expanded", String(open)); });
      h.appendChild(btn); box.appendChild(h); box.appendChild(about);
      if (!s.members.length) box.appendChild(el("p", "school-none", "None yet"));
      else {
        var ul = el("ul", "school-members");
        s.members.map(function (id) { return byId[id]; }).filter(Boolean)
          .sort(function (a, b) { return (a.born == null ? Infinity : a.born) - (b.born == null ? Infinity : b.born); })
          .forEach(function (p) {
            var li = el("li"), a = el("a", null, p.name);
            a.href = "person.html?id=" + encodeURIComponent(p.id);
            li.appendChild(a); ul.appendChild(li);
          });
        box.appendChild(ul);
      }
      col.appendChild(box);
    });
    cols.appendChild(col);
  });

  // Bring a continent column (or a school) into view, sideways too on narrow screens.
  function show(node) {
    if (!node) return;
    var col = node.closest(".continent") || node;
    cols.scrollTo({ left: col.offsetLeft - cols.offsetLeft, behavior: "smooth" });
    node.scrollIntoView({ block: node === col ? "start" : "center" });
  }
  // Arriving from a thinker's page at #school-id: open and mark that school.
  function mark() {
    document.querySelectorAll(".school.is-target").forEach(function (n) { n.classList.remove("is-target"); });
    var t = location.hash && document.getElementById(location.hash.slice(1));
    if (t && t.classList.contains("school")) {
      t.classList.add("is-target");
      var b = t.querySelector(".school-toggle"); if (b && b.getAttribute("aria-expanded") === "false") b.click();
    }
    show(t);
  }
  window.addEventListener("hashchange", mark);
  if (location.hash) mark();
})();
