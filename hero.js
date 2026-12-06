(function () {
  "use strict";
  // The large portrait at the top of the home page. It always opens on Burke,
  // then crossfades through the other contributors in a random order,
  // holding each one for three seconds.
  var HOLD = 3000, FADE = 1200;
  var people = (window.CONTRIBUTORS || []).filter(function (p) { return p.image; });
  var fig = document.getElementById("burke");
  if (!fig || people.length < 2) return;
  if (window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

  var frame = fig.querySelector(".frame");
  var cap = fig.querySelector("figcaption");
  var nameEl = cap.querySelector(".frame-name"), datesEl = cap.querySelector(".frame-dates");
  var current = frame.querySelector("img");
  current.classList.add("hero-img");

  // Burke first, everyone else shuffled; reshuffle after each full pass.
  var burke = people.filter(function (p) { return p.id === "burke"; })[0] || people[0];
  var rest = people.filter(function (p) { return p !== burke; });
  function shuffle(a) { for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)); var t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
  var queue = shuffle(rest.slice()).concat([burke]), qi = 0;

  // Make the caption a link to whoever is shown.
  var link = document.createElement("a");
  link.className = "hero-link";
  link.href = "person.html?id=" + burke.id;
  cap.parentNode.insertBefore(link, cap);
  link.appendChild(frame);
  link.appendChild(cap);

  function preload(p) { var i = new Image(); i.src = p.image; return i; }
  var next = queue[0]; preload(next);

  function step() {
    var p = queue[qi];
    var img = document.createElement("img");
    img.className = "portrait hero-img hero-in";
    img.alt = "Portrait of " + p.name;
    img.src = p.image;
    var go = function () {
      frame.appendChild(img);
      cap.classList.add("hero-fade");
      img.getBoundingClientRect();           // start the fade from transparent
      img.classList.remove("hero-in");
      current.classList.add("hero-out");
      setTimeout(function () {
        nameEl.textContent = p.name;
        datesEl.textContent = window.lifeSpan ? window.lifeSpan(p) : "";
        link.href = "person.html?id=" + p.id;
        cap.classList.remove("hero-fade");
      }, FADE / 2);
      setTimeout(function () { if (current.parentNode) current.parentNode.removeChild(current); current = img; }, FADE + 50);
      qi++;
      if (qi >= queue.length) { queue = shuffle(rest.slice()).concat([burke]); qi = 0; }
      preload(queue[qi]);
      timer = setTimeout(step, HOLD + FADE);
    };
    if (img.complete) go(); else { img.onload = go; img.onerror = function () { qi++; timer = setTimeout(step, 100); }; }
  }

  var timer = setTimeout(step, HOLD);
  // Don't cycle while the tab is hidden.
  document.addEventListener("visibilitychange", function () {
    clearTimeout(timer);
    if (!document.hidden) timer = setTimeout(step, HOLD);
  });
})();
