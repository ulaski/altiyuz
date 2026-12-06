import ozet from '../../data/anketler/ozet.json'
import type { IttifakSenaryosu } from '../engine/tipler'
import { varsayimlar } from '../engine/varsayimlar'

/**
 * Güncel anket ortalaması (yurt içi geçerli oy, %). pipeline/scripts/anket/anket.py üretir;
 * derlemeye gömülüdür, böylece projeksiyon ilk boyamada senkron hesaplanır.
 */
export const ANKET_ORTALAMASI: Record<string, number> = ozet.ortalama
/** Ortalamanın istatistik belirsizliği (SD, puan); Monte Carlo'da tarihsel anket hatasına eklenir */
const ANKET_SD_HAM: Record<string, number> = ozet.sd
/** Ortalamanın hesaplandığı gün */
export const ANKET_TARIHI: string = ozet.tarih

/**
 * Monte Carlo'ya giden belirsizlikler: anket ortalamasınınki, anketlerde ölçülmeyen ek partiler için
 * varsayımlardaki `sd`.
 */
export const ANKET_SD: Record<string, number> = {
  ...Object.fromEntries(varsayimlar.ekPartiler.filter((p) => p.sd !== undefined).map((p) => [p.id, p.sd!])),
  ...ANKET_SD_HAM,
}

/** Projeksiyonun ittifak senaryoları; ilki varsayılan */
export const SENARYOLAR: IttifakSenaryosu[] = varsayimlar.senaryolar
export const VARSAYILAN_SENARYO = SENARYOLAR[0].id

export function senaryoBul(id: string): IttifakSenaryosu {
  return SENARYOLAR.find((s) => s.id === id) ?? SENARYOLAR[0]
}

/**
 * Senaryonun oyları: anket ortalaması, ek partiler `baslangic` oyuyla. Ek partilerin oyu "Diğer"den
 * alınır; yetmezse bütün oylar toplam 100'e ölçeklenir.
 */
export function senaryoHedefi(sn: IttifakSenaryosu): Record<string, number> {
  const h = { ...ANKET_ORTALAMASI }
  const kalan = varsayimlar.partiler.find((p) => p.taban.tur === 'kalan')?.id
  for (const id of sn.ekli) {
    const p = varsayimlar.ekPartiler.find((e) => e.id === id)
    if (!p) continue
    const diger = kalan ? (h[kalan] ?? 0) : 0
    if (kalan) h[kalan] = Math.round((diger - Math.min(diger, p.baslangic)) * 10) / 10
    h[id] = p.baslangic
  }
  const t = Object.values(h).reduce((a, b) => a + b, 0)
  if (t > 100.05) for (const k of Object.keys(h)) h[k] = Math.round((h[k] * 1000) / t) / 10
  return h
}
