/**
 * Monte Carlo sonucunun bileşenlere hazır özeti ve projeksiyonun önceden hesaplanmış dosyası.
 *
 * Projeksiyon (varsayılan senaryolar, sabit tohum) her ziyaretçide aynı sonucu verir; bu yüzden üretim derlemesinde
 * bir kez hesaplanır (`pipeline/scripts/projeksiyon.mjs` → dist/data/projeksiyon-<senaryo>.json) ve sayfa açılır
 * açılmaz gösterilir. Dosyada turların ham dizileri yok, yalnız özet ve arayüzün okuduğu bölge dizileri var.
 */
import type { MCSonucu } from '../engine/montecarlo'
import { blokOzeti, partiOzetleri, type BlokOzeti, type PartiOzeti } from '../engine/ozet'
import type { IttifakTanimi } from '../engine/tipler'
import { partiHaritasi } from './partiler'

/** Arayüzün okuduğu MC alanları (tur başına ham diziler hariç) */
export type MCOzeti = Pick<
  MCSonucu,
  'partiler' | 'tur' | 'bolgeOrtSandalye' | 'bolgePayOrtanca' | 'bolgePayAlt' | 'bolgePayUst' | 'uzlasiSandalye' | 'uzlasiBolgeSandalye'
>

/** Bir senaryonun Monte Carlo'dan türetilmiş, bileşenlere hazır özeti. */
export interface Ozet {
  mc: MCOzeti
  partiler: PartiOzeti[]
  /** Çoğunluk için değerlendirilen bloklar (ittifaklar ve ittifaksız partiler), medyana göre sıralı */
  bloklar: (BlokOzeti & { id: string; ad: string })[]
}

export function ozetle(mc: MCSonucu, ittifaklar: IttifakTanimi[]): Ozet {
  const po = partiOzetleri(mc)
  const dolu = ittifaklar.filter((i) => i.partiler.length > 0)
  const ittifakli = new Set(dolu.flatMap((i) => i.partiler))
  const bloklar = [
    ...dolu.map((i) => ({ id: i.id, ad: i.ad, ...blokOzeti(mc, i.partiler) })),
    ...po
      .filter((p) => !ittifakli.has(p.id) && p.sandalye.ust > 0)
      .map((p) => ({ id: p.id, ad: partiHaritasi[p.id]?.ad ?? p.id, ...blokOzeti(mc, [p.id]) })),
  ].sort((a, b) => b.sandalye.medyan - a.sandalye.medyan)
  return { mc, partiler: po, bloklar }
}

// ---------- Önceden hesaplanmış projeksiyon dosyası ----------

export const ON_HESAP_SURUMU = 1

export interface OnHesapDosyasi {
  surum: typeof ON_HESAP_SURUMU
  /** Hesabın girdisi (senaryo ve MC seçenekleri); sayfadaki girdiyle aynı değilse dosya kullanılmaz */
  girdi: string
  ozet: {
    mc: {
      partiler: string[]
      tur: number
      bolgeOrtSandalye: number[]
      bolgePayOrtanca: number[]
      bolgePayAlt: number[]
      bolgePayUst: number[]
      uzlasiSandalye: number[]
      uzlasiBolgeSandalye: number[]
    }
    partiler: PartiOzeti[]
    bloklar: Ozet['bloklar']
  }
}

/** Float32 değerin kayıpsız en kısa yazımı (9 anlamlı basamak her Float32'yi geri verir) */
const f32 = (a: Float32Array) => Array.from(a, (v) => (v === 0 ? 0 : +v.toPrecision(9)))

export function onHesapPaketle(ozet: Ozet, girdi: string): OnHesapDosyasi {
  const m = ozet.mc
  return {
    surum: ON_HESAP_SURUMU,
    girdi,
    ozet: {
      mc: {
        partiler: m.partiler,
        tur: m.tur,
        bolgeOrtSandalye: f32(m.bolgeOrtSandalye),
        bolgePayOrtanca: f32(m.bolgePayOrtanca),
        bolgePayAlt: f32(m.bolgePayAlt),
        bolgePayUst: f32(m.bolgePayUst),
        uzlasiSandalye: Array.from(m.uzlasiSandalye),
        uzlasiBolgeSandalye: Array.from(m.uzlasiBolgeSandalye),
      },
      partiler: ozet.partiler,
      bloklar: ozet.bloklar,
    },
  }
}

/** Dosyayı özete çevirir; sürüm ya da girdi tutmuyorsa null (çağıran tarayıcıda hesaplar) */
export function onHesapAc(d: OnHesapDosyasi, girdi: string): Ozet | null {
  if (d?.surum !== ON_HESAP_SURUMU || d.girdi !== girdi) return null
  const m = d.ozet.mc
  return {
    mc: {
      partiler: m.partiler,
      tur: m.tur,
      bolgeOrtSandalye: Float32Array.from(m.bolgeOrtSandalye),
      bolgePayOrtanca: Float32Array.from(m.bolgePayOrtanca),
      bolgePayAlt: Float32Array.from(m.bolgePayAlt),
      bolgePayUst: Float32Array.from(m.bolgePayUst),
      uzlasiSandalye: Int16Array.from(m.uzlasiSandalye),
      uzlasiBolgeSandalye: Uint8Array.from(m.uzlasiBolgeSandalye),
    },
    partiler: d.ozet.partiler,
    bloklar: d.ozet.bloklar,
  }
}
