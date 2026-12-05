import type { MCSonucu } from './montecarlo'

export const COGUNLUK_ESIKLERI = [301, 360, 400] as const

export interface Dagilim {
  ortalama: number
  medyan: number
  /** %5 yüzdelik */
  alt: number
  /** %95 yüzdelik */
  ust: number
}

export interface PartiOzeti {
  id: string
  sandalye: Dagilim
  /** Toplam oy payı dağılımı (oran) */
  pay: Dagilim
  /** Barajı geçme olasılığı */
  pGecti: number
  /** En az bir sandalye alma olasılığı */
  pSandalye: number
}

export interface BlokOzeti {
  partiler: string[]
  sandalye: Dagilim
  /** P(sandalye ≥ eşik) — 301 salt çoğunluk, 360 referandum, 400 anayasa değişikliği */
  olasilik: Record<number, number>
}

function yuzdelik(sirali: ArrayLike<number>, q: number): number {
  const n = sirali.length
  if (n === 0) return NaN
  const h = (n - 1) * q
  const a = Math.floor(h)
  const b = Math.min(n - 1, a + 1)
  return sirali[a] + (sirali[b] - sirali[a]) * (h - a)
}

export function dagilim(degerler: Float64Array): Dagilim {
  const s = degerler.slice().sort()
  let t = 0
  for (const v of s) t += v
  return { ortalama: t / s.length, medyan: yuzdelik(s, 0.5), alt: yuzdelik(s, 0.05), ust: yuzdelik(s, 0.95) }
}

function sutun(m: ArrayLike<number>, tur: number, K: number, k: number, filtre?: Uint8Array): Float64Array {
  const out: number[] = []
  for (let s = 0; s < tur; s++) if (!filtre || filtre[s]) out.push(m[s * K + k])
  return Float64Array.from(out)
}

export function partiOzetleri(mc: MCSonucu): PartiOzeti[] {
  const K = mc.partiler.length
  return mc.partiler.map((id, k) => {
    let g = 0
    let v = 0
    for (let s = 0; s < mc.tur; s++) {
      g += mc.gecti[s * K + k]
      if (mc.sandalye[s * K + k] > 0) v++
    }
    return {
      id,
      sandalye: dagilim(sutun(mc.sandalye, mc.tur, K, k)),
      pay: dagilim(sutun(mc.toplamPay, mc.tur, K, k)),
      pGecti: g / mc.tur,
      pSandalye: v / mc.tur,
    }
  })
}

/** Bir parti grubunun (ittifak ya da kullanıcı tanımlı blok) toplam sandalye dağılımı. */
export function blokOzeti(mc: MCSonucu, partiler: string[], filtre?: Uint8Array): BlokOzeti {
  const K = mc.partiler.length
  const idx = partiler.map((id) => mc.partiler.indexOf(id)).filter((k) => k >= 0)
  const toplamlar: number[] = []
  for (let s = 0; s < mc.tur; s++) {
    if (filtre && !filtre[s]) continue
    let t = 0
    for (const k of idx) t += mc.sandalye[s * K + k]
    toplamlar.push(t)
  }
  const arr = Float64Array.from(toplamlar)
  const olasilik: Record<number, number> = {}
  for (const e of COGUNLUK_ESIKLERI) olasilik[e] = arr.length ? arr.filter((v) => v >= e).length / arr.length : NaN
  return { partiler, sandalye: dagilim(arr), olasilik }
}

export interface KosulluOzet {
  parti: string
  pGecti: number
  /** Parti barajı geçtiğinde blok sonucu (o durum hiç oluşmadıysa null) */
  gecerse: BlokOzeti | null
  gecmezse: BlokOzeti | null
}

/**
 * Baraj eşiğindeki bir partinin geçip geçmemesine göre blok sonucu.
 * Ör. "İYİ barajı geçerse Cumhur'un çoğunluk olasılığı".
 */
export function kosulluOzet(mc: MCSonucu, parti: string, blok: string[]): KosulluOzet {
  const K = mc.partiler.length
  const k = mc.partiler.indexOf(parti)
  const evet = new Uint8Array(mc.tur)
  const hayir = new Uint8Array(mc.tur)
  let n = 0
  for (let s = 0; s < mc.tur; s++) {
    if (mc.gecti[s * K + k]) {
      evet[s] = 1
      n++
    } else hayir[s] = 1
  }
  return {
    parti,
    pGecti: n / mc.tur,
    gecerse: n > 0 ? blokOzeti(mc, blok, evet) : null,
    gecmezse: n < mc.tur ? blokOzeti(mc, blok, hayir) : null,
  }
}

/** Barajı geçme olasılığı belirsiz olan (%5–95) partiler: koşullu sonuç gösterilmeye değer. */
export function barajdakiPartiler(mc: MCSonucu): string[] {
  return partiOzetleri(mc)
    .filter((o) => o.pGecti > 0.05 && o.pGecti < 0.95)
    .map((o) => o.id)
}
