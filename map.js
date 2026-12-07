(function () {
  "use strict";

  var M = window.MAP_DATA, people = window.CONTRIBUTORS || [];
  var NS = "http://www.w3.org/2000/svg";
  var svg = document.getElementById("map");
  var wrap = document.getElementById("map-wrap");
  var card = document.getElementById("card");
  var W = M.width, H = M.height;

  // Natural Earth projection, matching tools/build_map.mjs (d3.geoNaturalEarth1)
  function project(lon, lat) {
    var l = lon * Math.PI / 180, p = lat * Math.PI / 180, p2 = p * p, p4 = p2 * p2;
    var x = l * (0.8707 - 0.131979 * p2 + p4 * (-0.013791 + p4 * (0.003971 * p2 - 0.001529 * p4)));
    var y = p * (1.007226 + p2 * (0.015085 + p4 * (-0.044475 + 0.028874 * p2 - 0.005916 * p4)));
    return [M.translate[0] + x * M.scale, M.translate[1] - y * M.scale];
  }

  // "Born in", or "Grew up in" when everyone at the place is marked that way
  function placeWord(pl) {
    var label = pl.people.length && pl.people.every(function (p) { return p.placeLabel; }) ? pl.people[0].placeLabel : "Born";
    return label + " in";
  }

  function el(name, attrs, parent) {
    var n = document.createElementNS(NS, name);
    for (var k in attrs) n.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(n);
    return n;
  }
  function html(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }

  // ---------- Draw the world ----------
  svg.setAttribute("viewBox", "0 0 " + W + " " + H);
  var world = el("g", { "class": "world" }, svg);
  el("path", { d: M.graticule, "class": "graticule" }, world);
  var land = el("g", { "class": "land" }, world);
  M.countries.forEach(function (c) {
    var path = el("path", { d: c.d }, land);
    var t = el("title", {}, path); t.textContent = c.name;
  });
  var pinLayer = el("g", { "class": "pins" }, svg);

  // ---------- Places (people born in the same spot share one) ----------
  var places = [];
  people.forEach(function (p) {
    var found = null;
    places.forEach(function (pl) { if (pl.name === p.place) found = pl; });
    if (!found) { found = { name: p.place, xy: project(p.lon, p.lat), people: [] }; places.push(found); }
    found.people.push(p);
  });

  // ---------- Zoom and pan (by moving the viewBox) ----------
  var view = { k: 1, x: 0, y: 0 };
  var MAXK = 80;
  function clampView() {
    view.k = Math.max(1, Math.min(MAXK, view.k));
    var w = W / view.k, h = H / view.k;
    view.x = Math.max(0, Math.min(W - w, view.x));
    view.y = Math.max(0, Math.min(H - h, view.y));
  }
  function applyView() {
    clampView();
    svg.setAttribute("viewBox", [view.x, view.y, W / view.k, H / view.k].join(" "));
    renderPins();
  }
  function zoomAt(factor, cx, cy) {   // cx, cy in map units
    var k2 = Math.max(1, Math.min(MAXK, view.k * factor));
    view.x = cx - (cx - view.x) * view.k / k2;
    view.y = cy - (cy - view.y) * view.k / k2;
    view.k = k2;
    applyView();
  }
  function zoomTo(cx, cy, k) {
    view.k = k;
    view.x = cx - W / k / 2;
    view.y = cy - H / k / 2;
    applyView();
  }
  function toMap(clientX, clientY) {
    var r = svg.getBoundingClientRect();
    return [view.x + (clientX - r.left) / r.width * W / view.k, view.y + (clientY - r.top) / r.height * H / view.k];
  }

  svg.addEventListener("wheel", function (e) {
    e.preventDefault();
    var m = toMap(e.clientX, e.clientY);
    zoomAt(e.deltaY < 0 ? 1.25 : 0.8, m[0], m[1]);
    hideCard(true);
  }, { passive: false });

  var drag = null, moved = false;
  svg.addEventListener("pointerdown", function (e) {
    if (e.target.closest(".pin")) return;
    drag = { x: e.clientX, y: e.clientY, vx: view.x, vy: view.y };
    moved = false;
    svg.setPointerCapture(e.pointerId);
  });
  svg.addEventListener("pointermove", function (e) {
    if (!drag) return;
    var r = svg.getBoundingClientRect();
    var dx = (e.clientX - drag.x) / r.width * W / view.k, dy = (e.clientY - drag.y) / r.height * H / view.k;
    if (Math.abs(e.clientX - drag.x) + Math.abs(e.clientY - drag.y) > 3) { moved = true; hideCard(true); }
    view.x = drag.vx - dx; view.y = drag.vy - dy;
    applyView();
  });
  svg.addEventListener("pointerup", function () { drag = null; });
  svg.addEventListener("click", function (e) { if (!moved && !e.target.closest(".pin")) hideCard(true); });

  document.getElementById("zoom-in").addEventListener("click", function () { zoomAt(1.6, view.x + W / view.k / 2, view.y + H / view.k / 2); });
  document.getElementById("zoom-out").addEventListener("click", function () { zoomAt(1 / 1.6, view.x + W / view.k / 2, view.y + H / view.k / 2); });
  document.getElementById("zoom-reset").addEventListener("click", function () { hideCard(true); zoomTo(W / 2, H / 2, 1); });

  // ---------- Pins, clustered when they would overlap on screen ----------
  var PIN_GAP = 15; // screen pixels
  function clusters() {
    var r = svg.getBoundingClientRect();
    var pxPerUnit = r.width / (W / view.k);
    var list = [];
    places.slice().sort(function (a, b) { return b.people.length - a.people.length; }).forEach(function (pl) {
      var hit = null;
      list.forEach(function (c) {
        var dx = (c.xy[0] - pl.xy[0]) * pxPerUnit, dy = (c.xy[1] - pl.xy[1]) * pxPerUnit;
        if (!hit && Math.sqrt(dx * dx + dy * dy) < PIN_GAP) hit = c;
      });
      if (hit) hit.places.push(pl);
      else list.push({ xy: pl.xy, places: [pl] });
    });
    return list;
  }

  var currentPin = null;
  function renderPins() {
    var r = svg.getBoundingClientRect();
    var s = (W / view.k) / r.width; // map units per screen pixel
    pinLayer.innerHTML = "";
    clusters().forEach(function (c) {
      var count = 0, names = [];
      c.places.forEach(function (pl) { pl.people.forEach(function (p) { count++; names.push(p.name); }); });
      var g = el("g", {
        "class": "pin" + (count > 1 ? " pin-group" : ""),
        transform: "translate(" + c.xy[0] + " " + c.xy[1] + ") scale(" + s + ")",
        tabindex: "0",
        role: "button",
        "aria-label": (c.places.length > 1 ? "Several birthplaces: " : placeWord(c.places[0]) + " " + c.places[0].name + ": ") + names.join(", ")
      }, pinLayer);
      el("ellipse", { cx: 0, cy: 0, rx: 5, ry: 2, "class": "pin-shadow" }, g);
      el("path", { d: "M0 0 C-2 -7 -9 -11 -9 -18 A9 9 0 1 1 9 -18 C9 -11 2 -7 0 0 Z", "class": "pin-body" }, g);
      if (count > 1) {
        var t = el("text", { x: 0, y: -14.5, "class": "pin-count", "text-anchor": "middle" }, g);
        t.textContent = count;
      } else {
        el("circle", { cx: 0, cy: -18, r: 3.2, "class": "pin-dot" }, g);
      }
      g._cluster = c;
      g.addEventListener("mouseenter", function () { showCard(g); });
      g.addEventListener("mouseleave", function () { hideSoon(); });
      g.addEventListener("focus", function () { showCard(g); });
      g.addEventListener("blur", function (e) { if (!card.contains(e.relatedTarget)) hideSoon(); });
      g.addEventListener("click", function (e) { e.stopPropagation(); showCard(g); });
      g.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); showCard(g); var a = card.querySelector("a"); if (a) a.focus(); } });
      if (currentPin && currentPin._cluster.places[0] === c.places[0]) currentPin = g;
    });
  }

  // ---------- The hover card ----------
  var hideTimer = null;
  function hideSoon() { clearTimeout(hideTimer); hideTimer = setTimeout(function () { hideCard(); }, 260); }
  function hideCard() { clearTimeout(hideTimer); card.hidden = true; currentPin = null; }
  card.addEventListener("mouseenter", function () { clearTimeout(hideTimer); });
  card.addEventListener("mouseleave", hideSoon);
  card.addEventListener("focusout", function (e) { if (!card.contains(e.relatedTarget)) hideSoon(); });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") hideCard(); });

  function personRow(p, showPlace) {
    var a = html("a", "card-person");
    a.href = "person.html?id=" + encodeURIComponent(p.id);
    var img = html("img", "card-img"); img.src = p.image; img.alt = ""; img.loading = "lazy";
    var text = html("span", "card-text");
    text.appendChild(html("span", "card-name", p.name));
    text.appendChild(html("span", "card-meta", window.lifeSpan(p) + (showPlace ? ", " + p.place : "")));
    text.appendChild(html("span", "card-go", "View page"));
    a.appendChild(img); a.appendChild(text);
    return a;
  }

  function showCard(g) {
    clearTimeout(hideTimer);
    currentPin = g;
    var c = g._cluster;
    card.innerHTML = "";
    var multiPlace = c.places.length > 1;
    card.appendChild(html("p", "card-place", multiPlace ? c.places.length + " birthplaces close together" : placeWord(c.places[0]) + " " + c.places[0].name));
    var list = html("div", "card-list");
    c.places.forEach(function (pl) { pl.people.forEach(function (p) { list.appendChild(personRow(p, multiPlace)); }); });
    card.appendChild(list);
    if (multiPlace) {
      var b = html("button", "card-zoom", "Zoom in to separate them");
      b.type = "button";
      b.addEventListener("click", function () {
        var xs = c.places.map(function (pl) { return pl.xy[0]; }), ys = c.places.map(function (pl) { return pl.xy[1]; });
        var cx = (Math.min.apply(null, xs) + Math.max.apply(null, xs)) / 2, cy = (Math.min.apply(null, ys) + Math.max.apply(null, ys)) / 2;
        var span = Math.max(Math.max.apply(null, xs) - Math.min.apply(null, xs), (Math.max.apply(null, ys) - Math.min.apply(null, ys)) * 2, 1);
        hideCard();
        zoomTo(cx, cy, Math.min(MAXK, Math.max(view.k * 1.8, W / (span * 4))));
      });
      card.appendChild(b);
    }
    card.hidden = false;
    // on small screens the card sits under the map as a panel
    var wr = wrap.getBoundingClientRect(), pr = g.getBoundingClientRect();
    if (wr.width < 560) {
      card.classList.add("card-sheet");
      card.style.left = ""; card.style.top = "";
      return;
    }
    card.classList.remove("card-sheet");
    // position next to the pin without covering it: above, else below, else beside
    var cw = card.offsetWidth, ch = card.offsetHeight, gap = 12, x, y;
    var above = pr.top - wr.top, below = wr.bottom - pr.bottom, right = wr.right - pr.right, left = pr.left - wr.left;
    if (above >= ch + gap + 8 || below >= ch + gap + 8) {
      x = pr.left - wr.left + pr.width / 2 - cw / 2;
      y = above >= ch + gap + 8 ? pr.top - wr.top - ch - gap : pr.bottom - wr.top + gap;
      x = Math.max(8, Math.min(wr.width - cw - 8, x));
    } else {
      x = right >= cw + gap + 8 ? pr.right - wr.left + gap : pr.left - wr.left - cw - gap;
      y = pr.top - wr.top + pr.height / 2 - ch / 2;
      y = Math.max(8, Math.min(wr.height - ch - 8, y));
    }
    card.style.left = x + "px";
    card.style.top = y + "px";
  }

  // ---------- List of birthplaces under the map ----------
  var listEl = document.getElementById("place-list");
  places.slice().sort(function (a, b) { return a.name.localeCompare(b.name); }).forEach(function (pl) {
    var li = html("li");
    var btn = html("button", "place-btn", pl.name);
    btn.type = "button";
    btn.addEventListener("click", function () { focusPlace(pl); wrap.scrollIntoView({ behavior: "smooth", block: "center" }); });
    li.appendChild(btn);
    var names = html("span", "place-people");
    pl.people.forEach(function (p, i) {
      if (i) names.appendChild(document.createTextNode(", "));
      var a = html("a", null, p.name); a.href = "person.html?id=" + p.id; names.appendChild(a);
    });
    li.appendChild(names);
    listEl.appendChild(li);
  });

  function focusPlace(pl) {
    // zoom in until this birthplace has a pin of its own (or as far as the map goes)
    var levels = [10, 20, 40, MAXK], pin = null;
    for (var l = 0; l < levels.length; l++) {
      zoomTo(pl.xy[0], pl.xy[1], levels[l]);
      pin = null;
      var pins = pinLayer.querySelectorAll(".pin");
      for (var i = 0; i < pins.length; i++) if (pins[i]._cluster.places.indexOf(pl) >= 0) pin = pins[i];
      if (pin && pin._cluster.places.length === 1) break;
    }
    if (pin) showCard(pin);
  }

  // Open framed on the pins (all in North America and Europe), with a little room around them
  function fitPins() {
    var xs = places.map(function (pl) { return pl.xy[0]; }), ys = places.map(function (pl) { return pl.xy[1]; });
    var x0 = Math.min.apply(null, xs), x1 = Math.max.apply(null, xs), y0 = Math.min.apply(null, ys), y1 = Math.max.apply(null, ys);
    var padX = (x1 - x0) * .07 + 24, padTop = (y1 - y0) * .18 + 16, padBottom = (y1 - y0) * .22 + 12;
    var k = Math.min(W / (x1 - x0 + 2 * padX), H / (y1 - y0 + padTop + padBottom));
    zoomTo((x0 + x1) / 2, (y0 - padTop + y1 + padBottom) / 2, k);
  }
  document.getElementById("zoom-reset").textContent = "Whole world";
  var fitBtn = document.createElement("button");
  fitBtn.type = "button"; fitBtn.textContent = "All pins";
  fitBtn.addEventListener("click", function () { hideCard(); fitPins(); });
  document.querySelector(".map-zoom").appendChild(fitBtn);

  window.addEventListener("resize", function () { hideCard(); renderPins(); });
  fitPins();

  // map.html#burke opens that person's pin
  function openFromHash() {
    var id = window.location.hash.slice(1);
    if (!id) return;
    places.forEach(function (pl) { pl.people.forEach(function (p) { if (p.id === id) focusPlace(pl); }); });
  }
  window.addEventListener("hashchange", openFromHash);
  openFromHash();
})();
