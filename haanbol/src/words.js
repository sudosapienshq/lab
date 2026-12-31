// Words you want written your way, such as { chaiye: "chai" }. Whole words only, and a capital letter stays a capital letter.
const WORD = /[\p{L}\p{N}]+(?:['’-][\p{L}\p{N}]+)*/gu

export const isWord = (text) => text !== "" && text.replace(WORD, "") === ""

export const applyWords = (text, words) =>
  text.replace(WORD, (word) => {
    const key = word.toLowerCase()
    if (!Object.hasOwn(words, key)) return word
    const mine = words[key]
    return word[0] === key[0] ? mine : mine.charAt(0).toUpperCase() + mine.slice(1)
  })
