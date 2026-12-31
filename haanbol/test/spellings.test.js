import assert from "node:assert/strict"
import { beforeEach, test } from "node:test"

import { getSpellings, removeSpelling, setSpelling } from "../extension/spellings.js"

let disk
beforeEach(() => {
  disk = new Map()
  const value = { getItem: (key) => disk.get(key) ?? null, setItem: (key, text) => disk.set(key, text) }
  Object.defineProperty(globalThis, "localStorage", { value, configurable: true })
})

test("starts empty, and keeps what you add", () => {
  assert.deepEqual(getSpellings(), {})
  setSpelling("Yar", "yaar")
  setSpelling("whatsapp", "WhatsApp")
  assert.deepEqual(getSpellings(), { yar: "yaar", whatsapp: "WhatsApp" })
})

test("the newest spelling wins, and removing one leaves the rest", () => {
  setSpelling("yar", "yaaar")
  setSpelling("yar", "yaar")
  setSpelling("rakes", "Rakesh")
  removeSpelling("rakes")
  assert.deepEqual(getSpellings(), { yar: "yaar" })
})
