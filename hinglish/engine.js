// tinyasr's WebAssembly behind a few plain calls: speech recognition and language detection in one instance, on one thread.
// Its C API is described in include/tinyasr.h and include/tinylid.h of github.com/dkaraush/tinyasr. It runs in a browser worker and in Node.

export const RATE = 16000
const SILENCE = new Float32Array(RATE) // goes before and after each recording: without it, speech that starts at once can come back empty
const BEAM = 4 // for the second hearing of each sentence; the first, live one is always greedy

// Makes quiet speech louder, up to 20 times: the model skips short words such as "haan" when they are quiet.
// It follows the loudest sound of the last seconds, so it never clips and does not jump between words.
function createBooster() {
  let loudest = 0.05
  return (pcm) => {
    loudest = pcm.reduce((most, v) => Math.max(most, Math.abs(v)), loudest * 0.998)
    const gain = Math.min(20, Math.max(1, 0.5 / loudest))
    return pcm.map((v) => v * gain)
  }
}

// `wasm` is tinyasr.wasm as bytes, and `vad` is the unpacked `voice` model from models.js.
export async function createEngine(wasm, vad) {
  const { instance } = await WebAssembly.instantiate(wasm, { env: { now: () => performance.now() / 1000 } })
  const x = instance.exports
  const memory = instance.exports.memory
  const models = new Map()
  let lid = 0

  const text = (at) => {
    const bytes = new Uint8Array(memory.buffer)
    return new TextDecoder().decode(bytes.slice(at, bytes.indexOf(0, at)))
  }
  // Lends bytes to the library for one call.
  function lend(data, use) {
    const at = x.tinyasr_alloc(data.byteLength)
    new Uint8Array(memory.buffer).set(new Uint8Array(data.buffer, data.byteOffset, data.byteLength), at)
    try {
      return use(at)
    } finally {
      x.tinyasr_dealloc(at, data.byteLength)
    }
  }
  const lendText = (s, use) => lend(new TextEncoder().encode(`${s}\0`), use)
  // For calls that return 0 and write the reason when they fail.
  const orThrow = (call) =>
    lend(new Uint8Array(512), (err) => {
      const made = call(err)
      if (!made) throw new Error(text(err) || "tinyasr failed")
      return made
    })
  const model = (lang) => {
    const found = models.get(lang)
    if (!found) throw new Error(`No model for ${lang}`)
    return found
  }

  return {
    has: (lang) => models.has(lang),
    addModel(lang, bytes) {
      models.set(
        lang,
        lend(bytes, (m) => lend(vad, (v) => orThrow((err) => x.tinyasr_load(m, bytes.length, v, vad.length, err, 512)))),
      )
    },
    addLanguageDetector(bytes) {
      lid = lend(bytes, (at) => x.tinylid_load(at, bytes.length))
      if (!lid || lend(vad, (v) => x.tinylid_set_vad(lid, v, vad.length))) throw new Error("tinylid failed")
    },
    // The likeliest of `candidates` ("hi,en") and how sure it is; nothing when there is no speech.
    detect(pcm, candidates) {
      return lend(pcm, (a) =>
        lendText(candidates, (c) =>
          lend(new Uint8Array(36), (out) =>
            x.tinylid_detect(lid, a, pcm.length, c, out + 4, 32, out) === 1 ? { lang: text(out + 4), p: new DataView(memory.buffer).getFloat32(out, true) } : undefined,
          ),
        ),
      )
    },
    // Words come while the speech goes in. After each sentence the library hears it again, with what came after each word, and corrects it.
    listen(lang) {
      const s = lendText(lang, (l) => orThrow((err) => x.tinyasr_session_new(model(lang), l, x.tinyasr_clock(), BEAM, 0, err, 512)))
      const louder = createBooster()
      let words = []
      let draft = []
      const take = (json) => {
        const events = JSON.parse(text(json))
        for (const event of events) {
          if (event.type === "partial") draft = [...event.open, ...event.tail]
          else if (event.type !== "eou") [words, draft] = [event.type === "commit" ? [...words, ...event.words] : event.words, []]
        }
        return { words, draft, changed: events.some((event) => event.type !== "eou") }
      }
      const push = (pcm) => lend(louder(pcm), (a) => take(x.tinyasr_session_push(s, a, pcm.length)))
      push(SILENCE)
      return {
        push,
        finish() {
          push(SILENCE)
          take(x.tinyasr_session_finish(s))
          x.tinyasr_session_free(s)
          return words
        },
      }
    },
    transcribe(lang, pcm) {
      const session = this.listen(lang)
      for (let i = 0; i < pcm.length; i += RATE / 25) session.push(pcm.subarray(i, i + RATE / 25)) // 40 ms, like the microphone
      return session.finish()
    },
  }
}

export const joinWords = (words) => words.map((w, i) => (i && !w.join ? " " : "") + w.text).join("")
