(function () {
  "use strict";
  // The portrait gallery, used on the home page and the Contributors page.
  var people = window.CONTRIBUTORS || [];
  var busts = document.getElementById("busts");
  if (!busts) return;
  function el(tag, cls, txt) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (txt != null) n.textContent = txt;
    return n;
  }

  people.forEach(function (p) {
    var li = el("li", "bust-item");
    var a = el("a", "bust-link");
    a.href = "person.html?id=" + encodeURIComponent(p.id);
    var frame = el("div", "frame" + (p.image ? "" : " frame-empty"));
    if (p.image) {
      var img = el("img", "portrait");
      img.src = p.image;
      img.alt = "Portrait of " + p.name;
      img.loading = "lazy";
      img.decoding = "async";
      frame.appendChild(img);
    } else {
      var initials = p.name.replace(/\b(de|du|von|van)\b/g, "").split(/[\s.]+/).filter(function (w) { return /^[A-Z]/.test(w); });
      var mono = el("span", "monogram", initials[0].charAt(0) + initials[initials.length - 1].charAt(0));
      mono.setAttribute("aria-hidden", "true");
      frame.appendChild(mono);
    }
    a.appendChild(frame);
    a.appendChild(el("span", "bust-name", p.name));
    a.appendChild(el("span", "bust-dates", window.lifeSpan(p)));
    a.appendChild(el("span", "bust-society", p.society));
    li.appendChild(a);
    busts.appendChild(li);
  });
})();
