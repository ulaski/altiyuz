import type { Senaryo } from '../engine/tipler'
import { varsayimlar } from '../engine/varsayimlar'

/**
 * GEÇİCİ: 5 Aralık 2026 anket ortalaması (docs/arastirma/anket-raporu.md).
 * Faz 4'te public/data/anketler.json'dan gelen güncel ortalamayla değiştirilecek.
 */
export const GECICI_ANKET_ORTALAMASI: Record<string, number> = {
  akp: 29.9, yep: 23.5, dem: 9.2, mhp: 7.6, iyi: 7.6, chp: 6.4,
  zafer: 3.9, anahtar: 3.4, yrp: 2.9, tip: 1.6, bbp: 1.0, diger: 3.0,
}

export function varsayilanSenaryo(hedef: Record<string, number> = GECICI_ANKET_ORTALAMASI): Senaryo {
  return {
    partiler: varsayimlar.partiler,
    ittifaklar: varsayimlar.ittifaklar,
    baraj: varsayimlar.baraj,
    hedef,
  }
}
