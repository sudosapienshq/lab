export interface Word {
  text: string
  join?: boolean // no space before it
}
export interface Session {
  push(pcm: Float32Array): { words: Word[]; draft: Word[]; changed: boolean } // draft words can still change
  finish(): Word[]
}
export interface Engine {
  has(lang: string): boolean
  addModel(lang: string, bytes: Uint8Array): void
  addLanguageDetector(bytes: Uint8Array): void
  detect(pcm: Float32Array, candidates: string): { lang: string; p: number } | undefined
  listen(lang: string): Session
  transcribe(lang: string, pcm: Float32Array): Word[]
}
export const RATE: 16000
export function createEngine(wasm: BufferSource, vad: Uint8Array): Promise<Engine>
export function joinWords(words: Word[]): string
