import ozet from '../../data/anketler/ozet.json'
import type { Senaryo } from '../engine/tipler'
import { varsayimlar } from '../engine/varsayimlar'

/**
 * Güncel anket ortalaması (yurt içi geçerli oy, %). pipeline/scripts/anket/anket.py üretir;
 * derlemeye gömülüdür, böylece projeksiyon ilk boyamada senkron hesaplanır.
 */
export const ANKET_ORTALAMASI: Record<string, number> = ozet.ortalama
/** Ortalamanın istatistik belirsizliği (SD, puan); Monte Carlo'da tarihsel anket hatasına eklenir */
export const ANKET_SD: Record<string, number> = ozet.sd
/** Ortalamanın hesaplandığı gün */
export const ANKET_TARIHI: string = ozet.tarih

export function varsayilanSenaryo(hedef: Record<string, number> = ANKET_ORTALAMASI): Senaryo {
  return {
    partiler: varsayimlar.partiler,
    ittifaklar: varsayimlar.ittifaklar,
    baraj: varsayimlar.baraj,
    hedef,
  }
}
