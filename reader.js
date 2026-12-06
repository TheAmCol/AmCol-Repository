(function () {
  "use strict";
  // Shows a full text from texts/<id>.js, e.g. reader.html?text=analects
  var id = new URLSearchParams(location.search).get("text") || "";
  var $ = function (x) { return document.getElementById(x); };
  if (!/^[a-z0-9-]+$/.test(id)) return missing();
  var s = document.createElement("script");
  s.src = "texts/" + id + ".js?v=" + (window.ASSET_VERSION || "");
  s.onload = function () { window.TEXT ? render(window.TEXT) : missing(); };
  s.onerror = missing;
  document.body.appendChild(s);

  function missing() { $("r-missing").hidden = false; $("r-toc").hidden = true; }
  function el(tag, cls, txt) { var n = document.createElement(tag); if (cls) n.className = cls; if (txt != null) n.textContent = txt; return n; }

  function render(t) {
    document.title = t.title + ": The American Collar Conservative Compendium";
    $("r-title").textContent = t.title;
    var by = $("r-by");
    var person = (window.CONTRIBUTORS || []).filter(function (p) { return p.name === t.author; })[0];
    if (person) { var a = el("a", null, t.author); a.href = "person.html?id=" + person.id; by.appendChild(a); }
    else by.appendChild(document.createTextNode(t.author));
    if (t.translator) by.appendChild(document.createTextNode(", translated by " + t.translator));

    var toc = el("ol"), text = $("text");
    var words = [], chapters = [];   // for the read-aloud player
    t.parts.forEach(function (part, i) {
      var anchor = "part-" + (i + 1);
      var li = el("li"), a = el("a", null, part.heading + (part.sub ? ": " + part.sub : ""));
      a.href = "#" + anchor; li.appendChild(a); toc.appendChild(li);

      var sec = el("section", "reader-part"); sec.id = anchor;
      var h = el("h2"); h.appendChild(el("span", "reader-num", part.heading));
      if (part.sub) h.appendChild(el("span", "reader-sub", part.sub));
      sec.appendChild(h);
      part.chapters.forEach(function (ch, j) {
        var c = el("div", "reader-chapter"); c.id = anchor + "-" + (j + 1);
        if (ch.label) c.appendChild(el("h3", null, "Chapter " + ch.label));
        chapters.push({ start: words.length, part: i, heading: part.heading, sub: part.sub, label: ch.label, id: c.id });
        ch.paras.forEach(function (p) {
          var para = el("p");
          p.split(/\s+/).forEach(function (w, k) {
            if (!w) return;
            if (k) para.appendChild(document.createTextNode(" "));
            var sp = el("span", "w", w); sp.dataset.i = words.length;
            words.push({ text: w, el: sp, para: para });
            para.appendChild(sp);
          });
          c.appendChild(para);
        });
        sec.appendChild(c);
      });
      text.appendChild(sec);
    });
    $("r-toc").appendChild(el("h2", null, "Contents"));
    $("r-toc").appendChild(toc);
    if (t.source) {
      $("r-source").appendChild(document.createTextNode("Text: public-domain translation"));
      var src = el("a", null, "original source");
      src.href = t.source; src.rel = "noopener";
      $("r-source").appendChild(document.createTextNode(", from the ")); $("r-source").appendChild(src); $("r-source").appendChild(document.createTextNode("."));
    }
    if (window.ReaderPlayer) window.ReaderPlayer.init({ id: id, title: t.title, words: words, chapters: chapters });
    if (location.hash) { var target = document.getElementById(location.hash.slice(1)); if (target) target.scrollIntoView(); }
  }
})();
