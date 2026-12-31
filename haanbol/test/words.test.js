import assert from "node:assert/strict"
import { test } from "node:test"

import { applyWords, isWord } from "../src/words.js"

test("writes your words your way, and leaves longer words alone", () => {
  assert.equal(applyWords("Chaiye lao, rakes. Chaiyewala constructor", { chaiye: "chai", rakes: "Rakesh" }), "Chai lao, Rakesh. Chaiyewala constructor")
})

test("yar is always yaar, but pyar and yaari are not touched", () => {
  assert.equal(applyWords("Yar, sun yar! Pyar hai yaari nahi.", { yar: "yaar" }), "Yaar, sun yaar! Pyar hai yaari nahi.")
})

test("knows one word from two, or none", () => {
  for (const text of ["yar", "don't", "5g"]) assert.ok(isWord(text), text)
  for (const text of ["", " ", "arre yar", "yar!", "__proto__"]) assert.ok(!isWord(text), text)
})
