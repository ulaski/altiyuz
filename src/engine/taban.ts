import type { Bolge, BolgeVerisi } from '../lib/veri'
import type { GirmedigiBolgeKurali, PartiTanimi } from './tipler'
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
}

export interface TabanSecenekleri {
  /**
   * Hangi seçim hesaplanıyor: 'gelecek' (varsayılan) bir sonraki seçimin sandalye dağılımı ve seçmen
   * tahmini; '2023' 2023 seçiminin sandalyeleri ve seçmeni (yeniden üretme testleri).
   */
  secim?: 'gelecek' | '2023'
  /**
   * CHP adaylarının İYİ listesinden girdiği 7 ilde İYİ listesinin oyunu 2018 CHP/İYİ
   * oranına göre CHP ve İYİ'ye ayırır. 2026 projeksiyonu için açık olmalı;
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
 * böyle yer varsa bölge oranı, yoksa ülke oranı. Gizli oy = ρ × benzer oyu, en fazla tavan × kaynak oyu;
 * kaynak partilerden oranlı alınır. Toplam oy değişmez.
 */
export function girmedigiBolgeleriDoldur(
  oy: number[][],
  partiler23: string[],
  nuts: string[],
  kurallar: GirmedigiBolgeKurali[],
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
    oy.forEach((o, i) => {
      if (o[p] > 0) return
      const g = bolge.get(nuts[i])
      const rho = g && g.n >= 2 && g.payda > 0 ? g.pay / g.payda : ulkePay / ulkePayda
      const kaynak = S.reduce((t, k) => t + o[k], 0)
      if (!(kaynak > 0)) return
      const tasinan = Math.min(rho * benzer(i), kural.tavan * kaynak)
      for (const k of S) o[k] -= (o[k] / kaynak) * tasinan
      o[p] += tasinan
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
  const oylar = veri.bolgeler.map((b) => {
    const oy = b.oy.slice()
    if (ortakListeDuzelt && b.ortakListeChpOrani !== undefined) {
      const tasinan = oy[iIyi] * b.ortakListeChpOrani
      oy[iIyi] -= tasinan
      oy[iChp] += tasinan
    }
    return oy
  })
  girmedigiBolgeleriDoldur(
    oylar,
    veri.partiler,
    veri.bolgeler.map((b) => b.nuts1),
    girmedigiBolgeler,
  )
  veri.bolgeler.forEach((b, i) => {
    const oy = oylar[i]
    const toplam = oy.reduce((a, v) => a + v, 0)
    w[i] = toplam
    for (let k = 0; k < K23; k++) q[i * K23 + k] = oy[k] / toplam
    sandalye[i] = gelecek ? b.sandalye : b.sandalye2023
    secmen[i] = gelecek ? b.secmen : b.secmen2023
    katilim23[i] = b.kullanan2023 / b.secmen2023
    gecerliOran[i] = toplam / b.kullanan2023
    nuts[i] = nutsKodlari.indexOf(b.nuts1)
  })
  const A = veri.yurtdisi.oy.reduce((a, v) => a + v, 0)
  for (let k = 0; k < K23; k++) q[I * K23 + k] = veri.yurtdisi.oy[k] / A

  const W = w.reduce((a, v) => a + v, 0)
  const B23 = new Float64Array(K23)
  for (let i = 0; i < I; i++) for (let k = 0; k < K23; k++) B23[k] += (w[i] * q[i * K23 + k]) / W

  const yd = veri.yurtdisi
  return {
    I, K23, partiler23: veri.partiler, bolgeler: veri.bolgeler, w, W, A, q, B23, sandalye, nuts, nutsKodlari,
    secmen, katilim23, gecerliOran,
    ydSecmen: gelecek ? yd.secmen : yd.secmen2023,
    ydKatilim23: yd.kullanan2023 / yd.secmen2023,
    ydGecerliOran: A / yd.kullanan2023,
  }
}

/**
 * Yapısal adım: 2023 tabanını senaryonun parti listesine çevirir.
 * - mevcut: 2023 kolonu aynen
 * - bolunme: kaynak kolon, kardeş partiler arasında hedef oyları oranında (φ) bölünür
 * - kalan: hiçbir partiye atanmamış 2023 kolonlarının toplamı
 * - yeni: p_iN = T_N · [ω₀ + Σⱼ ωⱼ · q_ij / B_j]; satırdaki diğer partiler orantılı küçültülür
 *
 * @param T Partilerin yurt içi hedef payları (toplamı 1), `partiler` sırasıyla
 * @param bolunmeEgimi İsteğe bağlı: bölünen partinin φ'sinin kaynak partinin gücüne göre
 *   eğimi (η). φ_i ∝ φ · (q_i,kaynak / B_kaynak)^η. Monte Carlo'da profil belirsizliği için.
 * @returns (I + 1) × K pay matrisi; son satır yurt dışı
 */
export function yapisal(
  t: Taban23,
  partiler: PartiTanimi[],
  T: Float64Array,
  bolunmeEgimi: Record<string, number> = {},
): Float64Array {
  const { I, K23, q, B23, partiler23 } = t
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
    const eta = uyeler.map((k) => bolunmeEgimi[partiler[k].id] ?? 0)
    if (eta.every((e) => e === 0)) {
      for (let r = 0; r < R; r++) {
        const v = q[r * K23 + c]
        uyeler.forEach((k, u) => (p[r * K + k] = v * phi[u]))
      }
    } else {
      // Eğimli bölünme: ağırlıklar bölge bazında; ulusal φ korunacak şekilde ölçeklenir.
      const g = new Float64Array(R * uyeler.length)
      uyeler.forEach((_, u) => {
        let pay = 0
        for (let r = 0; r < R; r++) {
          const v = q[r * K23 + c]
          g[r * uyeler.length + u] = phi[u] * Math.pow((v + 0.02) / (B23[c] + 0.02), eta[u])
          if (r < I) pay += (t.w[r] * v * g[r * uyeler.length + u]) / t.W
        }
        const hedef = phi[u] * B23[c]
        const f = pay > 0 ? hedef / pay : 0
        for (let r = 0; r < R; r++) g[r * uyeler.length + u] *= f
      })
      for (let r = 0; r < R; r++) {
        let s = 0
        for (let u = 0; u < uyeler.length; u++) s += g[r * uyeler.length + u]
        const v = q[r * K23 + c]
        uyeler.forEach((k, u) => (p[r * K + k] = s > 0 ? (v * g[r * uyeler.length + u]) / s : v * phi[u]))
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
      const toplamA = pt.taban.duz + donor.reduce((s, [, a]) => s + a, 0)
      for (let r = 0; r < R; r++) {
        let profil = pt.taban.duz
        for (const [c, a] of donor) if (B23[c] > 0) profil += (a * q[r * K23 + c]) / B23[c]
        const v = (T[k] * profil) / toplamA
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
