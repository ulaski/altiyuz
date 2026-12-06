/**
 * Monte Carlo sandalye simülasyonu.
 * Parametreler ve kalibrasyon: docs/arastirma/oy-modeli-raporu.md §6.3 ve §7.4
 *
 * Her turda:
 * 1. Ulusal şok (log-odds, t₅): parti başına bağımsız + hükümet bloğu ortak faktörü
 * 2. Bölünen partilerin coğrafi profil belirsizliği (η)
 * 3. Geçiş modeliyle bölgelere dağıtım
 * 4. Coğrafi şok: NUTS-1 bölgesi + seçim bölgesi
 * 5. Katılım şoku (ulusal + bölge, log-odds) → bölge oy ağırlıkları
 * 6. Ulusal toplamlara yeniden merkezleme
 * 7. Baraj ve D'Hondt
 */
import { akis, yenidenMerkezle } from './akis'
import { oyAgirliklari } from './katilim'
import { dagilim } from './ozet'
import { hedefDizisi, senaryoKaymasi, ulusalOy } from './projeksiyon'
import { expit, logit, Rastgele } from './rastgele'
import { sandalyeDagit } from './sandalye'
import { yapisal, type Taban23, type YapisalDegisken } from './taban'
import type { PartiTanimi, Senaryo } from './tipler'

export interface MCSecenekleri {
  /** Tur sayısı */
  tur?: number
  tohum?: number
  /** Ulusal anket hatası çarpanı: 0,5 düşük, 1 orta, 1,5 yüksek */
  belirsizlik?: number
  /**
   * Anket ortalamasının kendi belirsizliği (puan, parti kimliğine göre; data/anketler/ozet.json `sd`).
   * Tarihsel anket hatasına karesel olarak eklenir: σ_k = min(σ_maks, √(σ_tarihsel² + (sd / (T(1−T)))²)).
   */
  anketSd?: Record<string, number>
  /**
   * Tarihsel anket sapmasını uygula: ana muhalefet partisi (hükümet dışındaki en büyük
   * parti) −2 puan, hükümet bloğu +2 puan. Türkiye'de son 4 seçimde gözlenen ortalama
   * sapma. Varsayılan kapalı; resmî projeksiyonda kullanılmaz.
   */
  tarihselSapma?: boolean
  /** İlerleme bildirimi (tamamlanan tur sayısı) */
  ilerleme?: (tamamlanan: number) => void
}

/** Kalibre edilmiş model parametreleri (log-odds ölçeği) */
export const MC_PARAMETRELERI = {
  /** Ulusal parti şoku: σ_k = min(0,6; a / √(T(1−T))) */
  a: 0.05,
  sigmaMaks: 0.6,
  /** Hükümet bloğu ortak faktörü */
  sigmaBlok: 0.08,
  /** NUTS-1 bölgesel şok: büyük (≥%20) / orta (%5–20) / küçük ya da yeni */
  sigmaBolge: [0.08, 0.15, 0.3],
  /** Seçim bölgesi şoku, aynı sınıflar */
  sigmaSecimBolgesi: [0.18, 0.35, 0.5],
  /**
   * Bölünen partilerin coğrafi eğim belirsizliği: eğimi tanımlı parti η ~ N(egim, σ); grubunda eğim tanımlı
   * parti yoksa her üye η ~ N(0, σ). Demografik çarpanın gücü ~ U(0, 2 × guc).
   */
  sigmaBolunmeEgimi: 0.25,
  /** Tarihsel sapma (puan) */
  sapmaPuan: 2,
  /**
   * Katılım şoku (log-odds): ulusal ortak ve bölgeye özgü. %89 katılımda yaklaşık ±1 ve ±1,8 puan;
   * 2018→2023 bölge sapması hatası RMSE 1,95 puan (docs/arastirma/secmen-verisi-raporu.md §4).
   */
  sigmaKatilimUlusal: 0.1,
  sigmaKatilimBolge: 0.18,
} as const

