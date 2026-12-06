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

  // Speed eases toward a target: full speed normally, a slow drift while the
  // pointer is over the band, and a stop only when Pause is pressed.
  var FULL = 38, SLOW = 5;            // pixels per second
  var EASE = 1.6;                      // how quickly speed changes (higher = faster)
  var speed = FULL, target = FULL, offset = 0, half = 0, last = null, hovering = false, paused = false;
  var band = document.querySelector(".artband");

  function measure() { half = track.scrollWidth / 2; }
  window.addEventListener("load", measure);
  window.addEventListener("resize", measure);
  Array.prototype.forEach.call(track.querySelectorAll("img"), function (img) { img.addEventListener("load", measure); });
  measure();

  function retarget() { target = paused ? 0 : (hovering ? SLOW : FULL); }
  band.addEventListener("mouseenter", function () { hovering = true; retarget(); });
  band.addEventListener("mouseleave", function () { hovering = false; retarget(); });
  band.addEventListener("focusin", function () { hovering = true; retarget(); });
  band.addEventListener("focusout", function () { hovering = false; retarget(); });

  function frame(t) {
    if (last != null) {
      var dt = Math.min((t - last) / 1000, 0.1);
      speed += (target - speed) * (1 - Math.exp(-EASE * dt));
      offset += speed * dt;
      if (half > 0 && offset >= half) offset -= half;
      track.style.transform = "translateX(" + (-offset) + "px)";
    }
    last = t;
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);

  toggle.addEventListener("click", function () {
    paused = !paused;
    retarget();
    toggle.setAttribute("aria-pressed", String(paused));
    toggle.textContent = paused ? "Play" : "Pause";
  });
})();
