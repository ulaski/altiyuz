/**
 * Bileşenler için türetilmiş görünüm verileri: meclis dilimleri, parti satırları, harita renkleri.
 */
import type { MCSonucu } from '../engine/montecarlo'
import type { ProjeksiyonSonucu } from '../engine/projeksiyon'
import type { IttifakTanimi } from '../engine/tipler'
import type { Ozet } from './durum.svelte'
import { ceviri } from './i18n.svelte'
import { partiHaritasi } from './partiler'

/**
 * Tahmine en yakın tek simülasyon turu: parti ortancalarına karesel uzaklığı en küçük olan.
 * Meclis grafiği ve blok toplamları bununla çizilir: toplamı tam 600'dür ve tutarlı bir
 * senaryodur (ör. barajın eşiğindeki parti ya hiç ya da tam grup olarak görünür; ortalamanın
 * ürettiği "9 sandalyelik CHP" gibi hiç gerçekleşmeyen bir durum oluşmaz).
 */
export function tipikSandalye(mc: MCSonucu): Record<string, number> {
  const K = mc.partiler.length
  return Object.fromEntries(mc.partiler.map((id, k) => [id, mc.sandalye[mc.tipikTur * K + k]]))
}

/** Blok (ittifak ya da ittifaksız parti) toplamları, büyükten küçüğe */
export function blokToplamlari(sandalye: Record<string, number>, ittifaklar: IttifakTanimi[]) {
  const dolu = ittifaklar.filter((i) => i.partiler.length)
  const ittifakli = new Set(dolu.flatMap((i) => i.partiler))
  return [
    ...dolu.map((i) => ({ id: i.id, ad: i.ad, partiler: i.partiler, s: i.partiler.reduce((a, p) => a + (sandalye[p] ?? 0), 0) })),
    ...Object.entries(sandalye)
      .filter(([p, v]) => !ittifakli.has(p) && v > 0)
      .map(([p, v]) => ({ id: p, ad: partiKisa(p), partiler: [p], s: v })),
  ]
    .filter((b) => b.s > 0)
    .sort((a, b) => b.s - a.s)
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
    kisa: partiKisa(id),
    renk: partiHaritasi[id]?.renk ?? '#999',
    sandalye: sandalye[id] ?? 0,
  }))
}

/** Bir partinin hangi ittifakta olduğu */
export function partininIttifaki(parti: string, ittifaklar: IttifakTanimi[]): IttifakTanimi | undefined {
  return ittifaklar.find((i) => i.partiler.includes(parti))
}

/**
 * Belirsizliği gösteren soldurma (oran 1: tam renk). Açık zeminde renk zemine doğru açılır.
 * Koyu zeminde zemine karıştırmak rengi karartır (turuncu → kahve, kırmızı → bordo) ve başka
 * partilerle karışır; bu yüzden koyu temada renk kendi açıklığındaki griye doğru soldurulur.
 */
export function karistir(hex: string, oran: number, zemin = '#f5f5f2'): string {
  const c = (h: string) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16))
  const a = c(hex)
  const z = c(zemin)
  const koyu = 0.299 * z[0] + 0.587 * z[1] + 0.114 * z[2] < 128
  let b = z
  if (koyu) {
    const gri = 0.299 * a[0] + 0.587 * a[1] + 0.114 * a[2]
    // Hedef gri en az orta açıklıkta: soluk kırmızı bordoya değil tozlu pembeye döner
    b = z.map((v) => Math.max(gri, 128) * 0.75 + v * 0.25)
  }
  const m = a.map((v, i) => Math.round(b[i] + (v - b[i]) * oran))
  return `rgb(${m[0]} ${m[1]} ${m[2]})`
}

/**
 * Haritada bölge rengi: tahminde bölgede oyu en yüksek parti. Tahmin, bütün simülasyonlarda bölge oy payının
 * ortancası (MC gelmeden önce merkez senaryo). Doygunluk ikinci partiyle farka göre: fark 0'da soluk,
 * 10 puan ve üstünde tam renk. `fark` oran cinsinden (0–1).
 */
export function bolgeRenkleri(ozet: Ozet | null, merkez: ProjeksiyonSonucu | null, I: number, zemin = '#f5f5f2') {
  const out: { parti: string; fark: number; renk: string }[] = []
  const kaynak = ozet
    ? { partiler: ozet.mc.partiler, pay: ozet.mc.bolgePayOrtanca }
    : merkez
      ? { partiler: merkez.partiler, pay: merkez.bolgePay }
      : null
  for (let i = 0; i < I; i++) {
    let parti = ''
    let fark = 0
    if (kaynak) {
      const K = kaynak.partiler.length
      let bir = -1
      let iki = -1
      for (let k = 0; k < K; k++) {
        const v = kaynak.pay[i * K + k]
        if (v > bir) {
          iki = bir
          bir = v
          parti = kaynak.partiler[k]
        } else if (v > iki) iki = v
      }
      fark = bir - Math.max(0, iki)
    }
    const doygunluk = 0.28 + 0.72 * Math.min(1, fark / 0.1)
    out.push({ parti, fark, renk: parti ? karistir(partiHaritasi[parti]?.renk ?? '#999999', doygunluk, zemin) : 'var(--cizgi)' })
  }
  return out
}

/** Parti kısa adı, dile göre ("Diğer" → "Other") */
export function partiKisa(id: string): string {
  if (id === 'diger' && ceviri.dil === 'en') return 'Other'
  return partiHaritasi[id]?.kisa ?? id
}

/** Parti tam adı, dile göre */
export function partiAd(id: string): string {
  if (id === 'diger' && ceviri.dil === 'en') return 'Other'
  return partiHaritasi[id]?.ad ?? id
}

/** İttifak adı, dile göre ("Cumhur İttifakı" → "Cumhur Alliance"); kisa: "İttifakı" ekini at */
export function ittifakGoster(ad: string, kisa = false): string {
  if (kisa) return ad.replace(/ İttifakı$/, '')
  return ceviri.dil === 'en' ? ad.replace(/ İttifakı$/, ' Alliance') : ad
}

/**
 * Meclis sırasındaki her sandalyenin seçim bölgesi. Parti içinde aynı bölgenin sandalyeleri yan yana
 * (en çok vekil çıkarılan bölge önce), böylece üstüne gelince bölgenin noktaları birlikte belirir.
 */
export function koltukBolgeleri(
  dilimler: { id: string; sandalye: number }[],
  bs: { partiler: string[]; v: ArrayLike<number> } | null,
): (number | null)[] {
  const out: (number | null)[] = []
  if (!bs) return out
  const K = bs.partiler.length
  const I = bs.v.length / K
  for (const d of dilimler) {
    const k = bs.partiler.indexOf(d.id)
    const liste: number[] = []
    if (k >= 0) {
      const bolgeler: number[] = []
      for (let i = 0; i < I; i++) if (bs.v[i * K + k] > 0) bolgeler.push(i)
      bolgeler.sort((a, b) => bs.v[b * K + k] - bs.v[a * K + k] || a - b)
      for (const i of bolgeler) for (let n = 0; n < bs.v[i * K + k]; n++) liste.push(i)
    }
    for (let n = 0; n < d.sandalye; n++) out.push(liste[n] ?? null)
  }
  return out
}
