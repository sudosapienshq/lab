import { isWord } from "../src/words.js"
import { getSpellings, removeSpelling, setSpelling } from "./spellings.js"

const form = document.querySelector("form")
const { from, to } = form.elements
const status = document.querySelector("[role=status]")
const list = document.querySelector("ul")

function draw() {
  const rows = Object.entries(getSpellings())
    .sort(([a], [b]) => a.localeCompare(b))
    .map(([heard, mine]) => {
      const row = document.createElement("li")
      const words = document.createElement("span")
      const wanted = document.createElement("b")
      wanted.textContent = mine
      words.append(heard, " becomes ", wanted)
      const remove = document.createElement("button")
      remove.className = "button"
      remove.textContent = "Remove"
      remove.ariaLabel = `Remove ${heard}`
      remove.addEventListener("click", () => {
        removeSpelling(heard)
        draw()
        status.textContent = `Removed "${heard}".`
        from.focus() // the button that had the focus is gone
      })
      row.append(words, remove)
      return row
    })
  list.replaceChildren(...rows)
  document.querySelector(".empty").hidden = rows.length > 0
}

form.addEventListener("input", () => from.setCustomValidity(""))
form.addEventListener("submit", (event) => {
  event.preventDefault()
  const heard = from.value.trim()
  const mine = to.value.trim()
  if (!isWord(heard)) from.setCustomValidity("Write one word in English letters, without spaces.")
  else if (!mine || mine === heard.toLowerCase()) from.setCustomValidity("Write a different spelling in the second box.")
  if (!form.reportValidity()) return

  setSpelling(heard, mine)
  draw()
  status.textContent = `Saved. "${heard}" is now "${mine}".`
  form.reset()
  from.focus()
})

addEventListener("storage", draw) // another settings tab changed the list
draw()
