// The hidden page with the microphone and the speech model, so one download serves every site.
import * as ears from "../src/ears.js"
import { createTalk } from "../src/talk.js"
import { getSpellings } from "./spellings.js"

const IDLE = 5 * 60_000 // then it closes and gives the memory back

let tabId
let sleep
const send = (message) => chrome.runtime.sendMessage({ tabId, ...message })
const talk = createTalk({ ears, show: (view) => send({ view }), write: (text) => send({ text }), words: getSpellings })

// This page is hidden, so it can't ask for the microphone. The welcome page does that, and the download.
async function ready() {
  const { state } = await navigator.permissions.query({ name: "microphone" })
  return state === "granted" && (await ears.downloaded())
}

function closeLater() {
  clearTimeout(sleep)
  sleep = setTimeout(() => (talk.state === "idle" ? close() : closeLater()), IDLE)
}

chrome.runtime.onMessage.addListener(({ press }, _sender, reply) => {
  if (press === undefined) return
  closeLater()
  ready().then((ok) => {
    reply(ok)
    if (!ok) return
    if (talk.state === "idle") tabId = press // stopped from another tab, the words still go where you began
    talk.press()
  })
  return true // the answer comes later
})
