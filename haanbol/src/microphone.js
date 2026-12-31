// Opens the microphone and hands over its sound in pieces of 40 ms. Returns what closes it.
const WORKLET = new URL("../../hinglish/mic.js", import.meta.url).href

const REASONS = {
  NotAllowedError: "The microphone is blocked. Allow it for this site in your browser's settings.",
  NotFoundError: "No microphone found. Connect one and press again.",
}

export async function openMicrophone(onSound, onEnd) {
  const audio = new AudioContext() // at the device's own rate: some give silence at 16 kHz
  let stream
  const close = () => {
    stream?.getTracks().forEach((track) => track.stop())
    audio.close()
  }
  try {
    // The model learned from plain recordings, so the browser's cleaning is off.
    stream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: false, noiseSuppression: false } })
    await audio.audioWorklet.addModule(WORKLET)
    await audio.resume()
  } catch (error) {
    close()
    throw new Error(REASONS[error.name] ?? "The microphone did not start. Close other apps that use it and press again.", { cause: error })
  }
  const node = new AudioWorkletNode(audio, "mic")
  node.port.onmessage = ({ data }) => onSound(data)
  audio.createMediaStreamSource(stream).connect(node)
  stream.getAudioTracks()[0].addEventListener("ended", onEnd) // unplugged, or taken by a call
  return close
}
