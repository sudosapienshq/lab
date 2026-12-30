// The model files, from tinyasr's page on Hugging Face at one fixed version. They stay in the browser's cache after the first download.
const HOME = "https://huggingface.co/TelegramMessenger/TinyASR/resolve/0b8ad96c026b90e3d47e20fa2b3d7b0c87a68239/models/"

export const hindi = { file: "hi-mr-ur.tzf.gz", bytes: 31845582 }
export const english = { file: "en-ru-uk.tzf.gz", bytes: 33400935 }
export const voice = { file: "silero_vad.onnx.gz", bytes: 1936861 } // hears where speech starts and stops
export const language = { file: "tinylid.bin.gz", bytes: 3877996 }
export const first = [hindi, voice, language]

export const address = (pack) => HOME + pack.file
export const megabytes = (packs) => Math.round(packs.reduce((sum, p) => sum + p.bytes, 0) / 1e6)

const open = () => caches.open("dictate-models")
export const saved = async (packs) => {
  const cache = await open()
  return (await Promise.all(packs.map((p) => cache.match(address(p))))).every(Boolean)
}

// The unpacked file. `onBytes` hears about each piece that arrives from the network.
export async function get(pack, onBytes) {
  const { file, bytes } = pack
  const cache = await open()
  let packed = await (await cache.match(address(pack)))?.blob()
  if (!packed) {
    const response = await fetch(address(pack))
    if (!response.ok || !response.body) throw new Error(`${file}: ${response.status}`)
    const parts = []
    const reader = response.body.getReader()
    for (let part; !(part = await reader.read()).done;) {
      parts.push(part.value)
      onBytes(part.value.length)
    }
    packed = new Blob(parts)
    if (packed.size !== bytes) throw new Error(`${file}: the download stopped early`)
    await cache.put(address(pack), new Response(packed)).catch(() => {}) // a full disk: it works now, and downloads again next time
  }
  return new Uint8Array(await new Response(packed.stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer())
}
