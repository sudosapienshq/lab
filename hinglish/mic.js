// Turns the microphone's sound into 16 kHz, and sends it on in pieces of 40 ms.
const RATE = 16000
const PIECE = 640

registerProcessor(
  "mic",
  class extends AudioWorkletProcessor {
    piece = new Float32Array(PIECE)
    filled = 0
    sum = 0
    count = 0
    phase = 0

    process([[sound]]) {
      for (const value of sound ?? []) {
        this.sum += value
        this.count++
        this.phase += RATE
        if (this.phase < sampleRate) continue
        this.phase -= sampleRate
        this.piece[this.filled++] = this.sum / this.count
        this.sum = this.count = 0
        if (this.filled < PIECE) continue
        this.port.postMessage(this.piece)
        this.filled = 0
      }
      return true
    }
  },
)
