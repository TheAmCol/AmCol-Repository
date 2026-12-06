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
      const progress_callback = (p) => {
        if (!p || !p.file) return;
        if (p.total) files[p.file] = { loaded: p.loaded || 0, total: p.total };
        if (p.status === "done" && files[p.file]) files[p.file].loaded = files[p.file].total;
        let L = 0, T = 0;
        for (const f in files) { L += files[f].loaded; T += files[f].total; }
        if (T) self.postMessage({ type: "progress", frac: L / T, total: T });
      };
      // Use the graphics card when the browser offers it (WebGPU): many times faster.
      // Otherwise run the smaller compressed model on the processor.
      let gpu = false;
      try { gpu = !m.cpuOnly && !!(self.navigator.gpu && await self.navigator.gpu.requestAdapter()); } catch (e) { gpu = false; }
      if (gpu) {
        try {
          tts = await KokoroTTS.from_pretrained(m.model, { dtype: "fp32", device: "webgpu", progress_callback });
          self.postMessage({ type: "ready", device: "gpu" });
          return;
        } catch (e) { for (const f in files) delete files[f]; }
      }
      tts = await KokoroTTS.from_pretrained(m.model, { dtype: "q8", device: "wasm", progress_callback });
      self.postMessage({ type: "ready", device: "cpu" });
    } else if (m.type === "generate") {
      const a = await tts.generate(m.text, { voice: m.voice });
      const data = a.audio instanceof Float32Array ? a.audio : Float32Array.from(a.audio);
      self.postMessage({ type: "audio", id: m.id, audio: data, sr: a.sampling_rate }, [data.buffer]);
    }
  } catch (err) {
    self.postMessage({ type: "error", id: m.id, message: String((err && err.message) || err) });
  }
};
