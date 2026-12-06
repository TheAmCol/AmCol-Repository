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

  // The header above the contents: cover, facts about the text, and ways to read or keep it.
  var READ_WPM = 238, LISTEN_WPM = 156;   // average silent reading; the read-aloud voice at 1x
  function hm(min) { min = Math.round(min); var h = Math.floor(min / 60), m = min % 60; return (h ? h + " h " : "") + (m || !h ? m + " min" : "").trim(); }
  function header(t, nWords, nChapters) {
    if (t.cover) {
      $("r-cover-img").src = t.cover + "?v=" + (window.ASSET_VERSION || "");
      $("r-cover-img").alt = "Cover of " + t.title;
      $("r-cover").hidden = false; $("r-head").classList.add("has-cover");
    }
    if (t.translator) {
      var n = "Translated" + (t.language ? " from the " + t.language : "") + " by " + t.translator + (t.edition ? ", " + t.edition : "") + ". Public domain.";
      n.split(/\*([^*]+)\*/).forEach(function (bit, k) { $("r-note").appendChild(k % 2 ? el("i", null, bit) : document.createTextNode(bit)); });
      $("r-note").hidden = false;
    }
    var facts = [
      nWords.toLocaleString("en-US") + " words",
      (t.parts.length > 1 ? t.parts.length + " books, " : "") + nChapters + " chapters",
      "About " + hm(nWords / READ_WPM) + " reading",
      "About " + hm(nWords / LISTEN_WPM) + " listening"
    ];
    if (t.language) facts.push("Original language: " + t.language);
    facts.forEach(function (f) { $("r-facts").appendChild(el("li", null, f)); });

    var acts = $("r-actions");
    function btn(label, cls, href, extra) {
      var a = el("a", "book-btn" + (cls ? " " + cls : ""), label); a.href = href;
      for (var k in extra || {}) a.setAttribute(k, extra[k]);
      acts.appendChild(a); return a;
    }
    btn("Start reading", "is-primary", "#text").addEventListener("click", function (e) {
      e.preventDefault(); $("text").scrollIntoView({ behavior: "smooth" }); $("text").focus({ preventScroll: true });
    });
    var listen = el("button", "book-btn", "Listen"); listen.type = "button";
    listen.insertBefore(el("span", "book-btn-icon", "▶"), listen.firstChild);
    listen.addEventListener("click", function () { if (window.ReaderPlayer) window.ReaderPlayer.listen(); });
    acts.appendChild(listen);
    if (t.downloads) {
      btn("PDF", "", "downloads/" + id + ".pdf", { download: "", title: "Download as a PDF book" });
      btn("EPUB", "", "downloads/" + id + ".epub", { download: "", title: "Download for e-readers (Kindle, Apple Books, Kobo)" });
      btn("Text file", "", "downloads/" + id + ".txt", { download: "", title: "Download as plain text" });
    }
    if (t.source && /gutenberg\.org/.test(t.source)) btn("Source: Project Gutenberg", "", t.source, { rel: "noopener", target: "_blank", title: "The source of this text" });
  }

  function render(t) {
    document.title = t.title + ": The American Collar Conservative Compendium";
    $("r-title").textContent = t.title;
    var by = $("r-by");
    var person = (window.CONTRIBUTORS || []).filter(function (p) { return p.name === t.author; })[0];
    if (person) { var a = el("a", null, t.author); a.href = "person.html?id=" + person.id; by.appendChild(a); }
    else by.appendChild(document.createTextNode(t.author));
    if (t.written) by.appendChild(document.createTextNode(" · " + t.written));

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
    header(t, words.length, chapters.length);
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
