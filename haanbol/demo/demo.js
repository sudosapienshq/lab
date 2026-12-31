// Three fake apps with one trick: what you send joins the list, and someone unhelpful answers.
for (const form of document.querySelectorAll("form")) {
  const list = form.querySelector("ol")
  const text = form.querySelector("textarea")
  const replies = JSON.parse(form.dataset.replies)
  let sent = 0

  const add = (words, mine) => {
    const line = document.createElement("li")
    line.textContent = words
    line.classList.toggle("mine", mine)
    list.append(line)
    list.scrollTop = list.scrollHeight
  }

  form.addEventListener("submit", (event) => {
    event.preventDefault()
    add(text.value.trim(), true)
    text.value = ""
    const reply = replies[sent++ % replies.length]
    setTimeout(() => add(reply, false), 900)
  })
}
