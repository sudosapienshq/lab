import assert from "node:assert/strict"
import { test } from "node:test"

import { createTalk } from "../src/talk.js"

// A talk with fake ears. `seen` keeps what the person would see, and `typed` what reached the text box.
function setUp({ have = true, hears = "Kal milte hain", listen, canWrite = true, words } = {}) {
  const seen = []
  const typed = []
  let mic
  const ears = {
    megabytes: 38,
    downloaded: async () => have,
    load: async () => (have = true),
    listen: listen ?? (async (callbacks) => ((mic = callbacks), async () => hears)),
  }
  const talk = createTalk({ ears, show: (view) => seen.push(view), write: async (text) => canWrite && typed.push(text) > 0, words })
  return { talk, seen, typed, mic: () => mic }
}

test("press, talk, press: the words are typed", async () => {
  const { talk, seen, typed } = setUp()
  await talk.press()
  assert.equal(talk.state, "listening")
  await talk.press()
  assert.deepEqual(typed, ["Kal milte hain"])
  assert.deepEqual(seen.at(-1), { state: "idle" })
})

test("it says how big the download is before it starts one", async () => {
  const { talk, seen } = setUp({ have: false })
  await talk.press()
  assert.match(seen.at(-1).note, /38 MB/)
  await talk.press()
  assert.match(seen.at(-1).note, /^Ready/)
  await talk.press()
  assert.equal(talk.state, "listening")
})

test("your spellings are used while you talk and at the end", async () => {
  const { talk, seen, typed, mic } = setUp({ hears: "Chaiye lao", words: () => ({ chaiye: "chai" }) })
  await talk.press()
  mic().onWords("Chaiye", " lao chaiye")
  assert.deepEqual(seen.at(-1), { state: "listening", words: "Chai", draft: " lao chai" })
  await talk.press()
  assert.deepEqual(typed, ["Chai lao"])
})

test("a second press while it works does nothing", async () => {
  const { talk, seen } = setUp()
  await Promise.all([talk.press(), talk.press()])
  assert.equal(talk.state, "listening")
  assert.equal(seen.filter(({ state }) => state === "listening").length, 1)
})

test("when the microphone goes away, what it heard is still typed", async () => {
  const { talk, typed, mic } = setUp()
  await talk.press()
  await mic().onEnd()
  assert.deepEqual(typed, ["Kal milte hain"])
})

test("every failure ends in a sentence, and the next press works", async () => {
  const blocked = setUp({ listen: async () => { throw new Error("The microphone is blocked.") } })
  await blocked.talk.press()
  assert.deepEqual(blocked.seen.at(-1), { state: "idle", note: "The microphone is blocked." })

  const silent = setUp({ hears: "" })
  await silent.talk.press()
  await silent.talk.press()
  assert.match(silent.seen.at(-1).note, /heard nothing/)

  const nowhere = setUp({ canWrite: false })
  await nowhere.talk.press()
  await nowhere.talk.press()
  assert.equal(nowhere.seen.at(-1).words, "Kal milte hain")
})
