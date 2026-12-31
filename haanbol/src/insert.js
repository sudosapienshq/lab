// Types text at the cursor, as a person would, so undo works and React notices. Returns false when there is nowhere to type.
// The extension sends this function into other pages, so it must not use anything outside itself.
export function insertText(text, field) {
  if (!field) {
    field = document.activeElement
    while (field?.shadowRoot?.activeElement) field = field.shadowRoot.activeElement
  }
  const plain = ["text", "search", "textarea"].includes(field?.type) // never a password box
  if (!field || field.disabled || field.readOnly || !(plain || field.isContentEditable)) return false

  field.focus()
  let before
  if (plain) {
    if (!field.selectionEnd) field.setSelectionRange(field.value.length, field.value.length) // nobody clicked in it yet, so add to the end
    before = field.value.slice(0, field.selectionStart)
  } else {
    const range = getSelection().getRangeAt(0).cloneRange()
    range.setStart(field, 0)
    before = range.toString()
  }
  const typed = /\S$/.test(before) ? ` ${text}` : text
  // Deprecated, and still the only call that keeps the undo history.
  if (document.execCommand("insertText", false, typed)) return true
  if (!plain) return false
  field.setRangeText(typed, field.selectionStart, field.selectionEnd, "end")
  field.dispatchEvent(new InputEvent("input", { bubbles: true, inputType: "insertText", data: typed }))
  return true
}