export interface MCSonucu {
  partiler: string[]
  tur: number
  /** tur × K: her turdaki parti sandalyeleri */
  sandalye: Int16Array
  /** tur × K: barajı geçti mi */
  gecti: Uint8Array
  /** tur × K: toplam (yurt içi + yurt dışı) oy payı */
  toplamPay: Float32Array
  /** I × K: ortalama bölge sandalyesi */
  bolgeOrtSandalye: Float32Array
  /** I × K: bölgede birinci olma olasılığı (yalnızca harita rengi) */
  bolgeBirincilik: Float32Array
  /**
   * I × K: bölge oy payı (yurt dışı payı eklenmiş) dağılımının ortancası ve %5 / %95 yüzdelikleri (%90 aralık), bütün turlardan.
   * Paylar √pay ölçeğinde 400 kutulu histogramla toplanır (%2 civarında ±0,07, %50 civarında ±0,35 puan çözünürlük).
   */
  bolgePayOrtanca: Float32Array
  bolgePayAlt: Float32Array
  bolgePayUst: Float32Array
  /** Simülasyonun merkez (gürültüsüz) yurt içi hedefi, sapma uygulanmışsa sapmalı hali */
  merkezPay: Float64Array
  /**
   * Temsilî tur (bkz. `tipikTurBul`). Arayüzdeki sandalye sayıları bu turdan okunur: toplamı tam 600,
   * parti, ittifak ve bölge sayıları birbiriyle tutarlı tek bir meclis.
   */
  tipikTur: number
  /** I × K: tipik turda her bölgenin parti sandalyeleri (meclis noktalarının bölgesi için) */
  tipikBolgeSandalye: Uint8Array
  /** I × K: tipik turda bölge oyları (yurt dışı payı eklenmiş, D'Hondt'a giren; tüm partiler) */
  tipikBolgeOy: Float64Array
  /** K: tipik turda ülke geneli oy */
  tipikToplamOy: Float64Array
  /** K: tipik turda barajı geçen partiler */
  tipikGecti: Uint8Array
  /** Tipik turda yurt içi ulusal katılım (oran) */
  tipikKatilim: number
}

/**
 * Temsilî tur: arayüzdeki tüm sandalye sayıları (şerit, meclis, tablolar) bu turdan okunur, böylece
 * toplamı tam 600 olan ve kendi içinde tutarlı tek bir meclis gösterilir.
 *
 * Parti ortancaları doğrudan kullanılamaz: barajın kıyısındaki bir parti turların yarısından fazlasında
 * sıfır alırsa ortancası 0 olur, ama geçtiği turlarda sandalyeleri başka partilerden gelir; ortancaların
 * toplamı 600 tutmaz. Bu yüzden:
 *  1. Çoğunluk deseni: turların en az yarısında sandalye alan partiler "girer". Yalnızca bu desene uyan
 *     turlar aday olur (çok azsa tüm turlar).
 *  2. Adaylar üzerinde parti ve blok (ittifak) ortancaları alınır.
 *  3. Parti ve blok toplamlarının bu ortancalara karesel uzaklığı en küçük olan tur seçilir.
 * Bölge sonuçlarını da ortalamaya yaklaştırmak denendi (bölge sandalyeleri ve bölge oy paylarıyla): toplam
 * bölge sapması 87 bölge × partiler üzerinden her turda hemen hemen aynıdır, hiçbir aday belirgin biçimde
 * daha "olağan" değildir. Bu yüzden yalnızca ülke geneline bakılır; tek turda bazı bölgelerin uç çıkması doğaldır.
 */
export function tipikTurBul(sandalye: Int16Array, tur: number, K: number, gruplar: number[][] = []): number {
  const girdi = new Float64Array(K)
  for (let s = 0; s < tur; s++) for (let k = 0; k < K; k++) if (sandalye[s * K + k] > 0) girdi[k]++
  const desen = Array.from(girdi, (v) => v >= tur / 2)
  let aday: number[] = []
  for (let s = 0; s < tur; s++) {
    let uyar = true
    for (let k = 0; k < K && uyar; k++) if (sandalye[s * K + k] > 0 !== desen[k]) uyar = false
    if (uyar) aday.push(s)
  }
  if (aday.length < Math.max(20, tur * 0.02)) aday = Array.from({ length: tur }, (_, s) => s)

  const n = aday.length
  const sutun = new Float64Array(n)
  const ortanca = new Float64Array(K)
  for (let k = 0; k < K; k++) {
    for (let a = 0; a < n; a++) sutun[a] = sandalye[aday[a] * K + k]
    ortanca[k] = dagilim(sutun).medyan
  }
  const bloklar = gruplar.filter((g) => g.length > 1)
  const blokToplam = (s: number, g: number[]) => g.reduce((t, k) => t + sandalye[s * K + k], 0)
  const blokOrtanca = bloklar.map((g) => {
    for (let a = 0; a < n; a++) sutun[a] = blokToplam(aday[a], g)
    return dagilim(sutun).medyan
  })

  let enIyi = aday[0]
  let enKucuk = Infinity
  for (const s of aday) {
    let d = 0
    for (let k = 0; k < K; k++) {
      const f = sandalye[s * K + k] - ortanca[k]
      d += f * f
    }
    bloklar.forEach((g, b) => {
      const f = blokToplam(s, g) - blokOrtanca[b]
      d += f * f
    })
    if (d < enKucuk) {
      enKucuk = d
      enIyi = s
    }
  }
  return enIyi
}

