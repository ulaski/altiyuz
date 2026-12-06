import type { Bolge, BolgeVerisi } from '../lib/veri'
import type { DemografiKirilimi, GirmedigiBolgeKurali, PartiTanimi } from './tipler'
import { varsayimlar } from './varsayimlar'

/**
 * 2023 tabanı, hesaplamaya hazır düz dizilerde.
 * `q` matrisi (I + 1) satır × K23 sütundur: ilk I satır seçim bölgeleri (yurt içi pay),
 * son satır yurt dışı + gümrük birimi.
 */
export interface Taban23 {
  I: number
  K23: number
  partiler23: string[]
  bolgeler: Bolge[]
  /** Bölge yurt içi geçerli oyu (2023). Coğrafi profiller ve B23 bununla ağırlıklanır. */
  w: Float64Array
  /** Yurt içi geçerli oy toplamı (2023) */
  W: number
  /** Yurt dışı + gümrük geçerli oy toplamı (2023) */
  A: number
  q: Float64Array
  /** 2023 yurt içi ulusal payları */
  B23: Float64Array
  /** Hesaplanan seçimin bölge milletvekili sayıları */
  sandalye: Int32Array
  /** Hesaplanan seçimin bölge kayıtlı seçmeni */
  secmen: Float64Array
  /** 2023 bölge katılımı (oy kullanan / kayıtlı) */
  katilim23: Float64Array
  /** 2023 bölge geçerli oy oranı (geçerli / oy kullanan) */
  gecerliOran: Float64Array
  /** Yurt dışı: kayıtlı seçmen (hesaplanan seçim), 2023 katılımı ve geçerli oranı */
  ydSecmen: number
  ydKatilim23: number
  ydGecerliOran: number
  /** Bölgenin NUTS-1 indeksi (nutsKodlari içinde) */
  nuts: Int32Array
  nutsKodlari: string[]
  /** Bölge profili: yaş grupları (I × 5, 18+ içinde) ve eğitim grupları (I × 4, 25+ içinde) */
  yas: Float64Array
  egitim: Float64Array
  /** 2024 meclis / 2023 genel oranı (ölçü → I uzunluğunda; oranı olmayan bölgede NaN). Taban eğimi için. */
  yerelOran: Record<string, Float64Array>
  /**
   * 2024 yerel meclis profili (2024 parti kimliği → (I + 1) uzunluğunda): bölge payı / 2023 oyuyla ağırlıklı
   * ülke ortalaması; yurt dışı satırı 1. Yeni partilerin `yerelDonorler` profili için.
   */
  yerelProfil: Record<string, Float64Array>
}

export interface TabanSecenekleri {
  /**
   * Hangi seçim hesaplanıyor: 'gelecek' (varsayılan) bir sonraki seçimin sandalye dağılımı ve seçmen
   * tahmini; '2023' 2023 seçiminin sandalyeleri ve seçmeni (yeniden üretme testleri).
   */
  secim?: 'gelecek' | '2023'
  /**
   * CHP adaylarının İYİ listesinden girdiği 7 ilde İYİ listesinin oyunu, İYİ'nin liste vermediği 9 ilde de
   * CHP listesinin oyunu 2018 CHP/İYİ oranına göre CHP ve İYİ'ye ayırır. 2026 projeksiyonu için açık olmalı;
   * yalnızca 2023'ü birebir yeniden üretme testinde kapatılır.
   */
  ortakListeDuzelt?: boolean
  /**
   * 2023'te aday göstermediği bölgelerde partinin gizli oyunu tahmin eden kurallar
   * (varsayılan: varsayimlar.json `girmedigiBolgeler`). 2023'ü birebir yeniden üretme testinde boş verilir.
   */
  girmedigiBolgeler?: GirmedigiBolgeKurali[]
}

/**
 * Bir partinin 2023'te aday göstermediği bölgelerdeki gizli oyunu tahmin eder ve `oy` matrisini yerinde günceller.
 * Oran ρ = Σ parti oyu / Σ benzer partilerin oyu, partinin girdiği bölgelerde; aynı NUTS-1 bölgesinde en az iki
 * böyle yer varsa bölge oranı, yoksa ülke oranı. Oran tahmini = ρ × benzer oyu. Profil tahmini (bölge profili
 * modelinin payı × bölge oyu) varsa ikisi `profilAgirligi` ile karıştırılır. 2024 yerel meclis oyu varsa sonuç
 * `yerelAgirligi` ile yerel tahminle (ρ24 × 2024 meclis payı × bölge oyu) karıştırılır. Gizli oy önce kaynak
 * partilerden (en fazla tavan × kaynak oyu; `kaynakTabani` varsa kaynak o partinin 2024 meclis payının altına inmez),
 * sığmayan kısmı `tasma` partilerinden (en fazla tasmaTavan × oyları) oranlı alınır. Toplam oy değişmez.
 */
