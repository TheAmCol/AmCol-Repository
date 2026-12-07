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

})();
