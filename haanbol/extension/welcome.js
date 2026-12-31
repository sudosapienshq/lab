import * as ears from "../src/ears.js"
import { insertText } from "../src/insert.js"
import { createTalk } from "../src/talk.js"
import { getSpellings } from "./spellings.js"

const $ = (id) => document.getElementById(id)
const mic = $("mic")
const field = $("try")
const badge = mic.parentElement

const talk = createTalk({ ears, show, write, words: getSpellings, onLevel: (level) => badge.style.setProperty("--level", Math.sqrt(level).toFixed(2)) })
mic.addEventListener("click", () => talk.press())

function show({ state, note, words = "", draft = "", part = 0 }) {
  document.body.dataset.state = state
  mic.ariaPressed = String(state === "listening")
  badge.style.setProperty("--part", part)
  if (state !== "listening") badge.style.setProperty("--level", 0)
  if (note) $("status").textContent = note
  $("words").textContent = [field.value, words].filter(Boolean).join(" ")
  $("draft").textContent = draft
}

function write(text) {
  $("status").textContent = "It works. Now try it on a real site."
  return insertText(text, field)
}

// The shortcut that Chrome really gave us: people change it, and another extension can have it already.
const NAMES = { "⌥": "Option", "⌘": "Command", "⇧": "Shift", "⌃": "Control" }
const [{ shortcut }] = await chrome.commands.getAll()
const keys = (shortcut.includes("+") ? shortcut.split("+") : [...shortcut]).map((key) => NAMES[key] ?? key)
$("shortcut").textContent = keys.join(" + ") || "your shortcut (set one at chrome://extensions/shortcuts)"
document.querySelector(".keys").replaceChildren(
  ...keys.map((key) => {
    const cap = document.createElement("kbd")
    cap.textContent = key
    return cap
  }),
)
