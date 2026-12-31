// Puts the extension and the files it shares with the mic in haanbol/dist, ready for Chrome. The folders keep their places, so no import changes.
import { cp, rm } from "node:fs/promises"

const lab = new URL("../../", import.meta.url)
const dist = new URL("haanbol/dist/", lab)
const files = [
  "haanbol/src",
  "haanbol/demo/outfit.woff2",
  ...["background.js", "icon.png", "offscreen.html", "offscreen.js", "pages.css", "settings.css", "settings.html", "settings.js", "spellings.js", "welcome.css", "welcome.html", "welcome.js"].map((file) => `haanbol/extension/${file}`),
  ...["engine.js", "mic.js", "models.js", "romanise.js", "spelling.json", "tinyasr-LICENSE.txt", "tinyasr-relaxed.wasm", "tinyasr.wasm", "worker.js"].map((file) => `hinglish/${file}`),
  "LICENSE",
]

await rm(dist, { recursive: true, force: true })
await Promise.all(files.map((file) => cp(new URL(file, lab), new URL(file, dist), { recursive: true })))
await cp(new URL("manifest.json", import.meta.url), new URL("manifest.json", dist))
console.log("Built haanbol/dist. In Chrome: chrome://extensions, Developer mode, Load unpacked, then pick that folder.")
