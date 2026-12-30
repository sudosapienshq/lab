export interface Pack {
  file: string
  bytes: number
}
export const hindi: Pack
export const english: Pack
export const voice: Pack
export const language: Pack
export const first: Pack[]
export function address(pack: Pack): string
export function megabytes(packs: Pack[]): number
export function saved(packs: Pack[]): Promise<boolean>
export function get(pack: Pack, onBytes: (count: number) => void): Promise<Uint8Array<ArrayBuffer>>
