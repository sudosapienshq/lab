// Speech in, text in English letters out. It runs in a Web Worker, so the page never stops moving. worker.d.ts lists the messages.
import { createEngine, joinWords, RATE } from "./engine.js"
import { english, first, get, hindi, language, saved, voice } from "./models.js"
import { romanise } from "./romanise.js"

const SURE = 0.6 // under this, tinylid's "English" is often Hinglish with many English words

let engine
let session
let heard = []
let recording = new Float32Array()

const say = (answer) => postMessage(answer)

function progress(total) {
  let got = 0
  return (count) => say({ type: "progress", part: (got += count) / total })
}

// The first file that this browser can run.
async function firstThatRuns(urls) {
  for (const url of urls) {
    const response = await fetch(url)
    if (!response.ok) throw new Error(`${url}: ${response.status}`)
    const code = await response.arrayBuffer()
    if (WebAssembly.validate(code)) return code
  }
  throw new Error("This browser is too old for the speech model")
}

async function load(wasm) {
  const onBytes = progress(first.reduce((sum, p) => sum + p.bytes, 0))
  const [code, speech, vad, lid] = await Promise.all([firstThatRuns(wasm), get(hindi, onBytes), get(voice, onBytes), get(language, onBytes)])
  engine = await createEngine(code, vad)
  engine.addModel("hi", speech)
  engine.addLanguageDetector(lid)
  say({ type: "ready" })
}

async function loadEnglish() {
  if (!engine.has("en")) engine.addModel("en", await get(english, progress(english.bytes)))
}

function hear(pcm) {
  heard.push(pcm)
  const { words, draft, changed } = session.push(pcm)
  if (!changed) return
  const text = write(words)
  say({ type: "live", text, draft: write([...words, ...draft]).slice(text.length) })
}

async function finish() {
  const words = session?.finish() ?? []
  session = undefined
  recording = new Float32Array(heard.reduce((sum, pcm) => sum + pcm.length, 0))
  let at = 0
  for (const pcm of heard) {
    recording.set(pcm, at)
    at += pcm.length
  }
  heard = []
  const spoken = recording.length > RATE / 4 ? engine.detect(recording, "hi,en") : undefined
  const isEnglish = spoken?.lang === "en" && spoken.p >= SURE
  const haveEnglish = isEnglish && (engine.has("en") || (await saved([english])))
  if (haveEnglish) return writeEnglish()
  say({ type: "done", text: write(words), offerEnglish: isEnglish })
}

const write = (words) => romanise(joinWords(words))

async function writeEnglish() {
  await loadEnglish()
  say({ type: "done", text: write(engine.transcribe("en", recording)), offerEnglish: false })
}

onmessage = async ({ data }) => {
  try {
    if (data.type === "load") await load(data.wasm)
    else if (data.type === "start") {
      heard = []
      session = engine.listen("hi")
    } else if (data.type === "audio" && session) hear(data.pcm)
    else if (data.type === "stop") await finish()
    else if (data.type === "english") await writeEnglish()
  } catch (error) {
    say({ type: "error", during: data.type, message: String(error) })
  }
}