export function girmedigiBolgeleriDoldur(
  oy: number[][],
  partiler23: string[],
  nuts: string[],
  kurallar: GirmedigiBolgeKurali[],
  profilTahmini: (Partial<Record<string, number>> | undefined)[] = [],
  yerel2024: (Record<string, number> | undefined)[] = [],
): void {
  for (const kural of kurallar) {
    const p = partiler23.indexOf(kural.parti)
    const B = kural.benzer.map((x) => partiler23.indexOf(x)).filter((k) => k >= 0)
    const S = kural.kaynak.map((x) => partiler23.indexOf(x)).filter((k) => k >= 0)
    if (p < 0 || !B.length || !S.length) continue
    const benzer = (i: number) => B.reduce((t, k) => t + oy[i][k], 0)
    const bolge = new Map<string, { pay: number; payda: number; n: number }>()
    let ulkePay = 0
    let ulkePayda = 0
    oy.forEach((o, i) => {
      if (o[p] <= 0) return
      const g = bolge.get(nuts[i]) ?? { pay: 0, payda: 0, n: 0 }
      g.pay += o[p]
      g.payda += benzer(i)
      g.n++
      bolge.set(nuts[i], g)
      ulkePay += o[p]
      ulkePayda += benzer(i)
    })
    if (!(ulkePayda > 0)) continue
    // ρ24: 2023'te girdiği ve 2024'te listesi olan bölgelerde 2023 oyu / 2024 meclis oyu (oy ağırlıklı)
    let pay24 = 0
    let payda24 = 0
    oy.forEach((o, i) => {
      const y = yerel2024[i]?.[kural.parti] ?? 0
      if (o[p] <= 0 || y <= 0) return
      pay24 += o[p]
      payda24 += y * o.reduce((t, v) => t + v, 0)
    })
    const rho24 = payda24 > 0 ? pay24 / payda24 : 0
    const T = (kural.tasma ?? []).map((x) => partiler23.indexOf(x)).filter((k) => k >= 0 && k !== p && !S.includes(k))
    oy.forEach((o, i) => {
      if (o[p] > 0) return
      const g = bolge.get(nuts[i])
      const rho = g && g.n >= 2 && g.payda > 0 ? g.pay / g.payda : ulkePay / ulkePayda
      const kaynak = S.reduce((t, k) => t + o[k], 0)
      if (!(kaynak > 0)) return
      const a = kural.profilAgirligi ?? 0
      const pt = profilTahmini[i]?.[kural.parti]
      const toplam = o.reduce((t, v) => t + v, 0)
      let tahmin = pt !== undefined && a > 0 ? (1 - a) * rho * benzer(i) + a * pt * toplam : rho * benzer(i)
      const ya = kural.yerelAgirligi ?? 0
      const y = yerel2024[i]?.[kural.parti] ?? 0
      if (ya > 0 && y > 0 && rho24 > 0) tahmin = (1 - ya) * tahmin + ya * rho24 * y * toplam
      const taban = kural.kaynakTabani ? Math.min(kaynak, (yerel2024[i]?.[kural.kaynakTabani] ?? 0) * toplam) : 0
      const tasinan = Math.max(0, Math.min(tahmin, kural.tavan * kaynak, kaynak - taban))
      for (const k of S) o[k] -= (o[k] / kaynak) * tasinan
      o[p] += tasinan
      // Sığmayan kısım taşma partilerinden
      const tasma = T.reduce((t, k) => t + o[k], 0)
      const kalan = Math.min(tahmin - tasinan, (kural.tasmaTavan ?? 0) * tasma)
      if (kalan > 0 && tasma > 0) {
        for (const k of T) o[k] -= (o[k] / tasma) * kalan
        o[p] += kalan
      }
    })
  }
}

