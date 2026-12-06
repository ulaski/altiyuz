/**
 * Projeksiyon girdisinin kurulumu: ittifak senaryosundan motorun `Senaryo`suna. Runes kullanmaz; hem uygulama
 * (`durum.svelte.ts`) hem de Node'da çalışan geçmiş kaydı betiği (`pipeline/scripts/gecmis.mjs`) bunu kullanır,
 * böylece kayıttaki sayılar ekrandakilerle aynı hesaptan gelir.
 */
import type { MCSecenekleri } from '../engine/montecarlo'
import type { IttifakTanimi, Senaryo } from '../engine/tipler'
import { varsayimlar } from '../engine/varsayimlar'
import { ekPartiler, partiler } from './partiler'
import { ANKET_SD, VARSAYILAN_SENARYO, senaryoBul, senaryoHedefi } from './varsayilanSenaryo'

export interface SimDurumu {
  hedef: Record<string, number>
  /** "Parti ekle" ile etkinleştirilen ek partiler, eklenme sırasıyla */
  ekli: string[]
  ittifaklar: IttifakTanimi[]
  baraj: number
  sapma: boolean
  /** Yurt içi ulusal katılım, yüzde; null: her bölgenin 2023 katılımı */
  katilim: number | null
}

export const PROJEKSIYON_TUR = 5000

/** Senaryonun simülasyon karşılığı: kullanıcı simülasyonu bununla başlar, projeksiyon bununla hesaplanır */
export function varsayilanSim(senaryoId: string = VARSAYILAN_SENARYO): SimDurumu {
  const sn = senaryoBul(senaryoId)
  return {
    hedef: senaryoHedefi(sn),
    ekli: [...sn.ekli],
    ittifaklar: sn.ittifaklar.map((i) => ({ ...i, partiler: [...i.partiler] })),
    baraj: varsayimlar.baraj,
    sapma: false,
    katilim: null,
  }
}

/** Senaryodaki partiler: projeksiyon partileri, eklenen ek partiler ve en sonda "Diğer" */
export function simPartileri(s: Pick<SimDurumu, 'ekli'>) {
  const kalan = partiler.filter((p) => p.taban.tur === 'kalan')
  const ek = s.ekli.map((id) => ekPartiler.find((p) => p.id === id)).filter((p) => p !== undefined)
  return [...partiler.filter((p) => p.taban.tur !== 'kalan'), ...ek, ...kalan]
}

export function senaryoOlustur(s: SimDurumu): Senaryo {
  return {
    partiler: simPartileri(s),
    ittifaklar: s.ittifaklar.filter((i) => i.partiler.length > 0),
    baraj: s.baraj,
    hedef: s.hedef,
    ...(s.katilim === null ? {} : { katilim: s.katilim }),
  }
}

/** Resmî projeksiyonun bir senaryo için motor girdisi (senaryo ve Monte Carlo seçenekleri) */
export function projeksiyonGirdisi(senaryoId: string): { senaryo: Senaryo; secenek: Omit<MCSecenekleri, 'ilerleme'> } {
  return { senaryo: senaryoOlustur(varsayilanSim(senaryoId)), secenek: { tur: PROJEKSIYON_TUR, anketSd: ANKET_SD } }
}