/** Parti şok sınıfı: 0 büyük, 1 orta, 2 küçük ya da profili tahmini yeni parti */
function sinif(pt: PartiTanimi, T: number): number {
  if (pt.taban.tur === 'yeni') return 2
  if (T >= 0.2) return 0
  if (T >= 0.05) return 1
  return 2
}

/** Bölge oy payı histogramının kutu sayısı (√pay ölçeğinde eşit aralıklı) */
const KUTU = 400

/** √pay ölçeğindeki histogramdan q yüzdeliği; kutu içinde √pay doğrusal aradeğerlenir. */
export function histogramYuzdelik(h: ArrayLike<number>, n: number, q: number): number {
  const hedef = q * n
  let birikim = 0
  for (let b = 0; b < h.length; b++) {
    if (h[b] > 0 && birikim + h[b] >= hedef) {
      const x = (b + (hedef - birikim) / h[b]) / h.length
      return x * x
    }
    birikim += h[b]
  }
  return 1
}

/** Tarihsel sapmayı merkez hedefe uygular (toplam korunur). */
export function sapmaUygula(partiler: PartiTanimi[], T: Float64Array, puan: number): Float64Array {
  const out = T.slice()
  const d = puan / 100
  let muhalefet = -1
  partiler.forEach((pt, k) => {
    if (!pt.hukumet && pt.taban.tur !== 'kalan' && (muhalefet < 0 || T[k] > T[muhalefet])) muhalefet = k
  })
  const hukumet = partiler.map((pt, k) => (pt.hukumet ? k : -1)).filter((k) => k >= 0)
  const hToplam = hukumet.reduce((a, k) => a + T[k], 0)
  if (muhalefet < 0 || hToplam <= 0) return out
  const kesinti = Math.min(d, out[muhalefet] * 0.5)
  out[muhalefet] -= kesinti
  for (const k of hukumet) out[k] += (kesinti * T[k]) / hToplam
  return out
}