export function tabanHazirla(veri: BolgeVerisi, secenek: TabanSecenekleri = {}): Taban23 {
  const { ortakListeDuzelt = true, girmedigiBolgeler = varsayimlar.girmedigiBolgeler, secim = 'gelecek' } = secenek
  const gelecek = secim === 'gelecek'
  const I = veri.bolgeler.length
  const K23 = veri.partiler.length
  const iChp = veri.partiler.indexOf('chp')
  const iIyi = veri.partiler.indexOf('iyi')
  const nutsKodlari = Object.keys(veri.nuts1)

  const w = new Float64Array(I)
  const q = new Float64Array((I + 1) * K23)
  const sandalye = new Int32Array(I)
  const secmen = new Float64Array(I)
  const katilim23 = new Float64Array(I)
  const gecerliOran = new Float64Array(I)
  const nuts = new Int32Array(I)
  // YSK 2026/109 sınır değişiklikleri (Güdül: Ankara II → III): gelecek seçimde ilçenin 2023 oyu ve katılımı taşınır
  const ham = veri.bolgeler.map((b) => ({ oy: b.oy.slice(), secmen2023: b.secmen2023, kullanan2023: b.kullanan2023 }))
  if (gelecek) {
    const sira = new Map(veri.bolgeler.map((b, i) => [b.id, i]))
    for (const d of veri.sinirDegisiklikleri ?? []) {
      const k = ham[sira.get(d.kaynak)!]
      const h = ham[sira.get(d.hedef)!]
      d.oy.forEach((v, p) => {
        k.oy[p] -= v
        h.oy[p] += v
      })
      k.secmen2023 -= d.secmen2023
      h.secmen2023 += d.secmen2023
      k.kullanan2023 -= d.kullanan2023
      h.kullanan2023 += d.kullanan2023
    }
  }
  const oylar = veri.bolgeler.map((b, i) => {
    const oy = ham[i].oy
    if (ortakListeDuzelt && b.ortakListeChpOrani !== undefined) {
      const tasinan = oy[iIyi] * b.ortakListeChpOrani
      oy[iIyi] -= tasinan
      oy[iChp] += tasinan
    }
    if (ortakListeDuzelt && b.ortakListeIyiOrani !== undefined) {
      const tasinan = oy[iChp] * b.ortakListeIyiOrani
      oy[iChp] -= tasinan
      oy[iIyi] += tasinan
    }
    return oy
  })
  girmedigiBolgeleriDoldur(
    oylar,
    veri.partiler,
    veri.bolgeler.map((b) => b.nuts1),
    girmedigiBolgeler,
    veri.bolgeler.map((b) => b.gizliOy),
    veri.bolgeler.map((b) => b.yerel2024),
  )
  const yas = new Float64Array(I * 5)
  const egitim = new Float64Array(I * 4)
  veri.bolgeler.forEach((b, i) => {
    const oy = oylar[i]
    const toplam = oy.reduce((a, v) => a + v, 0)
    w[i] = toplam
    for (let k = 0; k < K23; k++) q[i * K23 + k] = oy[k] / toplam
    sandalye[i] = gelecek ? b.sandalye : b.sandalye2023
    secmen[i] = gelecek ? b.secmen : b.secmen2023
    katilim23[i] = ham[i].kullanan2023 / ham[i].secmen2023
    gecerliOran[i] = toplam / ham[i].kullanan2023
    nuts[i] = nutsKodlari.indexOf(b.nuts1)
    const ys = b.profil.yas.reduce((a, v) => a + v, 0)
    b.profil.yas.forEach((v, g) => (yas[i * 5 + g] = v / ys))
    const es = b.profil.egitim.reduce((a, v) => a + v, 0)
    b.profil.egitim.forEach((v, g) => (egitim[i * 4 + g] = v / es))
  })
  const A = veri.yurtdisi.oy.reduce((a, v) => a + v, 0)
  for (let k = 0; k < K23; k++) q[I * K23 + k] = veri.yurtdisi.oy[k] / A

  const W = w.reduce((a, v) => a + v, 0)
  const B23 = new Float64Array(K23)
  for (let i = 0; i < I; i++) for (let k = 0; k < K23; k++) B23[k] += (w[i] * q[i * K23 + k]) / W

  const yerelOran: Record<string, Float64Array> = {}
  veri.bolgeler.forEach((b, i) => {
    for (const [olcu, r] of Object.entries(b.yerelOran ?? {})) {
      ;(yerelOran[olcu] ??= new Float64Array(I).fill(NaN))[i] = r
    }
  })
  const yerelProfil: Record<string, Float64Array> = {}
  for (const parti of new Set(veri.bolgeler.flatMap((b) => Object.keys(b.yerel2024 ?? {})))) {
    const y = new Float64Array(I + 1)
    let Y = 0
    veri.bolgeler.forEach((b, i) => {
      y[i] = b.yerel2024?.[parti] ?? 0
      Y += (w[i] * y[i]) / W
    })
    if (!(Y > 0)) continue
    for (let i = 0; i < I; i++) y[i] /= Y
    y[I] = 1
    yerelProfil[parti] = y
  }

  const yd = veri.yurtdisi
  return {
    I, K23, partiler23: veri.partiler, bolgeler: veri.bolgeler, w, W, A, q, B23, sandalye, nuts, nutsKodlari,
    secmen, katilim23, gecerliOran, yas, egitim, yerelOran, yerelProfil,
    ydSecmen: gelecek ? yd.secmen : yd.secmen2023,
    ydKatilim23: yd.kullanan2023 / yd.secmen2023,
    ydGecerliOran: A / yd.kullanan2023,
  }
}

