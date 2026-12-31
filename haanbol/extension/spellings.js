// The person's own spellings, such as { yar: "yaar" }. Every page of the extension sees the same list.
// They are in localStorage because the hidden page can't use chrome.storage, and this needs no permission.
const KEY = "spellings"
const save = (all) => localStorage.setItem(KEY, JSON.stringify(all))

export const getSpellings = () => JSON.parse(localStorage.getItem(KEY) ?? "{}")
export const setSpelling = (from, to) => save({ ...getSpellings(), [from.toLowerCase()]: to })
export function removeSpelling(from) {
  const { [from]: _, ...rest } = getSpellings()
  save(rest)
}
