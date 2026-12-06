/*
  Runs the natural AI voice (Kokoro-82M) in the background, so loading the model
  and generating speech never freezes the page. Used by player.js.
*/
let tts = null;

self.onmessage = async (e) => {
  const m = e.data;
  try {
    if (m.type === "load") {
      const { KokoroTTS } = await import(m.url);
      const files = {};
      tts = await KokoroTTS.from_pretrained(m.model, {
        dtype: m.dtype,
        device: m.device,
        progress_callback: (p) => {
          if (!p || !p.file) return;
          if (p.total) files[p.file] = { loaded: p.loaded || 0, total: p.total };
          if (p.status === "done" && files[p.file]) files[p.file].loaded = files[p.file].total;
          let L = 0, T = 0;
          for (const f in files) { L += files[f].loaded; T += files[f].total; }
          if (T) self.postMessage({ type: "progress", frac: L / T, total: T });
        }
      });
      self.postMessage({ type: "ready" });
    } else if (m.type === "generate") {
      const a = await tts.generate(m.text, { voice: m.voice });
      const data = a.audio instanceof Float32Array ? a.audio : Float32Array.from(a.audio);
      self.postMessage({ type: "audio", id: m.id, audio: data, sr: a.sampling_rate }, [data.buffer]);
    }
  } catch (err) {
    self.postMessage({ type: "error", id: m.id, message: String((err && err.message) || err) });
  }
};
