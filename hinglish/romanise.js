// Hindi in English letters, the way people type it: "प्यार नहीं" becomes "pyar nahi", "स्विच" becomes "switch".
// Nothing here is a rule or a word list. train.py learned spelling.js from thousands of words that people typed:
// for a letter and the letters around it, the English letters they used.
import spelling from "./spelling.js" // not JSON: a worker in Safari can't import that

const table = spelling
const VIEWS = [
  [5, 5],
  [4, 4],
  [3, 3],
  [2, 3],
  [2, 2],
  [1, 2],
  [1, 1],
  [0, 1],
  [0, 0],
] // letters before and after, the widest first

function spell(word) {
  const letters = word.match(/[\u0915-\u0939]\u093c?|./gu) ?? []
  const padded = [..."^^^^^", ...letters, ..."$$$$$"]
  return letters
    .map((letter, n) => {
      const i = n + 5
      const keys = VIEWS.map(([before, after]) => `${padded.slice(i - before, i).join("")}|${letter}|${padded.slice(i + 1, i + 1 + after).join("")}`)
      return table[keys.find((key) => key in table) ?? ""] ?? ""
    })
    .join("")
}

export function romanise(text) {
  return text
    .normalize("NFC") // one way to write ज़, whichever way it came
    .replace(/[\u200c\u200d]/g, "")
    .replace(/\s*[।॥]/g, ".")
    .replace(/[०-९]/g, (digit) => String(digit.charCodeAt(0) - 0x0966))
    .replace(/[\u0900-\u097f]+/g, spell)
    .replace(/(^|[.?!]\s+|\n)([a-z])/g, (_, before, letter) => before + letter.toUpperCase())
}
