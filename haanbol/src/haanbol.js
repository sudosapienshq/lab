// <haan-bol for="message"></haan-bol>: a mic button that types Hinglish into the text box with that id.
import { showBubble } from "./bubble.js"
import * as ears from "./ears.js"
import { insertText } from "./insert.js"
import { createTalk } from "./talk.js"

const template = document.createElement("template")
template.innerHTML = `
  <button type="button" aria-label="Speak in Hinglish" aria-pressed="false" part="button">
    <svg viewBox="0 0 24 24" aria-hidden="true">
      <g class="mic"><rect x="9" y="3" width="6" height="11" rx="3" /><path d="M5.5 11.5a6.5 6.5 0 0 0 13 0M12 18v3" /></g>
      <rect class="stop" x="7" y="7" width="10" height="10" rx="2" />
    </svg>
  </button>`

const style = new CSSStyleSheet()
style.replaceSync(`
  :host { display: inline-block; --haanbol-color: #e06a43; --haanbol-ink: #1f1c18; --haanbol-size: 2.75rem; }
  :host([hidden]) { display: none; }
  button {
    display: grid; place-items: center; width: var(--haanbol-size); aspect-ratio: 1; padding: 0; border: 0; border-radius: 50%;
    background: var(--haanbol-color); color: var(--haanbol-ink); cursor: pointer; touch-action: manipulation; transition: scale 140ms ease-out;
  }
  button:active { scale: 0.95; }
  button:focus-visible { outline: 3px solid var(--haanbol-ink); outline-offset: 2px; }
  svg { width: 50%; fill: none; stroke: currentColor; stroke-width: 2.2; stroke-linecap: round; stroke-linejoin: round; }
  .stop { display: none; fill: currentColor; }
  [data-state="listening"] .mic { display: none; }
  [data-state="listening"] .stop { display: block; }
  [data-state="busy"] { cursor: progress; }
  [data-state="busy"] svg { opacity: 0.45; }
  @media (prefers-reduced-motion: no-preference) {
    [data-state="listening"] { animation: listen 1.4s ease-out infinite; }
  }
  @keyframes listen {
    from { box-shadow: 0 0 0 0 var(--haanbol-color); }
    to { box-shadow: 0 0 0 0.75rem transparent; }
  }
`)

export class HaanBol extends HTMLElement {
  words = {} // your spellings: { chaiye: "chai" }

  #button
  #talk = createTalk({
    ears,
    show: (view) => this.#show(view),
    write: (text) => this.#write(text),
    words: () => this.words,
  })

  constructor() {
    super()
    const root = this.attachShadow({ mode: "open" })
    root.adoptedStyleSheets = [style]
    root.append(template.content.cloneNode(true))
    this.#button = root.querySelector("button")
    this.#button.addEventListener("click", () => this.#talk.press())
  }

  disconnectedCallback() {
    if (this.#talk.state === "listening") this.#talk.press()
  }

  #show(view) {
    this.#button.dataset.state = view.state
    this.#button.ariaPressed = String(view.state === "listening")
    showBubble(view, this)
  }

  // The page hears about the text first. When it calls preventDefault(), it takes the text and we type nothing.
  #write(text) {
    const mine = this.dispatchEvent(new CustomEvent("haanbol", { detail: { text }, bubbles: true, composed: true, cancelable: true }))
    if (!mine) return true
    const field = this.getRootNode().getElementById(this.getAttribute("for"))
    return Boolean(field) && insertText(text, field)
  }
}

customElements.define("haan-bol", HaanBol)