const carpanOnbellek = new WeakMap<Taban23, Map<DemografiKirilimi, Float64Array>>()

/**
 * Demografik çarpan m_r: kırılımdaki grup oranlarının bölgenin yaş (ve eğitim) yapısıyla ağırlıklı ortalaması,
 * 2023 oyuyla ağırlıklı ülke ortalamasına bölünür; yaş ve eğitim çarpanları çarpılır. Yurt dışı satırı 1.
 * @returns (I + 1) uzunluğunda dizi
 */
export function demografiCarpani(t: Taban23, d: DemografiKirilimi): Float64Array {
  let onbellek = carpanOnbellek.get(t)
  if (!onbellek) carpanOnbellek.set(t, (onbellek = new Map()))
  const hazir = onbellek.get(d)
  if (hazir) return hazir
  const m = new Float64Array(t.I + 1).fill(1)
  const uygula = (dizi: Float64Array, oran: number[] | undefined) => {
    if (!oran) return
    const n = oran.length
    const x = new Float64Array(t.I)
    let ort = 0
    for (let i = 0; i < t.I; i++) {
      for (let g = 0; g < n; g++) x[i] += dizi[i * n + g] * oran[g]
      ort += (t.w[i] * x[i]) / t.W
    }
    for (let i = 0; i < t.I; i++) m[i] *= x[i] / ort
  }
  uygula(t.yas, d.yas)
  uygula(t.egitim, d.egitim)
  onbellek.set(d, m)
  return m
}

/** Monte Carlo'da yapısal adımın belirsiz parametreleri: parti kimliğine göre η, demografi gücü ve yerel λ. */
export interface YapisalDegisken {
  egim?: Record<string, number>
  guc?: Record<string, number>
  yerel?: Record<string, number>
}

/**
 * `mevcut` partilerin 2024 yerel meclis eğimini (YerelEgim) 2023 tabanına uygular. Eğim yoksa tabanın kendisini
 * döner; varsa q ve B23'ün eğilmiş kopyalarını.
 */
export function yerelEgimliTaban(
  t: Taban23,
  partiler: PartiTanimi[],
  degisken: YapisalDegisken = {},
): { q: Float64Array; B23: Float64Array } {
  const { I, K23, w, W } = t
  let q = t.q
  for (const pt of partiler) {
    if (pt.taban.tur !== 'mevcut' || !pt.taban.yerel) continue
    const lam = degisken.yerel?.[pt.id] ?? pt.taban.yerel.agirlik
    const r = t.yerelOran[pt.taban.yerel.olcu]
    if (!(lam > 0) || !r) continue
    const c = t.partiler23.indexOf(pt.taban.kolon)
    if (q === t.q) q = t.q.slice()
    let pay = 0
    let payda = 0
    for (let i = 0; i < I; i++) {
      if (Number.isNaN(r[i])) continue
      pay += w[i] * q[i * K23 + c]
      payda += w[i] * q[i * K23 + c] * r[i]
    }
    if (!(payda > 0)) continue
    const rho = pay / payda
    for (let i = 0; i < I; i++) {
      if (Number.isNaN(r[i])) continue
      const eski = q[i * K23 + c]
      const yeni = (1 - lam) * eski + lam * rho * eski * r[i]
      const f = 1 / (1 + yeni - eski)
      for (let k = 0; k < K23; k++) q[i * K23 + k] *= f
      q[i * K23 + c] = yeni * f
    }
  }
  if (q === t.q) return { q, B23: t.B23 }
  const B23 = new Float64Array(K23)
  for (let i = 0; i < I; i++) for (let k = 0; k < K23; k++) B23[k] += (w[i] * q[i * K23 + k]) / W
  return { q, B23 }
}

