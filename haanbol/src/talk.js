// The conversation behind every mic: press to talk, press again to stop. It knows nothing about pages, so the web component and the extension share it.
import { applyWords } from "./words.js"

// `onLevel` hears how loud you are, from 0 to 1. `ears` listens (ears.js). `show` draws { state, note, words, draft, part }. `write` puts the text somewhere, and says whether it could.
export function createTalk({ ears, show, write, words = () => ({}), onLevel }) {
  let state = "idle" // or "busy", or "listening"
  let warned = false
  let stop

  const go = (to, view) => {
    state = to
    show({ state, ...view })
  }

  async function start() {
    go("busy", { note: "Waking up." })
    const ready = await ears.downloaded()
    if (!ready && !warned) {
      warned = true
      return go("idle", { note: `The first time, this downloads ${ears.megabytes} MB. Press again to get it.` })
    }
    await ears.load((part) => show({ state, part, note: `Downloading: ${Math.round(part * 100)}%` }))
    if (!ready) return go("idle", { note: "Ready. Press again and talk." })
    stop = await ears.listen({
      onWords: (text, draft) => state === "listening" && show({ state, words: applyWords(text, words()), draft: applyWords(draft, words()) }),
      onEnd: () => state === "listening" && press(),
      onLevel,
    })
    go("listening", { note: "Listening. Press again to stop." })
  }

  async function finish() {
    go("busy", { note: "Writing it down." })
    const text = applyWords(await stop(), words())
    if (!text) go("idle", { note: "I heard nothing. Check that your microphone is on." })
    else if (await write(text)) go("idle")
    else go("idle", { note: "I found no text box. You can copy this:", words: text })
  }

  async function press() {
    if (state === "busy") return
    try {
      await (state === "listening" ? finish() : start())
    } catch (error) {
      go("idle", { note: error.message })
    }
  }

  return {
    press,
    get state() {
      return state
    },
  }
}
