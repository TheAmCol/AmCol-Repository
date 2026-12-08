/*
  READ-ALOUD PLAYER for full texts (reader.html)
  ----------------------------------------------
  Two voices:
  - The browser's built-in voices (Web Speech). Instant, free, nothing to download.
    The bold word follows the voice exactly where the browser reports word positions.
  - A natural AI voice (Kokoro-82M from Hugging Face), downloaded once to the visitor's
    device and run there. It does not report word positions, so the bold word is timed
    by estimate.
*/
(function () {
  "use strict";

  var SPEEDS = [0.75, 1, 1.25, 1.5, 1.75, 2];
  var WPS = 2.6;                 // words per second at 1x, for time estimates
  var CPS = 15;                  // characters per second at 1x, for estimated highlighting
  var MAX_UNIT = 32;             // longest stretch of words spoken at once
  var KOKORO_URL = "https://cdn.jsdelivr.net/npm/kokoro-js@1.2.0/dist/kokoro.web.js";
  var KOKORO_MODEL = "onnx-community/Kokoro-82M-v1.0-ONNX";
  var AI_VOICES = [
    { id: "af_heart", name: "Heart (American)" },
    { id: "am_michael", name: "Michael (American)" },
    { id: "bm_george", name: "George (British)" },
    { id: "bf_emma", name: "Emma (British)" }
  ];

  var W, CH, SYS_UNITS, AI_UNITS, prefix, textId;
  var pos = 0, playing = false, rate = 1, engine = null, current = null;
  var ui = {}, lastUserScroll = 0, autoScrolling = false;

  function $(id) { return document.getElementById(id); }
  function el(tag, cls, txt) { var n = document.createElement(tag); if (cls) n.className = cls; if (txt != null) n.textContent = txt; return n; }
  function store(k, v) { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) { return null; } }
  function fmt(sec) {
    sec = Math.max(0, Math.round(sec));
    var h = Math.floor(sec / 3600), m = Math.floor(sec % 3600 / 60), s = sec % 60;
    return (h ? h + ":" + String(m).padStart(2, "0") : m) + ":" + String(s).padStart(2, "0");
  }

  // ---------- Split the text into short stretches to speak ----------
  // maxWords: longest stretch spoken at once. crossParagraphs: let a stretch run on
  // into the next paragraph (the AI voice is faster with fewer, longer pieces).
  function buildUnits(maxWords, minWords, crossParagraphs) {
    var list = [], of = new Array(W.length);
    var chStarts = {}; CH.forEach(function (c) { chStarts[c.start] = true; });
    var start = 0;
    for (var i = 0; i < W.length; i++) {
      var len = i - start + 1;
      var endsSentence = /[.?!;:]['"’”)\]]*$/.test(W[i].text);
      var paraEnds = i + 1 >= W.length || W[i + 1].para !== W[i].para;
      var chapterEnds = i + 1 >= W.length || chStarts[i + 1];
      // Look ahead: would the next sentence still fit?
      var nextLen = 0;
      for (var j = i + 1; j < W.length && j - i <= maxWords; j++) { nextLen++; if (/[.?!;:]['"’”)\]]*$/.test(W[j].text)) break; }
      var stop = chapterEnds
        || (!crossParagraphs && paraEnds)
        || (endsSentence && len >= minWords && len + nextLen > maxWords)
        || (endsSentence && !crossParagraphs && len >= minWords)
        || len >= maxWords;
      if (stop) {
        list.push({ start: start, end: i + 1 });
        for (var k = start; k <= i; k++) of[k] = list.length - 1;
        start = i + 1;
      }
    }
    return { list: list, of: of };
  }
  function unitText(u, from) {
    var parts = [], offsets = [], n = 0;
    for (var i = from; i < u.end; i++) {
      offsets.push(n);
      // Spoken text drops the section numbers ("1.", "2.") at the start of a paragraph.
      var t = W[i].text;
      if (/^\d{1,2}\.$/.test(t) && W[i].para !== (W[i - 1] || {}).para) t = "";
      parts.push(t); n += t.length + 1;
    }
    return { text: parts.join(" ").trim(), offsets: offsets };
  }
  function wordAt(offsets, charIndex) {
    var lo = 0, hi = offsets.length - 1;
    while (lo < hi) { var mid = (lo + hi + 1) >> 1; if (offsets[mid] <= charIndex) lo = mid; else hi = mid - 1; }
    return lo;
  }

  // ---------- Engine 1: the browser's own voices ----------
  function SystemEngine(voice) {
    this.voice = voice; this.token = 0; this.timer = null; this.U = SYS_UNITS;
  }
  SystemEngine.prototype.speak = function (u, from, onWord, onEnd) {
    var self = this, token = ++this.token, t = unitText(u, from);
    window.speechSynthesis.cancel();
    clearInterval(this.timer);
    if (!t.text) { setTimeout(function () { if (token === self.token) onEnd(); }, 0); return; }
    var utt = new SpeechSynthesisUtterance(t.text);
    if (this.voice) { utt.voice = this.voice; utt.lang = this.voice.lang; }
    utt.rate = rate;
    var gotBoundary = false, started = 0;
    utt.onstart = function () {
      started = performance.now();
      // Some voices never report word positions; estimate from elapsed time instead.
      self.timer = setInterval(function () {
        if (token !== self.token || gotBoundary) return;
        var chars = (performance.now() - started) / 1000 * CPS * rate;
        onWord(from + wordAt(t.offsets, chars));
      }, 120);
    };
    utt.onboundary = function (e) {
      if (token !== self.token) return;
      if (e.name && e.name !== "word") return;
      gotBoundary = true;
      onWord(from + wordAt(t.offsets, e.charIndex));
    };
    utt.onend = function () { if (token !== self.token) return; clearInterval(self.timer); onEnd(); };
    utt.onerror = function (e) {
      if (token !== self.token) return;
      clearInterval(self.timer);
      if (e.error === "interrupted" || e.error === "canceled") return;
      onEnd();
    };
    window.speechSynthesis.speak(utt);
  };
  SystemEngine.prototype.stop = function () { this.token++; clearInterval(this.timer); window.speechSynthesis.cancel(); };
  SystemEngine.prototype.setRate = function () { return false; };   // needs a restart

  // ---------- Engine 2: natural AI voice (Kokoro, runs on the device) ----------
  // The model runs in a background worker (kokoro-worker.js) so the page never freezes.
  var kokoro = null, kokoroLoading = null;
  function loadKokoro(onProgress) {
    if (kokoro) return Promise.resolve(kokoro);
    if (kokoroLoading) return kokoroLoading;
    kokoroLoading = new Promise(function (resolve, reject) {
      var worker;
      try { worker = new Worker("kokoro-worker.js?v=" + (window.ASSET_VERSION || ""), { type: "module" }); }
      catch (err) { reject(err); return; }
      var pending = {}, nextId = 1, ready = false;
      worker.onmessage = function (e) {
        var m = e.data;
        if (m.type === "progress") onProgress(m.frac, m.total);
        else if (m.type === "ready") {
          ready = true;
          kokoro = {
            device: m.device,
            shutdown: function () {
              worker.terminate(); kokoro = null; kokoroLoading = null;
              for (var k in pending) pending[k].rej(new Error("stopped")); pending = {};
            },
            generate: function (text, opts) {
              return new Promise(function (res, rej) {
                var id = nextId++; pending[id] = { res: res, rej: rej };
                worker.postMessage({ type: "generate", id: id, text: text, voice: opts.voice });
              });
            }
          };
          resolve(kokoro);
        } else if (m.type === "audio") {
          var p = pending[m.id]; delete pending[m.id];
          if (p) p.res({ audio: m.audio, sampling_rate: m.sr });
        } else if (m.type === "error") {
          if (m.id && pending[m.id]) { pending[m.id].rej(new Error(m.message)); delete pending[m.id]; }
          else if (!ready) { kokoroLoading = null; worker.terminate(); reject(new Error(m.message)); }
        }
      };
      worker.onerror = function (e) {
        if (!ready) { kokoroLoading = null; reject(new Error(e.message || "worker failed")); }
      };
      worker.postMessage({ type: "load", url: KOKORO_URL, model: KOKORO_MODEL, cpuOnly: store("reader:aiDevice") === "cpu" });
    });
    return kokoroLoading;
  }
  // While the graphics card makes speech, check the page keeps drawing smoothly. Some
  // graphics chips get so busy the whole screen stalls; then the voice moves to the processor.
  function watchScreen() {
    var last = performance.now(), hitches = 0, ending = false;
    (function frame(now) {
      // Measure first: when a freeze ends, the finished piece often arrives just before this frame.
      if (document.visibilityState === "visible") {
        var gap = now - last;
        if (gap > 1200 || (gap > 350 && ++hitches >= 2)) { setTimeout(moveVoiceToProcessor, 0); return; }
      }
      if (ending) return;
      last = now; requestAnimationFrame(frame);
    })(last);
    return { stop: function () { ending = true; } };
  }
  function moveVoiceToProcessor() {
    if (!kokoro || kokoro.device !== "gpu") return;
    store("reader:aiDevice", "cpu");
    var wasPlaying = playing; if (playing) pause();
    kokoro.shutdown();
    if (engine instanceof AIEngine) {
      var value = ui.voice.value;
      useVoice(value, false, "Your graphics card was struggling, so the natural voice now runs on the processor instead. Downloading that version once: ", wasPlaying);
    }
  }
  function toWavBlob(a) {
    if (a && typeof a.toBlob === "function") return a.toBlob();
    var data = a.audio, sr = a.sampling_rate, buf = new ArrayBuffer(44 + data.length * 2), v = new DataView(buf);
    function s(o, str) { for (var i = 0; i < str.length; i++) v.setUint8(o + i, str.charCodeAt(i)); }
    s(0, "RIFF"); v.setUint32(4, 36 + data.length * 2, true); s(8, "WAVE"); s(12, "fmt ");
    v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 1, true); v.setUint32(24, sr, true);
    v.setUint32(28, sr * 2, true); v.setUint16(32, 2, true); v.setUint16(34, 16, true); s(36, "data"); v.setUint32(40, data.length * 2, true);
    for (var i = 0; i < data.length; i++) { var x = Math.max(-1, Math.min(1, data[i])); v.setInt16(44 + i * 2, x < 0 ? x * 0x8000 : x * 0x7FFF, true); }
    return new Blob([buf], { type: "audio/wav" });
  }
  function AIEngine(voiceId) {
    this.voiceId = voiceId; this.U = AI_UNITS; this.cache = {}; this.wanted = []; this.busy = null;
    this.token = 0; this.audio = new Audio(); this.audio.preservesPitch = true; this.raf = 0;
    this.rtf = null;   // seconds of speech made per second of work (above 1 keeps up at 1x)
  }
  // Ask for a piece; pieces are made one at a time in the background, in the order asked.
  AIEngine.prototype.want = function (idx) {
    if (idx < 0 || idx >= this.U.list.length) return null;
    var c = this.cache[idx];
    if (!c) {
      c = this.cache[idx] = {};
      c.promise = new Promise(function (res, rej) { c.res = res; c.rej = rej; });
      c.promise.catch(function () {});
      this.wanted.push(idx); this.pump();
    }
    return c.promise;
  };
  AIEngine.prototype.pump = function () {
    if (this.busy != null || this.resting) return;
    var idx = this.wanted.shift(); if (idx == null) return;
    var c = this.cache[idx]; if (!c) return this.pump();
    var self = this, u = this.U.list[idx], text = unitText(u, u.start).text;
    if (!text) { c.url = ""; c.dur = 0; c.res(null); return this.pump(); }
    if (!kokoro) return;
    this.busy = idx;
    var t0 = performance.now(), watch = kokoro.device === "gpu" ? watchScreen() : null;
    kokoro.generate(text, { voice: this.voiceId }).then(function (a) {
      c.dur = a.audio.length / a.sampling_rate;
      c.url = URL.createObjectURL(toWavBlob(a));
      var r = c.dur / ((performance.now() - t0) / 1000);
      self.rtf = self.rtf == null ? r : self.rtf * 0.6 + r * 0.4;
      c.res(c.url);
    }, function (err) { c.rej(err); delete self.cache[idx]; }).then(function () {
      var took = performance.now() - t0;
      if (watch) watch.stop();
      self.busy = null;
      // Once a comfortable amount is ready, rest between pieces so the computer stays responsive.
      if (self.secondsReady() > 15) {
        self.resting = true;
        setTimeout(function () { self.resting = false; self.pump(); }, Math.max(200, took * 0.75));
      } else self.pump();
    });
  };
  AIEngine.prototype.secondsReady = function () {
    var secs = 0, idx = this.U.of[pos] || 0;
    for (var k = idx; k < this.U.list.length; k++) { var c = this.cache[k]; if (!c || c.dur == null) break; secs += c.dur / rate; }
    return secs;
  };
  // Keep about a minute of speech ready ahead of the listener.
  AIEngine.prototype.fillAhead = function (idx) {
    var secs = 0;
    for (var k = idx + 1; k < this.U.list.length && k <= idx + 10; k++) {
      this.want(k);
      var c = this.cache[k], u = this.U.list[k];
      secs += c.dur != null ? c.dur : (u.end - u.start) / WPS;
      if (secs > 40) break;
    }
  };
  // After a jump, drop pieces that were queued for the old place and not started yet.
  AIEngine.prototype.refocus = function (idx) {
    var self = this;
    this.wanted = this.wanted.filter(function (k) { return k >= idx && k <= idx + 10; });
    Object.keys(this.cache).forEach(function (k) {
      k = +k; var c = self.cache[k];
      if (c.url == null && self.busy !== k && self.wanted.indexOf(k) < 0) { c.rej(new Error("dropped")); delete self.cache[k]; }
    });
  };
  AIEngine.prototype.speak = function (u, from, onWord, onEnd) {
    var self = this, token = ++this.token, idx = this.U.of[u.start];
    var full = unitText(u, u.start);
    this.audio.pause(); cancelAnimationFrame(this.raf);
    this.refocus(idx);
    var waiting = setTimeout(function () {
      if (token !== self.token) return;
      var slow = self.rtf != null && self.rtf < rate * 1.05;
      setStatus(slow
        ? "Waiting for the voice to catch up. This device makes speech a little slower than it reads; a slower speed or the standard voice will pause less."
        : "Preparing the voice…");
    }, 350);
    var p = this.want(idx);
    this.fillAhead(idx);
    p.then(function (url) {
      clearTimeout(waiting);
      if (token !== self.token) return;
      setStatus("");
      if (!url) { onEnd(); return; }
      var a = self.audio;
      a.src = url; a.playbackRate = rate;
      a.onloadedmetadata = function () {
        var startChars = full.offsets[from - u.start] || 0, total = full.text.length || 1;
        a.currentTime = a.duration * (startChars / total);
        a.play().catch(function () {});
      };
      a.onended = function () { if (token === self.token) { cancelAnimationFrame(self.raf); onEnd(); } };
      (function tick() {
        if (token !== self.token) return;
        if (a.duration) onWord(u.start + wordAt(full.offsets, a.currentTime / a.duration * full.text.length));
        self.raf = requestAnimationFrame(tick);
      })();
    }).catch(function (err) {
      clearTimeout(waiting);
      if (token !== self.token) return;
      setStatus("The natural voice couldn't read this passage.");
      console.error(err); onEnd();
    });
  };
  AIEngine.prototype.stop = function () {
    this.token++; this.audio.pause(); cancelAnimationFrame(this.raf);
    var self = this;
    this.wanted.forEach(function (k) { var c = self.cache[k]; if (c && c.url == null) { c.rej(new Error("paused")); delete self.cache[k]; } });
    this.wanted = [];
  };
  AIEngine.prototype.setRate = function (r) { this.audio.playbackRate = r; return true; };

  // ---------- Playback ----------
  function speakFrom(i) {
    if (!engine) return;
    var U = engine.U, u = U.list[U.of[i]];
    engine.speak(u, i, function (w) { if (playing && w !== pos) mark(w); }, function () {
      if (!playing) return;
      var next = U.of[u.start] + 1;
      if (next >= U.list.length) { pause(); mark(0); return; }
      mark(U.list[next].start); speakFrom(U.list[next].start);
    });
  }
  function play() {
    if (!engine) { setStatus("Reading aloud isn't supported in this browser. Try the natural voice."); return; }
    playing = true; document.body.classList.add("is-reading-aloud"); ui.play.setAttribute("aria-pressed", "true"); ui.play.setAttribute("aria-label", "Pause"); ui.play.classList.add("is-playing");
    lastUserScroll = 0; mark(pos); speakFrom(pos);
  }
  function pause() {
    playing = false; document.body.classList.remove("is-reading-aloud"); if (engine) engine.stop();
    ui.play.setAttribute("aria-pressed", "false"); ui.play.setAttribute("aria-label", "Play"); ui.play.classList.remove("is-playing");
  }
  function jump(i) {
    i = Math.max(0, Math.min(W.length - 1, i));
    if (playing) { engine.stop(); mark(i); speakFrom(i); } else mark(i);
  }
  function chapterIndex(i) { var lo = 0; for (var k = 0; k < CH.length; k++) if (CH[k].start <= i) lo = k; return lo; }

  // ---------- Highlight, scroll, time ----------
  function mark(i) {
    if (current) current.classList.remove("w-now");
    pos = i; current = W[i] && W[i].el;
    if (current) {
      current.classList.add("w-now");
      if (playing && performance.now() - lastUserScroll > 4000) {
        var r = current.getBoundingClientRect(), barTop = ui.bar.getBoundingClientRect().top;
        if (r.top < 80 || r.bottom > barTop - 40) {
          autoScrolling = true;
          window.scrollBy({ top: r.top - window.innerHeight * 0.35, behavior: "smooth" });
          setTimeout(function () { autoScrolling = false; }, 800);
        }
      }
    }
    var c = CH[chapterIndex(i)];
    ui.where.textContent = c.heading + (c.sub ? " · " + c.sub : "") + (c.title ? " · " + c.title : c.label ? " · Chapter " + c.label : "");
    var total = W.length / (WPS * rate), done = i / (WPS * rate);
    ui.time.textContent = fmt(done) + " / " + fmt(total);
    ui.knob.style.left = (i / (W.length - 1) * 100) + "%";
    ui.fill.style.width = (i / (W.length - 1) * 100) + "%";
    ui.track.setAttribute("aria-valuenow", Math.round(i / (W.length - 1) * 100));
    ui.track.setAttribute("aria-valuetext", ui.where.textContent + ", " + fmt(done) + " of " + fmt(total));
    if (i % 25 === 0 || !playing) store(prefix + "pos", i);
  }
  function setStatus(msg) { ui.status.textContent = msg; ui.status.hidden = !msg; }

  // ---------- Voices ----------
  // One standard device voice: the system's default English voice, never a novelty voice.
  var NOVELTY = /^(Albert|Bad News|Bahh|Bells|Boing|Bubbles|Cellos|Deranged|Fred|Good News|Hysterical|Jester|Junior|Kathy|Organ|Pipe Organ|Ralph|Superstar|Trinoids|Whisper|Wobble|Zarvox|Grandma|Grandpa|Rocko|Sandy|Shelley|Eddy|Flo|Reed)\b/i;
  function standardVoice() {
    if (!("speechSynthesis" in window)) return null;
    var en = window.speechSynthesis.getVoices().filter(function (v) { return /^en/i.test(v.lang) && !NOVELTY.test(v.name); });
    var local = en.filter(function (v) { return v.localService; });
    var pick = function (list) {
      return list.filter(function (v) { return v.default; })[0]
        || list.filter(function (v) { return /^en[-_]US/i.test(v.lang); })[0]
        || list[0];
    };
    return pick(local) || pick(en) || null;
  }
  function fillVoices() {
    var sel = ui.voice, keep = sel.value;
    sel.innerHTML = "";
    if ("speechSynthesis" in window) {
      var g2 = el("optgroup"); g2.label = "Standard";
      var o = el("option", null, "Standard voice"); o.value = "sys:standard"; g2.appendChild(o);
      sel.appendChild(g2);
    }
    var g1 = el("optgroup"); g1.label = "Natural AI voice (one-time download)";
    AI_VOICES.forEach(function (v) { var o = el("option", null, v.name); o.value = "ai:" + v.id; g1.appendChild(o); });
    sel.appendChild(g1);
    var want = keep || store("reader:voice") || "";
    if (want && sel.querySelector('option[value="' + CSS.escape(want) + '"]')) sel.value = want;
    else if (sel.querySelector('option[value="sys:standard"]')) sel.value = "sys:standard";
    if (sel.value === "sys:standard") useVoice("sys:standard", true);
  }
  function useVoice(value, quiet, note, resume) {
    var wasPlaying = playing || !!resume; if (playing) pause();
    if (value.indexOf("sys:") === 0) {
      var wasSystem = engine instanceof SystemEngine;
      engine = new SystemEngine(standardVoice());
      if (quiet && wasSystem && !wasPlaying) return; store("reader:voice", value);
      if (!quiet) setStatus("");
      if (wasPlaying) play();
      return;
    }
    var id = value.slice(3);
    var go = function () { engine = new AIEngine(id); store("reader:voice", value); setStatus(""); if (wasPlaying) play(); };
    if (kokoro) return go();
    setStatus(note ? note + "starting…" : "Downloading the natural voice… this happens once, then it's saved on your device.");
    ui.voice.disabled = true;
    loadKokoro(function (frac, total) {
      setStatus((note || "Downloading the natural voice: ") + Math.round(frac * 100) + "% of " + Math.round(total / 1048576) + " MB." + (note ? "" : " This happens once."));
    }).then(function () { ui.voice.disabled = false; go(); setStatus("Natural voice ready."); setTimeout(function () { if (ui.status.textContent === "Natural voice ready.") setStatus(""); }, 2500); })
      .catch(function (err) {
        console.error(err); ui.voice.disabled = false;
        setStatus("Couldn't download the natural voice. Check your connection, or use one of this device's voices.");
        var fallback = ui.voice.querySelector('option[value^="sys:"]');
        if (fallback) { ui.voice.value = fallback.value; useVoice(fallback.value, true); }
      });
  }

  // ---------- Build the bar ----------
  function buildBar(title) {
    var bar = el("section", "player"); bar.setAttribute("aria-label", "Read aloud");
    var track = el("div", "player-track");
    track.setAttribute("role", "slider"); track.setAttribute("tabindex", "0");
    track.setAttribute("aria-label", "Position in " + title); track.setAttribute("aria-valuemin", "0"); track.setAttribute("aria-valuemax", "100");
    var fill = el("div", "player-fill"), knob = el("div", "player-knob");
    track.appendChild(fill);
    CH.forEach(function (c, k) {
      var t = el("span", "player-tick" + (k === 0 || CH[k - 1].part !== c.part ? " is-book" : "") + (c.part % 2 ? " alt" : ""));
      t.style.left = (c.start / (W.length - 1) * 100) + "%";
      t.title = c.heading + (c.title ? ", " + c.title : c.label ? ", Chapter " + c.label : "");
      track.appendChild(t);
    });
    track.appendChild(knob);
    var hoverTip = el("span", "player-tip"); hoverTip.hidden = true; track.appendChild(hoverTip);
    function idxAt(e) { var r = track.getBoundingClientRect(); return Math.round(Math.max(0, Math.min(1, (e.clientX - r.left) / r.width)) * (W.length - 1)); }
    track.addEventListener("click", function (e) { var i = idxAt(e); jump(CH[chapterIndex(i)].start <= i && i - CH[chapterIndex(i)].start < 12 ? CH[chapterIndex(i)].start : i); });
    track.addEventListener("mousemove", function (e) {
      var c = CH[chapterIndex(idxAt(e))], r = track.getBoundingClientRect();
      hoverTip.textContent = c.heading + (c.title ? ", " + c.title : c.label ? ", Ch. " + c.label : ""); hoverTip.hidden = false;
      hoverTip.style.left = Math.max(40, Math.min(r.width - 40, e.clientX - r.left)) + "px";
    });
    track.addEventListener("mouseleave", function () { hoverTip.hidden = true; });
    track.addEventListener("keydown", function (e) {
      var k = chapterIndex(pos);
      if (e.key === "ArrowRight") { e.preventDefault(); jump(CH[Math.min(CH.length - 1, k + 1)].start); }
      if (e.key === "ArrowLeft") { e.preventDefault(); jump(pos - CH[k].start > 12 ? CH[k].start : CH[Math.max(0, k - 1)].start); }
    });

    var row = el("div", "player-row");
    var prev = el("button", "player-btn player-skip"); prev.type = "button"; prev.setAttribute("aria-label", "Previous chapter");
    prev.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 5h2v14H7zM20 5v14L10 12z"/></svg>';
    var playBtn = el("button", "player-play"); playBtn.type = "button"; playBtn.setAttribute("aria-label", "Play"); playBtn.setAttribute("aria-pressed", "false");
    playBtn.innerHTML = '<svg class="i-play" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg><svg class="i-pause" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 5h4v14H7zM13 5h4v14h-4z"/></svg>';
    var next = el("button", "player-btn player-skip"); next.type = "button"; next.setAttribute("aria-label", "Next chapter");
    next.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5h2v14h-2zM4 5v14l10-7z"/></svg>';
    var where = el("span", "player-where");
    var time = el("span", "player-time"); time.title = "Estimated from the length of the text at this speed";
    var speed = el("select", "player-select"); speed.setAttribute("aria-label", "Reading speed");
    SPEEDS.forEach(function (s) { var o = el("option", null, s + "×"); o.value = s; speed.appendChild(o); });
    var voice = el("select", "player-select player-voice"); voice.setAttribute("aria-label", "Voice");
    var status = el("p", "player-status"); status.setAttribute("aria-live", "polite"); status.hidden = true;

    var left = el("div", "player-controls"); left.appendChild(prev); left.appendChild(playBtn); left.appendChild(next);
    var right = el("div", "player-settings"); right.appendChild(time); right.appendChild(speed); right.appendChild(voice);
    row.appendChild(left); row.appendChild(where); row.appendChild(right);
    bar.appendChild(track); bar.appendChild(row); bar.appendChild(status);

    // Engraved flourishes in the two bottom corners.
    var SWIRL = '<svg viewBox="0 0 120 56" aria-hidden="true" focusable="false">' +
      '<g fill="none" stroke="currentColor" stroke-linecap="round">' +
      '<path stroke-width="1.3" d="M3 53 C3 33 14 19 33 16 C47 14 56 22 52 31 C49 38 39 38 38 31 C37 26 42 23 46 26"/>' +
      '<path stroke-width=".6" d="M7 53 C8 36 18 24 34 21 C45 19 51 25 48 30"/>' +
      '<path stroke-width="1.3" d="M3 53 C27 53 44 49 60 42 C73 36 88 35 93 43 C97 50 90 55 84 52 C79 49 82 44 86 45"/>' +
      '<path stroke-width=".6" d="M9 49 C30 49 46 45 61 38 C71 33 83 32 89 38"/>' +
      '<path stroke-width="1" d="M24 34 C26 29 31 27 33 30 C35 33 30 36 27 34 M66 46 C70 47 72 51 69 53 C66 55 63 51 66 48"/>' +
      '<path stroke-width=".9" d="M102 47 C106 45 110 46 113 49 M106 51 L112 52"/>' +
      '</g><circle cx="98" cy="48" r="1.4" fill="currentColor"/><circle cx="16" cy="44" r="1.2" fill="currentColor"/></svg>';
    var cl = el("span", "player-flourish is-left"); cl.innerHTML = SWIRL;
    var cr = el("span", "player-flourish is-right"); cr.innerHTML = SWIRL;
    bar.appendChild(cl); bar.appendChild(cr);

    // Hide the bar off the bottom of the screen; a small tab brings it back.
    var hide = el("button", "player-btn player-hide"); hide.type = "button";
    hide.setAttribute("aria-label", "Hide the reading controls");
    hide.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 9l6 6 6-6" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>';
    right.appendChild(hide);
    var tab = el("button", "player-tab"); tab.type = "button";
    tab.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 15l6-6 6 6" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg><span>Read aloud</span><i class="player-tab-dot" aria-hidden="true"></i>';
    tab.setAttribute("aria-label", "Show the reading controls");
    function setHidden(h) {
      document.body.classList.toggle("player-hidden", h);
      bar.setAttribute("aria-hidden", h ? "true" : "false");
      bar.inert = h; tab.tabIndex = h ? 0 : -1;
      store("reader:hidden", h ? "1" : "0");
    }
    hide.addEventListener("click", function () { setHidden(true); tab.focus({ preventScroll: true }); });
    tab.addEventListener("click", function () { setHidden(false); playBtn.focus({ preventScroll: true }); });

    document.body.appendChild(bar); document.body.appendChild(tab); document.body.classList.add("has-player");
    setHidden(store("reader:hidden") === "1");

    ui = { setHidden: setHidden, bar: bar, track: track, fill: fill, knob: knob, play: playBtn, where: where, time: time, speed: speed, voice: voice, status: status };

    playBtn.addEventListener("click", function () { playing ? pause() : play(); });
    prev.addEventListener("click", function () { var k = chapterIndex(pos); jump(pos - CH[k].start > 12 ? CH[k].start : CH[Math.max(0, k - 1)].start); });
    next.addEventListener("click", function () { var k = chapterIndex(pos); if (k + 1 < CH.length) jump(CH[k + 1].start); });
    speed.addEventListener("change", function () {
      rate = parseFloat(speed.value); store("reader:rate", rate);
      if (playing && !engine.setRate(rate)) { engine.stop(); speakFrom(pos); }
      mark(pos);
    });
    voice.addEventListener("change", function () { useVoice(voice.value); });
  }

  // ---------- Start ----------
  window.ReaderPlayer = {
    // "Listen" button in the page header: show the controls and start reading aloud.
    listen: function () { if (!ui) return; ui.setHidden(false); if (!playing) play(); ui.play.focus({ preventScroll: true }); },
    init: function (data) {
      W = data.words; CH = data.chapters; textId = data.id; prefix = "reader:" + textId + ":";
      if (!W.length) return;
      SYS_UNITS = buildUnits(32, 6, false); AI_UNITS = buildUnits(48, 10, true); buildBar(data.title);
      rate = parseFloat(store("reader:rate")) || 1; if (SPEEDS.indexOf(rate) < 0) rate = 1; ui.speed.value = String(rate);
      fillVoices();
      if ("speechSynthesis" in window) window.speechSynthesis.onvoiceschanged = fillVoices;
      var saved = parseInt(store(prefix + "pos"), 10);
      mark(saved > 0 && saved < W.length ? saved : 0);
      if (saved > 0) setStatus("Picking up where you left off. Press play to continue, or click any word to start there.");

      // Click a word to read from there.
      document.getElementById("text").addEventListener("click", function (e) {
        var w = e.target.closest && e.target.closest(".w");
        if (!w || window.getSelection().toString()) return;
        jump(parseInt(w.dataset.i, 10));
        if (!playing) play();
      });
      window.addEventListener("wheel", function () { lastUserScroll = performance.now(); }, { passive: true });
      window.addEventListener("touchmove", function () { lastUserScroll = performance.now(); }, { passive: true });
      document.addEventListener("keydown", function (e) {
        if (e.key !== " " || /input|select|textarea|button/i.test(e.target.tagName) || e.target.getAttribute("role") === "slider") return;
        e.preventDefault(); playing ? pause() : play();
      });
      window.addEventListener("pagehide", function () { store(prefix + "pos", pos); if (engine) engine.stop(); });
    }
  };
})();
