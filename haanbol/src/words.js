// Words you want written your way, such as { chaiye: "chai" }. Whole words only, and a capital letter stays a capital letter.
export const applyWords = (text, words) =>
  text.replace(/[\p{L}\p{N}]+(?:['’-][\p{L}\p{N}]+)*/gu, (word) => {
    const key = word.toLowerCase()
    if (!Object.hasOwn(words, key)) return word
    const mine = words[key]
    return word[0] === key[0] ? mine : mine.charAt(0).toUpperCase() + mine.slice(1)
  })
