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
 * alınır; Diğer yetmezse ek partiler Diğer'e sığacak kadar orantılı küçülür (v3). Anketlerde ölçülen partilerin
 * oyu değişmez, sayfadaki oranlar anket ortalamasıyla aynı kalır.
 */
export function senaryoHedefi(sn: IttifakSenaryosu): Record<string, number> {
  const h = { ...ANKET_ORTALAMASI }
  const kalan = varsayimlar.partiler.find((p) => p.taban.tur === 'kalan')?.id
  const ekler = varsayimlar.ekPartiler.filter((e) => sn.ekli.includes(e.id))
  if (!kalan || !ekler.length) return h
  // Onda bir puan biriminde tamsayıyla: toplam tam tutsun
  let diger = Math.round((h[kalan] ?? 0) * 10)
  let istenen = ekler.reduce((a, p) => a + Math.round(p.baslangic * 10), 0)
  for (const p of ekler) {
    const b = Math.round(p.baslangic * 10)
    const pay = istenen > diger ? Math.round((b * diger) / istenen) : b
    h[p.id] = pay / 10
    diger -= pay
    istenen -= b
  }
  h[kalan] = diger / 10
  return h
}
