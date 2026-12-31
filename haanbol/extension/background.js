// Passes messages between the page you are on and the hidden page that listens. It keeps no state, because Chrome stops it whenever it likes.
import { showBubble } from "../src/bubble.js"
import { insertText } from "../src/insert.js"

const WELCOME = "haanbol/extension/welcome.html"
let opening

async function openEars() {
  if (await chrome.offscreen.hasDocument()) return
  opening ??= chrome.offscreen
    .createDocument({ url: "haanbol/extension/offscreen.html", reasons: ["USER_MEDIA"], justification: "Listens to your microphone while you dictate." })
    .finally(() => (opening = undefined))
  await opening
}

chrome.action.onClicked.addListener(async (tab) => {
  await openEars()
  const ready = await chrome.runtime.sendMessage({ press: tab.id })
  if (!ready) chrome.tabs.create({ url: WELCOME })
})

chrome.runtime.onInstalled.addListener(({ reason }) => {
  if (reason === "install") chrome.tabs.create({ url: WELCOME })
})

chrome.runtime.onMessage.addListener(({ tabId, view, text }, _sender, reply) => {
  if (view) chrome.action.setBadgeText({ text: view.state === "listening" ? "REC" : "" })
  const job = view ? { func: showBubble, args: [view] } : { func: insertText, args: [text] }
  chrome.scripting.executeScript({ target: { tabId }, ...job }).then(
    ([{ result }]) => reply(Boolean(result)),
    () => reply(false), // Chrome's own pages, or a tab that is gone
  )
  return true // the answer comes later
})
