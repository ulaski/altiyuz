import type { PartiTanimi } from '../engine/tipler'
import { varsayimlar } from '../engine/varsayimlar'

export const partiler: PartiTanimi[] = varsayimlar.partiler
export const partiHaritasi: Record<string, PartiTanimi> = Object.fromEntries(partiler.map((p) => [p.id, p]))
