(function () {
  "use strict";

  var entries = window.ENTRIES || [];
  var people = window.CONTRIBUTORS || [];


  function el(tag, cls, txt) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (txt != null) n.textContent = txt;
    return n;
  }

  // Summary sentence
  var years = entries.map(function (e) { return e.year; });
  var authors = {};
  entries.forEach(function (e) { authors[e.author] = true; });
  var first = Math.min.apply(null, years), last = Math.max.apply(null, years);
  document.getElementById("collection-summary").textContent =
    entries.length + " books, essays, speeches, and talks by " + Object.keys(authors).length +
    " writers and speakers, from " + window.yearLabel(first) + " to " + window.yearLabel(last) + ", set in the order they appeared.";

  // Counts on the doors to the other pages
  var schools = window.SCHOOLS || [], nSchools = 0, conts = 0;
  schools.forEach(function (c) { if (c.schools.length) conts++; nSchools += c.schools.length; });
  var places = {};
  people.forEach(function (p) { places[p.place] = true; });
  document.getElementById("door-people").textContent = people.length + " contributors";
  var works = window.ENTRIES || [];
  var dw = document.getElementById("door-works");
  if (dw) dw.textContent = works.length + " works, " + works.filter(function (e) { return e.onsite; }).length + " in full here";
  document.getElementById("door-schools").textContent = nSchools + " schools on " + conts + " continents";
  document.getElementById("door-places").textContent = Object.keys(places).length + " birthplaces";

  // Behind the doors: the paintings, faded, one dissolving into the next
  var works = (window.ARTWORKS || []).slice(), slides = document.querySelectorAll(".hall-slide");
  var credit = document.getElementById("hall-credit");
  var still = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (works.length && slides.length === 2) {
    for (var i = works.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), t = works[i]; works[i] = works[j]; works[j] = t; }
    var at = 0, front = 0;
    var show = function () {
      var w = works[at % works.length], s = slides[front];
      s.style.backgroundImage = "url('images/art/" + w.file + "')";
      slides[1 - front].classList.remove("is-on"); s.classList.add("is-on");
      credit.textContent = "";
      var it = el("i", null, w.title); credit.appendChild(it);
      credit.appendChild(document.createTextNode(", " + w.artist + (w.date ? ", " + w.date : "")));
      new Image().src = "images/art/" + works[(at + 1) % works.length].file;   // ready for the next turn
      at++; front = 1 - front;
    };
    show();
    if (!still) setInterval(show, 9000);
  }
})();
