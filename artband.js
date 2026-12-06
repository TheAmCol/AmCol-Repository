(function () {
  "use strict";
  // The scrolling band of paintings on the Reading list page.
  var works = (window.ARTWORKS || []).slice().sort(function (a, b) { return a.year - b.year; });
  var track = document.getElementById("artband-track");
  var toggle = document.getElementById("artband-toggle");
  if (!track || !works.length) return;
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function item(w, copy) {
    var fig = document.createElement("figure");
    fig.className = "art";
    var img = document.createElement("img");
    img.src = "images/art/" + w.file;
    img.alt = copy ? "" : w.title + " by " + w.artist;
    img.loading = "lazy";
    img.decoding = "async";
    fig.appendChild(img);
    var cap = document.createElement("figcaption");
    var t = document.createElement("i"); t.textContent = w.title;
    cap.appendChild(t);
    cap.appendChild(document.createTextNode(w.artist + (w.date ? ", " + w.date : "")));
    fig.appendChild(cap);
    if (copy) fig.setAttribute("aria-hidden", "true");
    return fig;
  }

  works.forEach(function (w) { track.appendChild(item(w, false)); });

  if (reduce) {
    // No motion: the band simply scrolls sideways by hand.
    document.querySelector(".artband").classList.add("artband-static");
    toggle.hidden = true;
    return;
  }

  // A second copy follows the first so the loop is seamless.
  works.forEach(function (w) { track.appendChild(item(w, true)); });

  var SPEED = 38; // pixels per second
  function setDuration() {
    var half = track.scrollWidth / 2;
    track.style.setProperty("--artband-shift", -half + "px");
    track.style.animationDuration = Math.round(half / SPEED) + "s";
  }
  window.addEventListener("load", setDuration);
  window.addEventListener("resize", setDuration);
  Array.prototype.forEach.call(track.querySelectorAll("img"), function (img) { img.addEventListener("load", setDuration); });
  setDuration();
  track.classList.add("is-moving");

  toggle.addEventListener("click", function () {
    var paused = track.classList.toggle("is-paused");
    toggle.setAttribute("aria-pressed", String(paused));
    toggle.textContent = paused ? "Play" : "Pause";
  });
})();
