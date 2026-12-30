import assert from "node:assert/strict"
import { test } from "node:test"

import { romanise } from "./romanise.js"

test("writes Hindi the way people type it", () => {
  const cases = {
    "मुझे प्यार नहीं है।": "Mujhe pyar nahi hai.",
    "मतलब समझना करना": "Matlab samajhna karna",
    "स्विच मीटिंग फोन प्लीज": "Switch meeting phone please",
    "कल meeting है. आज नहीं.": "Kal meeting hai. Aaj nahi.",
    "१५": "15",
  }
  for (const [hindi, latin] of Object.entries(cases)) assert.equal(romanise(hindi), latin)
})

test("leaves English alone", () => assert.equal(romanise("Send me the v2 file."), "Send me the v2 file."))

test("leaves no Devanagari, whatever comes in", () => {
  const every = Array.from({ length: 128 }, (_, i) => String.fromCharCode(0x0900 + i))
  assert.doesNotMatch(romanise([...every, every.join(""), "ज़ ज़ क्‍ष"].join(" ")), /[\u0900-\u097f]/)
})
