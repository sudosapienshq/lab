// What you send to the worker. `wasm` lists full URLs, the fastest file first. `pcm` is mono sound at 16 kHz, as mic.js sends it.
export type Ask = { type: "load"; wasm: string[] } | { type: "start" | "stop" | "english" } | { type: "audio"; pcm: Float32Array<ArrayBuffer> }
// What it sends back. `draft` can still change. `offerEnglish` means it heard plain English: send "english" to write it again with that model.
export type Answer =
  | { type: "progress"; part: number }
  | { type: "ready" }
  | { type: "live"; text: string; draft: string }
  | { type: "done"; text: string; offerEnglish: boolean }
  | { type: "error"; during: Ask["type"]; message: string }
