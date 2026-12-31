import assert from "node:assert/strict"
import { test } from "node:test"

import { applyWords } from "../src/words.js"

test("writes your words your way, and leaves longer words alone", () => {
  assert.equal(applyWords("Chaiye lao, rakes. Chaiyewala constructor", { chaiye: "chai", rakes: "Rakesh" }), "Chai lao, Rakesh. Chaiyewala constructor")
})
