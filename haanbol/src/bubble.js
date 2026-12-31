// The note above the mic or the text box: what is going on, and your words while you talk. An empty view takes it away.
// The extension sends this function into other pages, so it must not use anything outside itself.
export function showBubble({ state, note = "", words = "", draft = "" }, near = document.activeElement) {
  let host = document.querySelector("haan-bol-bubble")
  if (!note && !words && !draft) return host?.remove()

  if (!host) {
    host = document.createElement("haan-bol-bubble")
    host.popover = "manual" // the top layer, so no page can cover it or cut it off
    const root = host.attachShadow({ mode: "open" })
    const style = new CSSStyleSheet() // a page's security policy can block a style tag, but not this
    style.replaceSync(`
      /* Many sites reset every element with "*", which beats :host. So the looks are on the card inside. */
      :host { position: fixed !important; inset: auto; width: max-content; margin: 0 !important; border: 0 !important; padding: 0 !important; background: none !important; overflow: visible !important; }
      div {
        box-sizing: border-box; width: max-content; max-width: min(22rem, calc(100vw - 1rem)); border-radius: 14px; padding: 0.75rem 1rem;
        background: #1f1c18; color: #faf6ed; font: 500 0.9375rem/1.45 system-ui, sans-serif; text-align: start;
        box-shadow: 0 6px 24px rgb(31 28 24 / 0.22);
      }
      p { margin: 0; }
      p:empty { display: none; }
      .words { display: flex; flex-direction: column-reverse; max-height: 7.25em; overflow: hidden; font-size: 1.0625rem; user-select: text; }
      .draft { opacity: 0.65; }
    `)
    root.adoptedStyleSheets = [style]
    const status = document.createElement("p")
    status.role = "status"
    const live = document.createElement("p")
    live.className = "words"
    const line = document.createElement("span")
    const later = document.createElement("span")
    later.className = "draft"
    line.append("", later)
    live.append(line)
    const card = document.createElement("div")
    card.append(status, live)
    root.append(card)
    host.addEventListener("click", () => getSelection().isCollapsed && host.remove())
    document.body.append(host)
    host.showPopover()
  }

  const [status, live] = host.shadowRoot.firstElementChild.children
  const [line] = live.children
  status.textContent = note
  line.firstChild.data = words
  line.lastChild.textContent = draft
  live.hidden = !words && !draft

  // Above what it belongs to, or below when there is no room. With nothing to point at, it sits at the bottom of the window.
  const box = near && near !== document.body ? near.getBoundingClientRect() : { left: innerWidth / 2 - host.offsetWidth / 2, top: innerHeight, bottom: innerHeight }
  const above = box.top - host.offsetHeight - 10
  host.style.left = `${Math.max(8, Math.min(box.left, innerWidth - host.offsetWidth - 8))}px`
  host.style.top = `${Math.max(8, above >= 8 ? above : Math.min(box.bottom + 10, innerHeight - host.offsetHeight - 8))}px`

  clearTimeout(host.leaving)
  if (state === "idle" && !words) host.leaving = setTimeout(() => host.remove(), 6000)
}
