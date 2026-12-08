(function () {
  "use strict";
  // Schools page: a globe to explore by continent, then every school in one row of continent columns.
  // Data: schools.js (SCHOOLS), contributors.js (CONTRIBUTORS), globe-data.js (GLOBE, built by tools/globe_data.mjs).
  var root = document.getElementById("schools");
  if (!root || !window.SCHOOLS) return;
  var byId = {};
  (window.CONTRIBUTORS || []).forEach(function (p) { byId[p.id] = p; });
  function el(tag, cls, txt) { var n = document.createElement(tag); if (cls) n.className = cls; if (txt != null) n.textContent = txt; return n; }
  function slug(s) { return s.toLowerCase().replace(/&/g, "and").replace(/[^a-z]+/g, "-"); }
  var born = function (p) { return p.born == null ? Infinity : p.born; };

  // One school: its name opens its description; then its members, oldest first.
  function schoolBox(s, withId, onToggle, continent) {
    var box = el("div", "school" + (s.members.length ? "" : " is-empty"));
    if (withId) box.id = s.id;
    var h = el("h4"), btn = el("button", "school-toggle", s.name);
    btn.type = "button"; btn.setAttribute("aria-expanded", "false");
    var about = el("p", "school-about", s.about); about.id = (withId ? "" : "panel-") + s.id + "-about"; about.hidden = true;
    btn.setAttribute("aria-controls", about.id);
    btn.addEventListener("click", function () {
      var open = about.hidden; about.hidden = !open; btn.setAttribute("aria-expanded", String(open));
      if (onToggle) onToggle(s, open, box);
    });
    h.appendChild(btn); box.appendChild(h); box.appendChild(about);
    if (continent) {   // in the panel: where its thinkers worked, the countries the globe tints
      var names = countriesOf(s, continent).map(function (k) { return countryName(k); })
        .sort(function (a, b) { return a.replace(/^the /, "").localeCompare(b.replace(/^the /, "")); });
      if (names.length) about.appendChild(el("span", "school-where", "Its thinkers were active in " + list(names) + "."));
    }
    if (!s.members.length) box.appendChild(el("p", "school-none", "None yet"));
    else {
      var ul = el("ul", "school-members");
      s.members.map(function (id) { return byId[id]; }).filter(Boolean)
        .sort(function (a, b) { return born(a) - born(b); })
        .forEach(function (p) {
          var li = el("li"), a = el("a", null, p.name);
          a.href = "person.html?id=" + encodeURIComponent(p.id);
          li.appendChild(a); ul.appendChild(li);
        });
      box.appendChild(ul);
    }
    return box;
  }
  // Where a school's thinkers worked (ACTIVE_IN, in contributors.js), as "Continent|ISO3" keys of the
  // globe's country shapes on that school's continent.
  var G0 = window.GLOBE || {};
  function countriesOf(s, continent) {
    var seen = {}, act = window.ACTIVE_IN || {}, shapes = G0.countries || {};
    s.members.forEach(function (m) { (act[m] || []).forEach(function (c) {
      var part = c.split("@"); if (part[1] && part[1] !== continent) return;    // "TUR@Asia": only on that continent
      var k = continent + "|" + part[0]; if (shapes[k]) seen[k] = 1;
    }); });
    return Object.keys(seen);
  }
  function countryName(k) {
    var c = k.split("|")[1], n = (G0.names || {})[c] || c;
    return /^(United |Netherlands|Czech Republic|Philippines|Bahamas)/.test(n) ? "the " + n : n;
  }
  function list(a) { return a.length < 2 ? a.join("") : a.slice(0, -1).join(", ") + (a.length > 2 ? "," : "") + " and " + a[a.length - 1]; }
  function thinkers(c) {
    var seen = {};
    c.schools.forEach(function (s) { s.members.forEach(function (m) { seen[m] = 1; }); });
    return Object.keys(seen).length;
  }
  var byName = {};
  window.SCHOOLS.forEach(function (c) { byName[c.continent] = c; });

  // ---------- the explorer: globe, continent buttons, and the panel ----------
  var explore = el("div", "explore");
  var stage = el("div", "globe-stage");
  var canvas = el("canvas", "globe");
  canvas.setAttribute("role", "img");
  canvas.setAttribute("aria-label", "A globe of the six continents. Drag to turn it; choose a continent to see its schools.");
  var tip = el("div", "globe-tip"); tip.hidden = true; tip.setAttribute("aria-hidden", "true");
  stage.appendChild(canvas); stage.appendChild(tip);
  var picker = el("div", "continent-picker"); picker.setAttribute("role", "group"); picker.setAttribute("aria-label", "Continents");
  var left = el("div", "explore-globe"); left.appendChild(stage); left.appendChild(picker);
  var panel = el("section", "continent-panel"); panel.setAttribute("aria-live", "polite");
  explore.appendChild(left); explore.appendChild(panel);
  root.appendChild(explore);

  var buttons = {};
  window.SCHOOLS.forEach(function (c) {
    var b = el("button", "pick", c.continent); b.type = "button"; b.setAttribute("aria-pressed", "false");
    b.addEventListener("click", function () { select(selected === c.continent ? null : c.continent, true); });
    picker.appendChild(b); buttons[c.continent] = b;
  });

  function fillPanel(name) {
    panel.innerHTML = "";
    if (tint) tint([]);     // (not yet defined on the first call, before the globe is set up)
    panel.classList.toggle("is-open", !!name);
    if (!name) {
      panel.appendChild(el("p", "panel-kicker", "Explore by continent"));
      panel.appendChild(el("h2", "panel-title", "Turn the globe"));
      panel.appendChild(el("p", "panel-hint", "Drag the globe to turn it, and choose a continent to see the schools of thought that grew there and the thinkers in each. Every school is also listed below."));
      return;
    }
    var c = byName[name];
    var head = el("div", "panel-head");
    head.appendChild(el("h2", "panel-title", name));
    var close = el("button", "panel-close", "Close"); close.type = "button";
    close.addEventListener("click", function () { select(null, true); buttons[name].focus(); });
    head.appendChild(close);
    panel.appendChild(head);
    var n = c.schools.length, t = thinkers(c);
    panel.appendChild(el("p", "panel-count", n + (n === 1 ? " school, " : " schools, ") + t + (t === 1 ? " thinker" : " thinkers")));
    var box = el("div", "panel-schools");
    if (!n) box.appendChild(el("p", "school-empty", "No thinkers added yet."));
    c.schools.forEach(function (s) {
      box.appendChild(schoolBox(s, false, function (school, open, one) {
        if (open) box.querySelectorAll(".school-toggle[aria-expanded='true']").forEach(function (b) { if (!one.contains(b)) b.click(); });
        if (open) tint(countriesOf(school, name)); else if (!box.querySelector(".school-toggle[aria-expanded='true']")) tint([]);
      }, name));
    });
    panel.appendChild(box);
  }
  fillPanel(null);

  // ---------- every school, one row of continent columns ----------
  var allHead = el("h2", "all-schools-title", "Every school, by continent");
  var cols = el("div", "continent-cols");
  root.appendChild(allHead); root.appendChild(cols);
  window.SCHOOLS.forEach(function (c) {
    var col = el("article", "continent"); col.id = "continent-" + slug(c.continent);
    col.appendChild(el("h3", "continent-name", c.continent));
    if (!c.schools.length) col.appendChild(el("p", "school-empty", "No thinkers added yet."));
    c.schools.forEach(function (s) { col.appendChild(schoolBox(s, true)); });
    cols.appendChild(col);
  });

  // ---------- the globe ----------
  var d3 = window.d3, G = window.GLOBE;
  var selected = null, hovered = null;
  var draw = function () {};
  var tinted = {};          // "Continent|ISO3" -> { target 0/1, a: the current strength }
  var tint = function (keys) {
    Object.keys(tinted).forEach(function (k) { tinted[k].target = 0; });
    keys.forEach(function (k) { (tinted[k] = tinted[k] || { a: 0 }).target = 1; });
  };
  var spinTo = function () {};
  if (d3 && d3.geoOrthographic && G && canvas.getContext) {
    var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    var ctx = canvas.getContext("2d");
    var CENTRES = { "Europe": [15, 50], "North America": [-100, 45], "South America": [-62, -18],
                    "Africa": [20, 3], "Asia": [95, 32], "Oceania": [145, -25] };
    var shapes = Object.keys(G.continents).map(function (k) { return { name: k, geo: { type: "MultiPolygon", coordinates: G.continents[k] } }; });
    var antarctica = { type: "MultiPolygon", coordinates: G.antarctica };
    var borders = { type: "MultiLineString", coordinates: G.borders };
    var countryGeo = {};
    Object.keys(G.countries || {}).forEach(function (k) { countryGeo[k] = { type: "MultiPolygon", coordinates: G.countries[k] }; });
    var TINT = [122, 28, 18];   // a deeper red than the chosen continent's
    var graticule = d3.geoGraticule10();
    var sphere = { type: "Sphere" };
    var proj = d3.geoOrthographic().clipAngle(90).precision(0.4);
    var path = d3.geoPath(proj, ctx), pathString = d3.geoPath(proj);   // pathString: the same, as SVG path text for Path2D
    var rot = [-15, -18];      // start over the Atlantic, Europe and Africa in view
    var size = 0, dpr = 1;

    function resize() {
      var w = Math.min(stage.clientWidth, 560);
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      size = w;
      canvas.width = Math.round(w * dpr); canvas.height = Math.round(w * dpr);
      canvas.style.width = w + "px"; canvas.style.height = w + "px";
      proj.translate([w / 2, w / 2]).scale(w / 2 - 6);
      draw();
    }
    var PAPER = "#F6F1E7", DEEP = "#EDE3D1", INK = "#2A1E16", RULE = "#D9CBB4", LAND = "#E6D6B4", DRAPERY = "#9A4A26";
    draw = function () {
      if (!size) return;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.clearRect(0, 0, size, size);
      proj.rotate([rot[0], rot[1]]);
      var r = proj.scale(), cx = size / 2, cy = size / 2;
      // the sea: engraving paper, shaded toward the limb
      var g = ctx.createRadialGradient(cx - r * 0.35, cy - r * 0.4, r * 0.1, cx, cy, r);
      g.addColorStop(0, PAPER); g.addColorStop(0.75, DEEP); g.addColorStop(1, "#DCCDB2");
      ctx.beginPath(); path(sphere); ctx.fillStyle = g; ctx.fill();
      ctx.beginPath(); path(graticule); ctx.strokeStyle = RULE; ctx.lineWidth = 0.6; ctx.stroke();
      ctx.beginPath(); path(antarctica); ctx.fillStyle = "#EFE6D3"; ctx.fill();
      ctx.strokeStyle = "rgba(42,30,22,.35)"; ctx.lineWidth = 0.6; ctx.stroke();
      // each continent is projected once a frame, then filled and outlined from the same path
      shapes.forEach(function (s) {
        s.p2d = new Path2D(pathString(s.geo) || "");
        ctx.fillStyle = s.name === selected ? "rgba(154,74,38,.42)" : s.name === hovered ? "#D8C397" : LAND;
        ctx.fill(s.p2d);
      });
      // where the open school's thinkers worked
      Object.keys(tinted).forEach(function (k) {
        var t = tinted[k]; if (t.a < 0.01 || !countryGeo[k]) return;
        ctx.fillStyle = "rgba(" + TINT.join(",") + "," + (0.78 * t.a).toFixed(3) + ")";
        ctx.fill(new Path2D(pathString(countryGeo[k]) || ""));
      });
      ctx.beginPath(); path(borders); ctx.setLineDash([2, 2]); ctx.strokeStyle = "rgba(42,30,22,.28)"; ctx.lineWidth = 0.5; ctx.stroke(); ctx.setLineDash([]);
      shapes.forEach(function (s) {
        ctx.strokeStyle = s.name === selected ? DRAPERY : "rgba(42,30,22,.75)";
        ctx.lineWidth = s.name === selected ? 1.4 : 0.8; ctx.stroke(s.p2d);
      });
      ctx.beginPath(); path(sphere); ctx.strokeStyle = INK; ctx.lineWidth = 1.2; ctx.stroke();
    };

    function hit(evt) {
      var b = canvas.getBoundingClientRect();
      var p = proj.invert([evt.clientX - b.left, evt.clientY - b.top]);
      if (!p || d3.geoDistance(p, [-rot[0], -rot[1]]) > Math.PI / 2) return null;
      for (var i = 0; i < shapes.length; i++) if (d3.geoContains(shapes[i].geo, p)) return shapes[i].name;
      return null;
    }

    // Motion: a slow turn when nothing is chosen; dragging takes over; a chosen continent swings to the front.
    var dragging = false, moved = 0, last = null, vel = 0, idleUntil = 0, anim = null;
    var SPIN = 4;  // degrees a second
    function now() { return performance.now(); }
    var prevT = now();
    function frame(t) {
      var dt = Math.min(0.05, (t - prevT) / 1000); prevT = t;
      var fading = false;
      Object.keys(tinted).forEach(function (k) {
        var x = tinted[k], d = x.target - x.a;
        if (Math.abs(d) < 0.005) { x.a = x.target; if (!x.target) delete tinted[k]; return; }
        x.a = reduce ? x.target : x.a + d * Math.min(1, dt * 5);   // about half a second
        fading = true;
      });
      if (fading && !anim) draw();
      if (anim) {
        var k = Math.min(1, (t - anim.t0) / anim.dur), e = k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
        rot = [anim.from[0] + (anim.to[0] - anim.from[0]) * e, anim.from[1] + (anim.to[1] - anim.from[1]) * e];
        if (k >= 1) anim = null;
        draw();
      } else if (!dragging) {
        if (Math.abs(vel) > 0.5) { rot[0] += vel * dt; vel *= Math.pow(0.04, dt); draw(); }
        else if (!reduce && !selected && t > idleUntil && !document.hidden) { rot[0] += SPIN * dt; draw(); }
      }
      requestAnimationFrame(frame);
    }
    spinTo = function (name) {
      var c = CENTRES[name]; if (!c) return;
      var to = [-c[0], -c[1] * 0.6];
      var from = rot.slice();
      // take the short way round
      while (to[0] - from[0] > 180) to[0] -= 360;
      while (to[0] - from[0] < -180) to[0] += 360;
      vel = 0;
      if (reduce) { rot = to; draw(); return; }
      anim = { from: from, to: to, t0: now(), dur: 900 };
    };

    canvas.addEventListener("pointerdown", function (e) {
      dragging = true; moved = 0; last = [e.clientX, e.clientY]; vel = 0; anim = null;
      canvas.setPointerCapture(e.pointerId); canvas.classList.add("is-dragging");
    });
    canvas.addEventListener("pointermove", function (e) {
      if (dragging) {
        var dx = e.clientX - last[0], dy = e.clientY - last[1];
        moved += Math.abs(dx) + Math.abs(dy);
        var k = 180 / (Math.PI * proj.scale()) * 1.1;
        rot = [rot[0] + dx * k, Math.max(-75, Math.min(75, rot[1] - dy * k))];
        vel = dx * k * 60;
        last = [e.clientX, e.clientY]; draw();
        tip.hidden = true;
        return;
      }
      var h = hit(e);
      if (h !== hovered) { hovered = h; draw(); }
      canvas.style.cursor = h ? "pointer" : "grab";
      if (h) {
        var b = stage.getBoundingClientRect();
        tip.textContent = h; tip.hidden = false;
        tip.style.left = (e.clientX - b.left) + "px"; tip.style.top = (e.clientY - b.top) + "px";
      } else tip.hidden = true;
    });
    function end(e) {
      if (!dragging) return;
      dragging = false; canvas.classList.remove("is-dragging");
      idleUntil = now() + 4000;
      if (moved < 6) { vel = 0; var h = hit(e); select(h === selected ? null : h, false); }
    }
    canvas.addEventListener("pointerup", end);
    canvas.addEventListener("pointercancel", function () { dragging = false; canvas.classList.remove("is-dragging"); });
    canvas.addEventListener("pointerleave", function () { if (!dragging && hovered) { hovered = null; draw(); } tip.hidden = true; });

    window.addEventListener("resize", resize);
    resize();
    requestAnimationFrame(frame);
  } else {
    stage.hidden = true;     // no globe without its data: the buttons still work
  }

  function select(name, fromButton) {
    selected = name || null;
    Object.keys(buttons).forEach(function (k) { buttons[k].setAttribute("aria-pressed", String(k === selected)); });
    fillPanel(selected);
    if (selected) spinTo(selected);
    draw();
    if (selected && !fromButton && window.matchMedia("(max-width: 820px)").matches) panel.scrollIntoView({ block: "nearest", behavior: "smooth" });
  }

  // Arriving from a thinker's page at #school-id: open and mark that school, and turn the globe to its continent.
  function mark() {
    document.querySelectorAll(".school.is-target").forEach(function (n) { n.classList.remove("is-target"); });
    var t = location.hash && document.getElementById(location.hash.slice(1));
    if (!t) return;
    if (t.classList.contains("school")) {
      t.classList.add("is-target");
      var b = t.querySelector(".school-toggle"); if (b && b.getAttribute("aria-expanded") === "false") b.click();
    }
    var col = t.closest(".continent");
    if (col) {
      var name = col.querySelector(".continent-name").textContent;
      select(name, true);
      var want = t.querySelector(".school-toggle");
      panel.querySelectorAll(".school-toggle").forEach(function (b) { if (want && b.textContent === want.textContent && b.getAttribute("aria-expanded") === "false") b.click(); });
      cols.scrollTo({ left: col.offsetLeft - cols.offsetLeft, behavior: "smooth" });
    }
    t.scrollIntoView({ block: "center" });
  }
  window.addEventListener("hashchange", mark);
  if (location.hash) mark();
})();
