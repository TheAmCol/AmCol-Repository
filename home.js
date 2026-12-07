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
    entries.length + " books, essays, speeches and talks by " + Object.keys(authors).length +
    " writers and speakers, from " + window.yearLabel(first) + " to " + window.yearLabel(last) + ", set in the order they appeared.";

  // Counts on the doors to the other pages
  var schools = window.SCHOOLS || [], nSchools = 0, conts = 0;
  schools.forEach(function (c) { if (c.schools.length) conts++; nSchools += c.schools.length; });
  var places = {};
  people.forEach(function (p) { places[p.place] = true; });
  document.getElementById("door-people").textContent = people.length + " contributors";
  document.getElementById("door-schools").textContent = nSchools + " schools on " + conts + " continents";
  document.getElementById("door-places").textContent = Object.keys(places).length + " birthplaces";
})();
