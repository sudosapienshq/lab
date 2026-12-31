// How often it gets a word wrong in your voice, next to Apple's dictation on the same sentences.
// 1. Read each line of sentences.txt aloud. Save the recordings as recordings/1.m4a to 20.m4a, which git ignores.
// 2. To compare with Apple, play them to Apple's dictation with the Hindi keyboard. Save what it writes as recordings/apple.txt, one line for each.
// It is strict: a different spelling is a mistake, and so is a word you read differently from the script.
// Run: node eval.js [folder]   (needs ffmpeg)
import assert from "node:assert/strict"
import { execFileSync } from "node:child_process"
import { existsSync, mkdirSync, readdirSync, readFileSync, writeFileSync } from "node:fs"
import { gunzipSync } from "node:zlib"

import { createEngine, joinWords, RATE } from "./engine.js"
import { address, hindi, megabytes, voice } from "./models.js"
import { romanise } from "./romanise.js"

const folder = process.argv[2] ?? "recordings"
const lines = (path) => readFileSync(path, "utf8").trim().split("\n")

// Every text goes through our own spelling first, so "nahin" against "nahi" is not a mistake when the source was Hindi letters.
const words = (text) =>
  romanise(text)
    .toLowerCase()
    .match(/[\p{L}\p{N}]+/gu) ?? []

// The fewest words to change, add or remove to turn one text into the other.
function mistakes(right, got) {
  let row = got.map((_, i) => i + 1)
  row.unshift(0)
  right.forEach((word, i) => {
    const next = [i + 1]
    got.forEach((g, j) => next.push(Math.min(row[j] + Number(g !== word), row[j + 1] + 1, next[j] + 1)))
    row = next
  })
  return row.at(-1)
}
assert.equal(mistakes(["a", "b", "c"], ["a", "x", "c", "d"]), 2)
assert.equal(mistakes(["a", "b"], []), 2)

async function model(pack) {
  const path = `${folder}/models/${pack.file}`
  if (!existsSync(path)) {
    const response = await fetch(address(pack))
    if (!response.ok) throw new Error(`${pack.file}: ${response.status}`)
    mkdirSync(`${folder}/models`, { recursive: true })
    writeFileSync(path, new Uint8Array(await response.arrayBuffer()))
  }
  return new Uint8Array(gunzipSync(readFileSync(path)))
}

const right = lines(new URL("sentences.txt", import.meta.url)).map(words)
const recordings = readdirSync(folder)
  .filter((name) => /^\d+\.(wav|m4a|mp3|webm)$/.test(name))
  .sort((a, b) => parseInt(a) - parseInt(b))
assert.deepEqual(
  recordings.map((name) => parseInt(name)),
  right.map((_, i) => i + 1),
  `${folder} needs one recording for each sentence: 1.m4a to ${right.length}.m4a`,
)

const engine = await createEngine(readFileSync(new URL("tinyasr-relaxed.wasm", import.meta.url)), await model(voice))
engine.addModel("hi", await model(hindi))

const waits = []
const ours = recordings.map((name) => {
  const sound = execFileSync("ffmpeg", ["-v", "error", "-i", `${folder}/${name}`, "-f", "f32le", "-ac", "1", "-ar", String(RATE), "-"], { maxBuffer: 1e9 })
  const pcm = new Float32Array(new Uint8Array(sound).buffer)
  // In pieces of 40 ms, as the page does it.
  const session = engine.listen("hi")
  for (let i = 0; i < pcm.length; i += 640) session.push(pcm.subarray(i, i + 640))
  const start = performance.now()
  const text = romanise(joinWords(session.finish()))
  waits.push(performance.now() - start)
  return text
})

const rate = (texts) => {
  const wrong = texts.reduce((sum, text, i) => sum + mistakes(right[i], words(text)), 0)
  return `${((100 * wrong) / right.flat().length).toFixed(1)}%`
}
const apple = existsSync(`${folder}/apple.txt`) ? lines(`${folder}/apple.txt`) : undefined
if (apple) assert.equal(apple.length, right.length, "apple.txt needs one line for each sentence")

ours.forEach((text, i) => console.log(`${i + 1}. ${text}${apple ? `\n   Apple: ${romanise(apple[i])}` : ""}`))
const middle = waits.sort((a, b) => a - b)[Math.floor(waits.length / 2)]
console.log(`
| | Words wrong (WER) | Wait after you stop | Download |
|---|---|---|---|
| Hinglish Dictate | ${rate(ours)} | ${middle.toFixed(0)} ms | ${megabytes([hindi])} MB |
| Apple dictation | ${apple ? rate(apple) : "not measured"} | not measured | none |`)