/**
 * Yapısal adım: 2023 tabanını senaryonun parti listesine çevirir.
 * - önce `yerel` eğimli mevcut partilerin 2023 kolonu 2024 meclis oranına doğru eğilir (yerelEgimliTaban)
 * - mevcut: 2023 kolonu aynen
 * - bolunme: kaynak kolon kardeş partiler arasında bölünür. Ulusal paylar hedef oyları oranındadır (φ);
 *   bölge payları partinin eğimi (η, kaynağın bölge gücüne göre) ve demografik çarpanıyla eğilir:
 *   φ_ru ∝ a_u · ((q_r + 0,02) / (B + 0,02))^η_u · m_ru^κ_u, a_u ulusal φ korunacak şekilde (IPF).
 *   Bir partinin payı kaynağın bölge oyunu hiçbir zaman aşmaz.
 * - kalan: hiçbir partiye atanmamış 2023 kolonlarının toplamı
 * - yeni: p_iN = T_N · [ω₀ + Σⱼ ωⱼ · q_ij / B_j + Σₗ ωₗ · y_il / Y_l] · m_i^κ (y: 2024 meclis payı; ulusal T_N
 *   korunur); diğerleri orantılı küçültülür
 *
 * @param T Partilerin yurt içi hedef payları (toplamı 1), `partiler` sırasıyla
 * @param degisken İsteğe bağlı: η, demografi gücü ve yerel λ'nın parti tanımı yerine kullanılacak değerleri (Monte Carlo)
 * @returns (I + 1) × K pay matrisi; son satır yurt dışı
 */
