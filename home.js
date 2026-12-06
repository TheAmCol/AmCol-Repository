(function () {
  "use strict";

  var entries = window.ENTRIES || [];
  var people = window.CONTRIBUTORS || [];

  // Starting path: matched by the start of each title in entries.js.
  var PATH = [
    { title: "The Federalist Papers No. 51", why: "Madison on why ambition must be made to counteract ambition." },
    { title: "Reflections on the Revolution in France", why: "Burke's case for inherited institutions against abstract schemes." },
    { title: "Democracy in America", why: "Tocqueville on the habits and associations that keep a free people free." },
    { title: "The Conservative Mind", why: "Kirk traces a conservative lineage from Burke onward; the book helped name the postwar movement." },
    { title: "On Being Conservative", why: "Oakeshott on conservatism as a disposition rather than a doctrine." }
  ];

  var ERAS = [
    { name: "The founding and its critics", from: 1700, to: 1899 },
    { name: "Progressives, poets and agrarians", from: 1900, to: 1945 },
    { name: "The postwar revival", from: 1946, to: 1969 },
    { name: "Fusion and its quarrels", from: 1970, to: 1999 },
    { name: "Remembering and reckoning", from: 2000, to: 2100 }
  ];

  function el(tag, cls, txt) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (txt != null) n.textContent = txt;
    return n;
  }
  function find(prefix) {
    for (var i = 0; i < entries.length; i++) if (entries[i].title.indexOf(prefix) === 0) return entries[i];
    return null;
  }

  // Summary sentence
  var years = entries.map(function (e) { return e.year; });
  var authors = {};
  entries.forEach(function (e) { authors[e.author] = true; });
  var first = Math.min.apply(null, years), last = Math.max.apply(null, years);
  document.getElementById("collection-summary").textContent =
    entries.length + " books, essays, speeches and talks by " + Object.keys(authors).length +
    " writers and speakers, from " + first + " to " + last + ", set in the order they appeared.";
  document.getElementById("count-inline").textContent = entries.length;

  // Sample titles on the section card
  var sample = document.getElementById("sample");
  ["Reflections on the Revolution in France", "A Time for Choosing", "The Conscience of a Conservative", "Why Conservatism Failed"]
    .map(find).filter(Boolean).forEach(function (e) {
      var li = el("li");
      var t = el(e.book ? "i" : "span", null, e.title);
      li.appendChild(t);
      li.appendChild(document.createTextNode(", " + e.author.replace(/ \(.*\)$/, "") + ", " + e.year));
      sample.appendChild(li);
    });

  // Where to begin
  var path = document.getElementById("path");
  PATH.forEach(function (p) {
    var e = find(p.title);
    if (!e) return;
    var li = el("li");
    var a = el("a", "path-title" + (e.book ? " book" : ""), e.title.replace(/^The Federalist Papers No\. 51:.*/, "The Federalist No. 51"));
    a.href = e.url; a.target = "_blank"; a.rel = "noopener";
    li.appendChild(a);
    li.appendChild(el("span", "path-by", e.author + ", " + e.year));
    li.appendChild(el("span", "path-why", p.why));
    path.appendChild(li);
  });

  // Eras
  var eraList = document.getElementById("eras");
  ERAS.forEach(function (era) {
    var inEra = entries.filter(function (e) { return e.year >= era.from && e.year <= era.to; })
      .sort(function (a, b) { return a.year - b.year; });
    if (!inEra.length) return;
    var li = el("li");
    var a = el("a", "era");
    a.href = "reading.html#y" + inEra[0].year;
    var span = inEra[0].year === inEra[inEra.length - 1].year ? String(inEra[0].year) : inEra[0].year + "–" + inEra[inEra.length - 1].year;
    a.appendChild(el("span", "era-years", span));
    a.appendChild(el("span", "era-name", era.name));
    a.appendChild(el("span", "era-count", inEra.length + (inEra.length === 1 ? " reading" : " readings")));
    li.appendChild(a);
    eraList.appendChild(li);
  });

  // Busts
  function variant(born) { return born < 1790 ? "bust-wig" : born < 1880 ? "bust-stock" : "bust-suit"; }
  var NS = "http://www.w3.org/2000/svg";
  var busts = document.getElementById("busts");
  people.forEach(function (p) {
    var li = el("li", "bust-item");
    var a = el("a", "bust-link");
    var term = p.search || p.name.split(" ").slice(-1)[0];
    a.href = "reading.html?q=" + encodeURIComponent(term);
    var niche = el("div", "niche");
    if (p.image) {
      var img = el("img", "portrait");
      img.src = p.image; img.alt = "Portrait of " + p.name; img.loading = "lazy";
      niche.appendChild(img);
    } else {
      var svg = document.createElementNS(NS, "svg");
      svg.setAttribute("viewBox", "0 0 200 260");
      svg.setAttribute("class", "bust");
      svg.setAttribute("aria-hidden", "true");
      var use = document.createElementNS(NS, "use");
      use.setAttribute("href", "#" + variant(p.born));
      svg.appendChild(use);
      niche.appendChild(svg);
    }
    a.appendChild(niche);
    a.appendChild(el("span", "bust-name", p.name));
    a.appendChild(el("span", "bust-dates", p.born + (p.died ? "–" + p.died : "–")));
    a.appendChild(el("span", "bust-society", p.society));
    li.appendChild(a);
    busts.appendChild(li);

    // A portrait given for Burke also replaces the header bust.
    if (p.image && p.name === "Edmund Burke") {
      var hero = document.querySelector("#burke .niche");
      hero.innerHTML = "";
      var big = el("img", "portrait");
      big.src = p.image; big.alt = "Portrait of Edmund Burke";
      hero.appendChild(big);
    }
  });
})();
