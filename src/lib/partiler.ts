import type { EkParti, PartiTanimi } from '../engine/tipler'
import { varsayimlar } from '../engine/varsayimlar'

/** Projeksiyonun partileri (anket ortalamasındaki sırayla, "Diğer" sonda) */
export const partiler: PartiTanimi[] = varsayimlar.partiler
/** Simülasyonda isteğe bağlı eklenebilen partiler */
export const ekPartiler: EkParti[] = varsayimlar.ekPartiler
/** Ad ve renk araması için her iki listedeki partiler */
export const partiHaritasi: Record<string, PartiTanimi> = Object.fromEntries(
  [...partiler, ...ekPartiler].map((p) => [p.id, p]),
)