export function yapisal(
  t: Taban23,
  partiler: PartiTanimi[],
  T: Float64Array,
  degisken: YapisalDegisken = {},
): Float64Array {
  const { I, K23, partiler23 } = t
  const { q, B23 } = yerelEgimliTaban(t, partiler, degisken)
  const K = partiler.length
  const R = I + 1
  const p = new Float64Array(R * K)
  const kolon = (ad: string) => partiler23.indexOf(ad)

  // Hangi 2023 kolonları bir partiye atanmış?
  const atanmis = new Set<number>()
  const kardes = new Map<string, number[]>()
  partiler.forEach((pt, k) => {
    if (pt.taban.tur === 'mevcut') atanmis.add(kolon(pt.taban.kolon))
    if (pt.taban.tur === 'bolunme') {
      atanmis.add(kolon(pt.taban.kaynak))
      const liste = kardes.get(pt.taban.kaynak) ?? []
      liste.push(k)
      kardes.set(pt.taban.kaynak, liste)
    }
  })
  const kalanKolonlar = [...Array(K23).keys()].filter((c) => !atanmis.has(c))

  // mevcut + kalan
  partiler.forEach((pt, k) => {
    if (pt.taban.tur === 'mevcut') {
      const c = kolon(pt.taban.kolon)
      for (let r = 0; r < R; r++) p[r * K + k] = q[r * K23 + c]
    } else if (pt.taban.tur === 'kalan') {
      for (let r = 0; r < R; r++) {
        let s = 0
        for (const c of kalanKolonlar) s += q[r * K23 + c]
        p[r * K + k] = s
      }
    }
  })

  // bölünme
  for (const [kaynak, uyeler] of kardes) {
    const c = kolon(kaynak)
    const toplamT = uyeler.reduce((a, k) => a + T[k], 0)
    const phi = uyeler.map((k) => (toplamT > 0 ? T[k] / toplamT : 1 / uyeler.length))
    const U = uyeler.length
    // Üyelerin bölge eğilimleri h_ru (null = her yerde 1)
    const h = uyeler.map((k) => {
      const pt = partiler[k]
      if (pt.taban.tur !== 'bolunme') return null
      const eta = degisken.egim?.[pt.id] ?? pt.taban.egim ?? 0
      const dem = pt.taban.demografi
      const kirilim = dem ? varsayimlar.demografi[dem.kirilim] : undefined
      const guc = kirilim ? (degisken.guc?.[pt.id] ?? dem!.guc) : 0
      if (eta === 0 && guc === 0) return null
      const m = guc !== 0 ? demografiCarpani(t, kirilim!) : null
      const x = new Float64Array(R)
      for (let r = 0; r < R; r++) {
        const v = q[r * K23 + c]
        x[r] = (eta !== 0 ? Math.pow((v + 0.02) / (B23[c] + 0.02), eta) : 1) * (m ? Math.pow(m[r], guc) : 1)
      }
      return x
    })
    if (U < 2 || h.every((x) => x === null) || !(B23[c] > 0)) {
      for (let r = 0; r < R; r++) {
        const v = q[r * K23 + c]
        uyeler.forEach((k, u) => (p[r * K + k] = v * phi[u]))
      }
    } else {
      // Bölge payı φ_ru = a_u h_ru / Σ a h; a_u, kaynağın 2023 oyuyla ağırlıklı ulusal pay φ_u olacak şekilde
      const a = phi.slice()
      const pay = new Float64Array(R * U)
      const dagit = () => {
        for (let r = 0; r < R; r++) {
          let s = 0
          for (let u = 0; u < U; u++) s += (pay[r * U + u] = a[u] * (h[u]?.[r] ?? 1))
          for (let u = 0; u < U; u++) pay[r * U + u] = s > 0 ? pay[r * U + u] / s : phi[u]
        }
      }
      for (let tur = 0; tur < 40; tur++) {
        dagit()
        let enBuyuk = 0
        for (let u = 0; u < U; u++) {
          let n = 0
          for (let r = 0; r < I; r++) n += (t.w[r] * q[r * K23 + c] * pay[r * U + u]) / t.W
          const f = n > 0 ? (phi[u] * B23[c]) / n : 1
          a[u] *= f
          enBuyuk = Math.max(enBuyuk, Math.abs(f - 1))
        }
        if (enBuyuk < 1e-10) break
      }
      dagit()
      for (let r = 0; r < R; r++) {
        const v = q[r * K23 + c]
        uyeler.forEach((k, u) => (p[r * K + k] = v * pay[r * U + u]))
      }
    }
  }

  // yeni partiler
  const yeniler = partiler.map((pt, k) => [pt, k] as const).filter(([pt]) => pt.taban.tur === 'yeni')
  if (yeniler.length) {
    const yeniPay = new Float64Array(R)
    for (const [pt, k] of yeniler) {
      if (pt.taban.tur !== 'yeni') continue
      const donor = Object.entries(pt.taban.donorler).map(([d, a]) => [kolon(d), a ?? 0] as const)
      const yerelDonor = Object.entries(pt.taban.yerelDonorler ?? {})
        .filter(([d]) => t.yerelProfil[d])
        .map(([d, a]) => [t.yerelProfil[d], a] as const)
      const toplamA =
        pt.taban.duz + donor.reduce((s, [, a]) => s + a, 0) + yerelDonor.reduce((s, [, a]) => s + a, 0)
      const dem = pt.taban.demografi
      const kirilim = dem ? varsayimlar.demografi[dem.kirilim] : undefined
      const guc = kirilim ? (degisken.guc?.[pt.id] ?? dem!.guc) : 0
      const m = guc !== 0 ? demografiCarpani(t, kirilim!) : null
      const profil = new Float64Array(R)
      const haric = pt.taban.duzHaric ? kolon(pt.taban.duzHaric) : -1
      let norm = 0
      for (let r = 0; r < R; r++) {
        let x = haric >= 0 ? pt.taban.duz * (1 - q[r * K23 + haric]) : pt.taban.duz
        for (const [c, a] of donor) if (B23[c] > 0) x += (a * q[r * K23 + c]) / B23[c]
        for (const [y, a] of yerelDonor) x += a * y[r]
        if (m) x *= Math.pow(m[r], guc)
        profil[r] = x
        if (r < I) norm += (t.w[r] * x) / t.W
      }
      // Demografi yoksa norm = toplamA (q_c / B_c'nin ve yerel profilin ağırlıklı ortalaması 1)
      if (!m && haric < 0) norm = toplamA
      for (let r = 0; r < R; r++) {
        const v = norm > 0 ? (T[k] * profil[r]) / norm : 0
        p[r * K + k] = v
        yeniPay[r] += v
      }
    }
    for (let r = 0; r < R; r++) {
      let yeniToplam = yeniPay[r]
      if (yeniToplam > 0.95) {
        // Aşırı uç senaryo: yeni partileri %95'e sığdır
        const f = 0.95 / yeniToplam
        for (const [, k] of yeniler) p[r * K + k] *= f
        yeniToplam = 0.95
      }
      const f = 1 - yeniToplam
      partiler.forEach((pt, k) => {
        if (pt.taban.tur !== 'yeni') p[r * K + k] *= f
      })
    }
  }
  return p
}
