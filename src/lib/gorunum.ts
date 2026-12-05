/**
 * Bileşenler için türetilmiş görünüm verileri: meclis dilimleri, parti satırları, harita renkleri.
 */
import type { MCSonucu } from '../engine/montecarlo'
import type { ProjeksiyonSonucu } from '../engine/projeksiyon'
import type { IttifakTanimi } from '../engine/tipler'
import type { Ozet } from './durum.svelte'
import { partiHaritasi } from './partiler'

/** Turlar boyunca ortalama sandalyeyi en büyük kalan yöntemiyle tam 600'e yuvarlar. */
export function ortalamaSandalye(mc: MCSonucu): Record<string, number> {
  const K = mc.partiler.length
  const ort = new Float64Array(K)
  for (let s = 0; s < mc.tur; s++) for (let k = 0; k < K; k++) ort[k] += mc.sandalye[s * K + k]
  for (let k = 0; k < K; k++) ort[k] /= mc.tur
  const taban = Array.from(ort, Math.floor)
  let kalan = 600 - taban.reduce((a, b) => a + b, 0)
  const sira = [...ort.keys()].sort((a, b) => ort[b] - Math.floor(ort[b]) - (ort[a] - Math.floor(ort[a])))
  for (const k of sira) {
    if (kalan <= 0) break
    taban[k]++
    kalan--
  }
  return Object.fromEntries(mc.partiler.map((id, k) => [id, taban[k]]))
}

export function merkezSandalye(m: ProjeksiyonSonucu): Record<string, number> {
  return Object.fromEntries(m.partiler.map((id, k) => [id, m.sandalye[k]]))
}

/**
 * Meclis sırası: bloklar (ittifaklar, sonra ittifaksız partiler) sandalyeye göre büyükten küçüğe,
 * blok içinde partiler sandalyeye göre. Sıra veriden gelir, hiçbir parti elle öne alınmaz.
 */
export function meclisSirasi(sandalye: Record<string, number>, ittifaklar: IttifakTanimi[]): string[] {
  const dolu = ittifaklar.filter((i) => i.partiler.length)
  const ittifakli = new Set(dolu.flatMap((i) => i.partiler))
  const gruplar: string[][] = [
    ...dolu.map((i) => [...i.partiler]),
    ...Object.keys(sandalye).filter((p) => !ittifakli.has(p)).map((p) => [p]),
  ]
  const top = (g: string[]) => g.reduce((t, p) => t + (sandalye[p] ?? 0), 0)
  gruplar.sort((a, b) => top(b) - top(a))
  return gruplar.flatMap((g) => g.sort((a, b) => (sandalye[b] ?? 0) - (sandalye[a] ?? 0)))
}

export function meclisDilimleri(sandalye: Record<string, number>, ittifaklar: IttifakTanimi[]) {
  return meclisSirasi(sandalye, ittifaklar).map((id) => ({
    id,
    kisa: partiHaritasi[id]?.kisa ?? id,
    renk: partiHaritasi[id]?.renk ?? '#999',
    sandalye: sandalye[id] ?? 0,
  }))
}

/** Bir partinin hangi ittifakta olduğu */
export function partininIttifaki(parti: string, ittifaklar: IttifakTanimi[]): IttifakTanimi | undefined {
  return ittifaklar.find((i) => i.partiler.includes(parti))
}

/** Hex rengi zemin rengine doğru karıştırır (oran 1: tam renk, 0: zemin). */
export function karistir(hex: string, oran: number, zemin = '#f5f5f2'): string {
  const c = (h: string) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16))
  const a = c(hex)
  const b = c(zemin)
  const m = a.map((v, i) => Math.round(b[i] + (v - b[i]) * oran))
  return `rgb(${m[0]} ${m[1]} ${m[2]})`
}

/** Haritada bölge rengi: birincilik olasılığı en yüksek parti, olasılığa göre doygunluk. */
export function bolgeRenkleri(ozet: Ozet | null, merkez: ProjeksiyonSonucu | null, I: number) {
  const out: { parti: string; p: number; renk: string }[] = []
  for (let i = 0; i < I; i++) {
    let parti = ''
    let p = 0
    if (ozet) {
      const K = ozet.mc.partiler.length
      for (let k = 0; k < K; k++) {
        const v = ozet.mc.bolgeBirincilik[i * K + k]
        if (v > p) {
          p = v
          parti = ozet.mc.partiler[k]
        }
      }
    } else if (merkez) {
      const K = merkez.partiler.length
      let en = -1
      for (let k = 0; k < K; k++) {
        const v = merkez.bolgePay[i * K + k]
        if (v > en) {
          en = v
          parti = merkez.partiler[k]
        }
      }
      p = 0.75
    }
    // %40 altı birincilik bile en az %35 doygunlukla gösterilir; 1'e yaklaştıkça tam renk
    const doygunluk = 0.28 + 0.72 * Math.min(1, Math.max(0, (p - 0.35) / 0.6))
    out.push({ parti, p, renk: parti ? karistir(partiHaritasi[parti]?.renk ?? '#999999', doygunluk) : 'var(--cizgi)' })
  }
  return out
}
