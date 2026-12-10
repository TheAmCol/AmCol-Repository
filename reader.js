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
  // "20 books, 499 chapters" or, for a work in sections, "13 sections, 57 notes"
  // a part marked notBook (the Republic's Scipio's Dream and its stray fragments) adds chapters but not a book
  function divisions(t) {
    if (t.divisions) return t.divisions;          // a text that says how to count itself (an anthology of selections)
    var main = t.parts.filter(function (p) { return !p.kind; });
    var notes = t.parts.filter(function (p) { return p.kind === "notes"; })[0];
    var sectioned = main.every(function (p) { return p.chapters.length === 1 && !p.chapters[0].label; });
    if (sectioned && main.length === 1) return main[0].chapters[0].paras.length + " paragraphs";   // a single essay
    var s = sectioned ? main.length + " sections"
      : (function (b) { return b > 1 ? b + " books, " : ""; })(main.filter(function (p) { return !p.notBook; }).length) + main.reduce(function (n, p) { return n + p.chapters.length; }, 0) + " chapters";
    if (notes) s += ", " + notes.chapters.length + (notes.chapters.length === 1 ? " note" : " notes");
    return s;
  }
  function header(t, nWords, nChapters) {
    if (t.cover) {
      $("r-cover-img").src = t.cover + "?v=" + (window.ASSET_VERSION || "");
      $("r-cover-img").alt = "Cover of " + t.title;
      $("r-cover").hidden = false; $("r-head").classList.add("has-cover");
    }
    // The breadcrumb leads back to the author's page when the author is a contributor.
    var who = (window.CONTRIBUTORS || []).filter(function (c) { var a = t.author || ""; return c.name === a || c.name.slice(-a.length - 1) === " " + a || a.slice(-c.name.length - 1) === " " + c.name; })[0];
    if (who) { $("r-crumb").href = "person.html?id=" + who.id; $("r-crumb").textContent = who.name; }
    if (t.subtitle) { var st = el("p", "book-subtitle", t.subtitle.charAt(0).toUpperCase() + t.subtitle.slice(1)); $("r-title").after(st); }
    var n = "", rights = t.rights != null ? t.rights : "Public domain.";   // rights: for a text still in copyright, its terms of use ("" for none said)
    if (t.translator) n = "Translated" + (t.language ? " from the " + t.language : "") + " by " + t.translator + (t.edition ? ", " + t.edition : "") + ". " + rights;
    else if (t.edition) n = t.edition + ". " + rights;
    n = n.trim();
    if (t.headnote) n += " " + t.headnote;
    if (n) {
      n.split(/\*([^*]+)\*/).forEach(function (bit, k) { $("r-note").appendChild(k % 2 ? el("i", null, bit) : document.createTextNode(bit)); });
      $("r-note").hidden = false;
    }
    var facts = [
      nWords.toLocaleString("en-US") + " words",
      divisions(t),
      "About " + hm(nWords / READ_WPM) + " reading",
      "About " + hm(nWords / LISTEN_WPM) + " listening"
    ];
    if (t.language) facts.push((t.translator ? "Original language: " : "Language: ") + t.language);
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
    var srcName = t.sourceName || (/gutenberg\.org/.test(t.source || "") ? "Project Gutenberg" : "");
    if (t.source && srcName) btn("Source: " + srcName, "", t.source, { rel: "noopener", target: "_blank", title: "The source of this text" });
  }

  function render(t) {
    document.title = t.title + ": The American Collar Conservative Compendium";
    $("r-title").textContent = t.title;
    var by = $("r-by");
    var person = (window.CONTRIBUTORS || []).filter(function (p) {   // "Marcus Tullius Cicero" is the contributor "Cicero"
      var a = t.author || ""; return p.name === a || a.slice(-p.name.length - 1) === " " + p.name; })[0];
    if (person) { var a = el("a", null, t.author); a.href = "person.html?id=" + person.id; by.appendChild(a); }
    else by.appendChild(document.createTextNode(t.author));
    if (t.written) by.appendChild(document.createTextNode(" · " + t.written));

    var toc = el("ol"), text = $("text");
    var words = [], chapters = [];   // for the read-aloud player
    var italic = false, cited = {};
    // Adds the words of a line to a block: each word is a span the player can bold.
    // _underscores_ mark italics; [12] marks a note, shown as a raised link to it.
    function addWords(block, line, skipNoteNumber) {
      line.split(/\s+/).forEach(function (raw, k) {
        if (!raw) return;
        var notes = [];
        var w = raw.replace(/\[(\d+)\]/g, function (m, n) { notes.push(n); return ""; });
        var opens = /^[("'“‘\[]*_/.test(w), atStart = italic;
        (w.match(/_/g) || []).forEach(function () { italic = !italic; });
        w = w.replace(/_/g, "");
        if (block.childNodes.length) block.appendChild(document.createTextNode(" "));
        if (w) {
          var sp = el("span", "w" + (atStart || opens ? " it" : ""), w); sp.dataset.i = words.length;
          words.push({ text: w, el: sp, para: block });
          block.appendChild(sp);
        }
        notes.forEach(function (n) {
          var sup = el("sup", "reader-fn"), a = el("a", null, n);
          a.href = "#note-" + n; a.setAttribute("aria-label", "Note " + n);
          if (!cited[n]) { sup.id = "ref-" + n; cited[n] = true; }
          sup.appendChild(a); block.appendChild(sup);
        });
      });
    }
    function prose(p) { italic = false; var para = el("p"); addWords(para, p); return para; }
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
        if (ch.title) c.appendChild(el("h3", null, ch.title));          // a heading shown as it stands (an introduction's sections)
        else if (ch.label) c.appendChild(el("h3", null, "Chapter " + ch.label));
        if (ch.note) {
          // a note: its number links back to where it is cited
          c.id = "note-" + ch.note; c.classList.add("reader-note");
          var back = el("a", "reader-note-num", ch.note + "."); back.href = "#ref-" + ch.note;
          back.title = "Back to the text"; c.appendChild(back);
        }
        chapters.push({ start: words.length, part: i, heading: part.heading, sub: ch.note ? "Note " + ch.note : part.sub, label: ch.label, title: ch.title, id: c.id });
        ch.paras.forEach(function (p, k) {
          if (typeof p === "string") c.appendChild(prose(p, "p", k === 0 && ch.note));
          else if (p.type === "verse") {
            var v = el("p", "reader-verse");
            p.lines.forEach(function (line, n) { if (n) v.appendChild(el("br")); addWords(v, line); });
            c.appendChild(v);
          } else if (p.type === "table") {
            // kept exactly as printed; not read aloud
            var pre = el("pre", "reader-table", p.text); pre.setAttribute("aria-label", "Table"); c.appendChild(pre);
          } else if (p.type === "figure") {
            // a drawing from the book, cut from the scan; not read aloud
            var fig = el("figure", "reader-figure"), img = document.createElement("img");
            img.src = p.src; img.alt = p.alt || ""; img.loading = "lazy"; fig.appendChild(img); c.appendChild(fig);
          }
        });
        sec.appendChild(c);
      });
      text.appendChild(sec);
    });
    header(t, words.length, chapters.length);
    // A recording of the work (a speech, say), set above the text: a YouTube player, privacy-enhanced mode.
    if (t.video && t.video.youtube) {
      var fig = el("figure", "reader-video"), frame = el("div", "reader-video-frame"), f = document.createElement("iframe");
      f.src = "https://www.youtube-nocookie.com/embed/" + encodeURIComponent(t.video.youtube) + "?rel=0";
      f.title = t.video.title || ("Video: " + t.title);
      f.allow = "accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share";
      f.allowFullscreen = true; f.loading = "lazy"; f.referrerPolicy = "strict-origin-when-cross-origin";
      frame.appendChild(f); fig.appendChild(frame);
      if (t.video.credit) fig.appendChild(el("figcaption", null, t.video.credit));
      $("text").parentNode.insertBefore(fig, $("text"));
    }
    if (t.parts.length < 2) $("r-toc").hidden = true;   // a single essay needs no contents
    $("r-toc").appendChild(el("h2", null, "Contents"));
    $("r-toc").appendChild(toc);
    if (t.source) {
      $("r-source").appendChild(document.createTextNode(t.rights === "" ? "Text" : t.rights ? "Text: " + (t.rightsShort || "used under its author's terms") : t.translator ? "Text: public-domain translation" : "Text: public domain"));
      var src = el("a", null, "original source");
      src.href = t.source; src.rel = "noopener";
      $("r-source").appendChild(document.createTextNode(t.rights === "" ? " from the " : ", from the ")); $("r-source").appendChild(src); $("r-source").appendChild(document.createTextNode("."));
    }
    if (window.ReaderPlayer) window.ReaderPlayer.init({ id: id, title: t.title, words: words, chapters: chapters });
    if (location.hash) { var target = document.getElementById(location.hash.slice(1)); if (target) target.scrollIntoView(); }
  }
})();
