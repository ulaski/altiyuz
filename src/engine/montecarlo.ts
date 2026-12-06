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
import { hedefDizisi, senaryoKaymasi } from './projeksiyon'
import { expit, logit, Rastgele } from './rastgele'
import { sandalyeDagit } from './sandalye'
import { uzlasiHedefi, uzlasiMatrisi } from './uzlasi'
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
   * Bölünen partilerin coğrafi eğim belirsizliği: eğimi tanımlı parti η ~ N(egim, σ) (σ partinin `egimSd`si,
   * yoksa bu değer); grubunda eğim tanımlı parti yoksa her üye η ~ N(0, σ). Demografik çarpanın gücü ~ U(0, 2 × guc).
   */
  sigmaBolunmeEgimi: 0.25,
  /**
   * Bölünen partilerin ulusal oranı: grup (ör. YENİ + CHP) toplamı tek parti gibi sarsılır, gruptaki paylar
   * ayrıca log-odds ölçeğinde N(0, σ) ile sarsılır (en büyük üye referans). Anket şirketleri CHP mirasının
   * toplamında anlaşıp bölüşümünde ayrışıyor (15 Ekim sonrası 19 ankette oran 0,06–0,34, logit SD 0,61;
   * iki partinin anket değerleri arasında korelasyon −0,75). σ yayılımın yaklaşık üçte ikisi: kalanı örneklem gürültüsü.
   */
  sigmaBolunmeOrani: 0.45,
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
   * Uzlaşı meclisi (bkz. uzlasi.ts): arayüzdeki sandalye sayıları. K: parti sandalyeleri (toplam 600), bloklar ve
   * ittifak içinde ortak yüzdelikle ortancalardan kurulur. Tek bir simülasyon turu değildir.
   */
  uzlasiSandalye: Int16Array
  /** I × K: uzlaşı meclisinin bölge sandalyeleri (satırlar kontenjanı, sütunlar uzlasiSandalye'yi verir) */
  uzlasiBolgeSandalye: Uint8Array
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
  // Ulusal şokta bölünme grupları: toplam bir şok, gruptaki oranlar ayrı şok. Grubun ulusal σ'sı toplamın
  // payından; ortalamanın belirsizliği üyelerinkinin karesel toplamı (korelasyon varsayılmaz, temkinli).
  const oranGruplari = [...bolunmeGruplari.values()]
    .map((uyeler) => uyeler.map((pt) => partiler.indexOf(pt)).filter((k) => T[k] > 0))
    .filter((g) => g.length > 1)
    .map((g) => {
      const toplam = g.reduce((a, k) => a + T[k], 0)
      const ref = g.reduce((a, k) => (T[k] > T[a] ? k : a), g[0])
      const t = Math.min(Math.max(toplam, 1e-4), 1 - 1e-4)
      const sd = Math.sqrt(g.reduce((a, k) => a + (anketSd[partiler[k].id] ?? 0) ** 2, 0))
      const tarihsel = P.a / Math.sqrt(t * (1 - t))
      const ortalama = sd / 100 / (t * (1 - t))
      return {
        uyeler: g,
        toplam,
        logOran: g.map((k) => Math.log(T[k] / T[ref])),
        isaret: blokIsareti[ref],
        sigma: Math.min(P.sigmaMaks, Math.sqrt(tarihsel * tarihsel + ortalama * ortalama)) * belirsizlik,
        ref,
      }
    })
  const grupta = new Uint8Array(K)
  for (const g of oranGruplari) for (const k of g.uyeler) grupta[k] = 1
  const oranSoku = new Float64Array(K)
  const egimDagilimi: { id: string; ort: number; sd: number }[] = []
  for (const uyeler of bolunmeGruplari.values()) {
    const egimli = uyeler.filter((pt) => pt.taban.tur === 'bolunme' && pt.taban.egim !== undefined)
    for (const pt of egimli.length ? egimli : uyeler) {
      const bt = pt.taban.tur === 'bolunme' ? pt.taban : undefined
      egimDagilimi.push({ id: pt.id, ort: bt?.egim ?? 0, sd: bt?.egimSd ?? P.sigmaBolunmeEgimi })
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
  // Bölge × parti sandalye sayısının dağılımı (uzlaşı meclisi her bölgede sık görülen sonuçları seçsin diye)
  const H = Math.max(...Array.from(taban.sandalye)) + 1
  const bolgeSayac = new Uint32Array(I * K * H)
  const birincilik = new Float64Array(I * K)
  // Bölge oy payı histogramı (√pay ölçeğinde KUTU kutu; tur ≤ 65.535)
  const payHistogram = new Uint16Array(I * K * KUTU)

  const Ts = new Float64Array(K)
  const u = new Float64Array(nBolge * K)
  const degisken: Required<YapisalDegisken> = { egim: {}, guc: {}, yerel: {} }

  const delta = senaryoKaymasi(senaryo, taban)

  const katilimSapma = new Float64Array(I)

  /** Bir tur: rng'nin o anki durumundan */
  const birTur = () => {
    // 1) Ulusal şok
    const z0 = rng.t5()
    let toplam = 0
    for (let k = 0; k < K; k++) {
      if (T[k] <= 0 || grupta[k]) {
        Ts[k] = 0
        continue
      }
      const e = blokIsareti[k] * P.sigmaBlok * belirsizlik * z0 + sigmaUlusal[k] * rng.t5()
      Ts[k] = expit(logit(T[k]) + e)
      toplam += Ts[k]
    }
    // Bölünme grupları: toplam şoku + gruptaki oran şoku (softmax, en büyük üye referans)
    for (const g of oranGruplari) {
      const e = g.isaret * P.sigmaBlok * belirsizlik * z0 + g.sigma * rng.t5()
      const Tg = expit(logit(g.toplam) + e)
      let payda = 0
      g.uyeler.forEach((k, j) => {
        oranSoku[k] = Math.exp(g.logOran[j] + (k === g.ref ? 0 : P.sigmaBolunmeOrani * belirsizlik * rng.normal()))
        payda += oranSoku[k]
      })
      for (const k of g.uyeler) {
        Ts[k] = (Tg * oranSoku[k]) / payda
        toplam += Ts[k]
      }
    }
    for (let k = 0; k < K; k++) Ts[k] /= toplam

    // 2) Bölünme eğimi, demografi gücü ve yerel eğim λ
    for (const e of egimDagilimi) degisken.egim[e.id] = e.ort + e.sd * rng.normal()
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
      partiler, ittifaklar, baraj: senaryo.baraj / 100,
    })
    return { sonuc, p, katilim: ag.ulusalKatilim, A: ag.A, W: ag.w.reduce((a, v) => a + v, 0) }
  }

  for (let s = 0; s < tur; s++) {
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
        bolgeSayac[(i * K + k) * H + sonuc.bolgeSandalye[i * K + k]]++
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
  const toplamSandalye = taban.sandalye.reduce((a, v) => a + v, 0)
  const { hedef } = uzlasiHedefi(sandalye, tur, K, gruplar, toplamSandalye)
  const uzlasiBolgeSandalye = uzlasiMatrisi(bolgeOrtSandalye, I, K, taban.sandalye, hedef, bolgePayOrtanca, { sayac: bolgeSayac, H, tur })
  return {
    uzlasiSandalye: Int16Array.from(hedef),
    uzlasiBolgeSandalye,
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