export function simuleEt(senaryo: Senaryo, taban: Taban23, secenek: MCSecenekleri = {}): MCSonucu {
  const { tur = 5000, tohum = 20261205, belirsizlik = 1, tarihselSapma = false, anketSd = {}, ilerleme } = secenek
  if (tur > 65_535) throw new Error('En fazla 65.535 tur (bölge pay histogramı Uint16)')
  const P = MC_PARAMETRELERI
  const { partiler, ittifaklar } = senaryo
  const K = partiler.length
  const I = taban.I
  const R = I + 1
  const nBolge = taban.nutsKodlari.length
  const rng = new Rastgele(tohum)

  let T = hedefDizisi(senaryo)
  if (tarihselSapma) T = sapmaUygula(partiler, T, P.sapmaPuan)

  const theta = new Float64Array(K)
  const blokIsareti = new Float64Array(K)
  const sigmaUlusal = new Float64Array(K)
  const sigmaR = new Float64Array(K)
  const sigmaD = new Float64Array(K)
  partiler.forEach((pt, k) => {
    theta[k] = pt.theta ?? 0
    blokIsareti[k] = pt.taban.tur === 'kalan' ? 0 : pt.hukumet ? 1 : -1
    const t = Math.min(Math.max(T[k], 1e-4), 1 - 1e-4)
    // Tarihsel anket hatası (seçim günü ortalama ile sonuç farkı) + ortalamanın bugünkü istatistik belirsizliği
    const tarihsel = P.a / Math.sqrt(t * (1 - t))
    const ortalama = (anketSd[pt.id] ?? 0) / 100 / (t * (1 - t))
    sigmaUlusal[k] = Math.min(P.sigmaMaks, Math.sqrt(tarihsel * tarihsel + ortalama * ortalama)) * belirsizlik
    const c = sinif(pt, T[k])
    sigmaR[k] = P.sigmaBolge[c]
    sigmaD[k] = P.sigmaSecimBolgesi[c]
  })
  const bolunmeGruplari = new Map<string, PartiTanimi[]>()
  for (const pt of partiler) {
    if (pt.taban.tur === 'bolunme') bolunmeGruplari.set(pt.taban.kaynak, [...(bolunmeGruplari.get(pt.taban.kaynak) ?? []), pt])
  }
  const egimDagilimi: { id: string; ort: number }[] = []
  for (const uyeler of bolunmeGruplari.values()) {
    const egimli = uyeler.filter((pt) => pt.taban.tur === 'bolunme' && pt.taban.egim !== undefined)
    for (const pt of egimli.length ? egimli : uyeler) {
      egimDagilimi.push({ id: pt.id, ort: pt.taban.tur === 'bolunme' ? (pt.taban.egim ?? 0) : 0 })
    }
  }
  const gucDagilimi = partiler.flatMap((pt) =>
    (pt.taban.tur === 'bolunme' || pt.taban.tur === 'yeni') && pt.taban.demografi && pt.taban.demografi.guc > 0
      ? [{ id: pt.id, ust: 2 * pt.taban.demografi.guc }]
      : [],
  )

  const yerelDagilimi = partiler.flatMap((pt) =>
    pt.taban.tur === 'mevcut' && pt.taban.yerel && pt.taban.yerel.agirlik > 0
      ? [{ id: pt.id, ust: pt.taban.yerel.enFazla ?? Math.min(1, 2 * pt.taban.yerel.agirlik) }]
      : [],
  )

  const sandalye = new Int16Array(tur * K)
  const gecti = new Uint8Array(tur * K)
  const toplamPay = new Float32Array(tur * K)
  const bolgeToplam = new Float64Array(I * K)
  const birincilik = new Float64Array(I * K)
  // Bölge oy payı histogramı (√pay ölçeğinde KUTU kutu; tur ≤ 65.535)
  const payHistogram = new Uint16Array(I * K * KUTU)
  // Her turun bölge sandalyeleri (tipik turu sonradan seçmek için; bölge başına ≤ 255 sandalye)
  const bolgeTur = new Uint8Array(tur * I * K)

  const Ts = new Float64Array(K)
  const u = new Float64Array(nBolge * K)
  const degisken: Required<YapisalDegisken> = { egim: {}, guc: {}, yerel: {} }

  const delta = senaryoKaymasi(senaryo, taban)

  const katilimSapma = new Float64Array(I)
  const durumlar = new Float64Array(tur * 5)

  /** Bir tur: rng'nin o anki durumundan; bolgeOy verilirse bölge oyları yazılır */
  const birTur = (bolgeOy?: Float64Array) => {
    // 1) Ulusal şok
    const z0 = rng.t5()
    let toplam = 0
    for (let k = 0; k < K; k++) {
      if (T[k] <= 0) {
        Ts[k] = 0
        continue
      }
      const e = blokIsareti[k] * P.sigmaBlok * belirsizlik * z0 + sigmaUlusal[k] * rng.t5()
      Ts[k] = expit(logit(T[k]) + e)
      toplam += Ts[k]
    }
    for (let k = 0; k < K; k++) Ts[k] /= toplam

    // 2) Bölünme eğimi, demografi gücü ve yerel eğim λ
    for (const e of egimDagilimi) degisken.egim[e.id] = e.ort + P.sigmaBolunmeEgimi * rng.normal()
    for (const g of gucDagilimi) degisken.guc[g.id] = g.ust * rng.duzgun()
    for (const y of yerelDagilimi) degisken.yerel[y.id] = y.ust * rng.duzgun()

    // 5) Katılım şoku → bölge oy ağırlıkları (akış ve merkezleme de bu ağırlıklarla)
    const ku = P.sigmaKatilimUlusal * rng.normal()
    for (let i = 0; i < I; i++) katilimSapma[i] = ku + P.sigmaKatilimBolge * rng.normal()
    const ag = oyAgirliklari(taban, delta, katilimSapma)

    // 3) Yapısal adım + akış
    const p0 = yapisal(taban, partiler, Ts, degisken)
    const p = akis(p0, R, K, ag.w, Ts, theta)

    // 4) Coğrafi şok (yalnızca yurt içi bölgeler)
    for (let r = 0; r < nBolge; r++) for (let k = 0; k < K; k++) u[r * K + k] = sigmaR[k] * rng.normal()
    for (let i = 0; i < I; i++) {
      const r = taban.nuts[i]
      let satir = 0
      for (let k = 0; k < K; k++) {
        const v = p[i * K + k]
        if (v <= 0) continue
        const q = expit(logit(v) + u[r * K + k] + sigmaD[k] * rng.normal())
        p[i * K + k] = q
        satir += q
      }
      for (let k = 0; k < K; k++) p[i * K + k] /= satir
    }

    // 6) Ulusal toplamlara yeniden merkezleme
    yenidenMerkezle(p, R, K, ag.w, Ts, 3)

    // 7) Baraj + D'Hondt
    const sonuc = sandalyeDagit({
      p, K, w: ag.w, A: ag.A, sandalye: taban.sandalye,
      partiler, ittifaklar, baraj: senaryo.baraj / 100, bolgeOy,
    })
    return { sonuc, p, katilim: ag.ulusalKatilim, A: ag.A, W: ag.w.reduce((a, v) => a + v, 0) }
  }

  for (let s = 0; s < tur; s++) {
    durumlar.set(rng.durumAl(), s * 5)
    const { sonuc, p, A, W } = birTur()
    // Bölge oy payı (yurt dışı payı eklenmiş, D'Hondt'a giren): (p_ik + (A/W) p_yd,k) / (1 + A/W)
    const ydOran = A / W
    for (let i = 0; i < I; i++) {
      for (let k = 0; k < K; k++) {
        const pay = (p[i * K + k] + ydOran * p[I * K + k]) / (1 + ydOran)
        const kutu = Math.min(KUTU - 1, Math.max(0, Math.floor(Math.sqrt(Math.max(0, pay)) * KUTU)))
        payHistogram[(i * K + k) * KUTU + kutu]++
      }
    }

    for (let k = 0; k < K; k++) {
      sandalye[s * K + k] = sonuc.sandalye[k]
      gecti[s * K + k] = sonuc.gecti[k]
      toplamPay[s * K + k] = sonuc.toplamPay[k]
    }
    for (let i = 0; i < I; i++) {
      let enIyi = 0
      for (let k = 0; k < K; k++) {
        bolgeToplam[i * K + k] += sonuc.bolgeSandalye[i * K + k]
        bolgeTur[s * I * K + i * K + k] = sonuc.bolgeSandalye[i * K + k]
        if (p[i * K + k] > p[i * K + enIyi]) enIyi = k
      }
      birincilik[i * K + enIyi] += 1
    }
    if (ilerleme && (s + 1) % 500 === 0) ilerleme(s + 1)
  }

  const bolgeOrtSandalye = new Float32Array(I * K)
  const bolgeBirincilik = new Float32Array(I * K)
  const bolgePayOrtanca = new Float32Array(I * K)
  const bolgePayAlt = new Float32Array(I * K)
  const bolgePayUst = new Float32Array(I * K)
  for (let n = 0; n < I * K; n++) {
    bolgeOrtSandalye[n] = bolgeToplam[n] / tur
    bolgeBirincilik[n] = birincilik[n] / tur
    const h = payHistogram.subarray(n * KUTU, (n + 1) * KUTU)
    bolgePayAlt[n] = histogramYuzdelik(h, tur, 0.05)
    bolgePayOrtanca[n] = histogramYuzdelik(h, tur, 0.5)
    bolgePayUst[n] = histogramYuzdelik(h, tur, 0.95)
  }
  const gruplar = ittifaklar
    .map((it) => it.partiler.map((id) => partiler.findIndex((pt) => pt.id === id)).filter((k) => k >= 0))
    .filter((g) => g.length)
  const tipikTur = tipikTurBul(sandalye, tur, K, gruplar)
  const tipikBolgeSandalye = bolgeTur.slice(tipikTur * I * K, (tipikTur + 1) * I * K)
  // Tipik turu aynı rastgele sayılarla yeniden oyna: bölge oyları her turda saklanmaz
  rng.durumKur(durumlar.subarray(tipikTur * 5, tipikTur * 5 + 5))
  const tipikBolgeOy = new Float64Array(I * K)
  const tekrar = birTur(tipikBolgeOy)
  for (let n = 0; n < I * K; n++) {
    if (tekrar.sonuc.bolgeSandalye[n] !== tipikBolgeSandalye[n]) throw new Error('Tipik tur yeniden üretilemedi')
  }
  return {
    tipikTur,
    tipikBolgeSandalye,
    tipikBolgeOy,
    tipikToplamOy: ulusalOy(tipikBolgeOy, I, K),
    tipikGecti: tekrar.sonuc.gecti,
    tipikKatilim: tekrar.katilim,
    partiler: partiler.map((pt) => pt.id),
    tur,
    sandalye,
    gecti,
    toplamPay,
    bolgeOrtSandalye,
    bolgeBirincilik,
    bolgePayOrtanca,
    bolgePayAlt,
    bolgePayUst,
    merkezPay: T,
  }
}
