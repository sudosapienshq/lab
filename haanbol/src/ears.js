// Speech in, Hinglish out. Every mic on the page shares this one model, because a second copy costs memory and hears nothing new.
import { first, megabytes as size, saved } from "../../hinglish/models.js"
import { openMicrophone } from "./microphone.js"

const HOME = new URL("../../hinglish/", import.meta.url)
const WASM = ["tinyasr-relaxed.wasm", "tinyasr.wasm"].map((file) => new URL(file, HOME).href)
const LONGEST = 5 * 60_000 // a mic that someone forgot stops by itself

let worker
let loading
let onPart
let turn // the callbacks of the mic that is listening
let waiting // the promise that the worker's next answer settles

export const megabytes = size(first)
export const downloaded = () => saved(first)

function openWorker() {
  const url = new URL("worker.js", HOME)
  // A browser refuses a worker from another site, such as a CDN. A tiny local one that imports it is fine.
  const local = url.origin === location.origin ? url : URL.createObjectURL(new Blob([`import "${url}"`], { type: "text/javascript" }))
  const opened = new Worker(local, { type: "module" })
  opened.onmessage = ({ data }) => hear(data)
  opened.onerror = () => waiting?.reject(new Error("The speech worker did not start"))
  return opened
}

function hear(answer) {
  if (answer.type === "progress") onPart(answer.part)
  else if (answer.type === "live") turn?.onWords(answer.text, answer.draft)
  else if (answer.type !== "error") waiting?.resolve(answer.text)
  else if (answer.during === "audio") turn?.onEnd()
  else waiting?.reject(new Error(answer.message))
}

function ask(message) {
  waiting = Promise.withResolvers()
  worker.postMessage(message)
  return waiting.promise
}

export function load(onProgress) {
  onPart = onProgress
  loading ??= (async () => {
    try {
      worker = openWorker()
      await ask({ type: "load", wasm: WASM })
    } catch (cause) {
      worker?.terminate()
      loading = undefined
      throw new Error("The speech model did not load. Check your connection and press again.", { cause })
    }
  })()
  return loading
}

// Starts to listen, and returns what stops it and gives the text.
export async function listen({ onWords, onEnd, onLevel }) {
  if (turn) throw new Error("Another mic is listening. Stop that one first.")
  turn = { onWords, onEnd }
  let close
  try {
    close = await openMicrophone((pcm) => {
      onLevel?.(pcm.reduce((most, value) => Math.max(most, Math.abs(value)), 0))
      worker.postMessage({ type: "audio", pcm }, [pcm.buffer])
    }, onEnd)
  } catch (error) {
    turn = undefined
    throw error
  }
  worker.postMessage({ type: "start" })
  const limit = setTimeout(onEnd, LONGEST)
  return async () => {
    clearTimeout(limit)
    close()
    try {
      return await ask({ type: "stop" })
    } finally {
      turn = undefined
    }
  }
}
