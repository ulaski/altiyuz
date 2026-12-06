import { describe, expect, it } from 'vitest'
import { dhondt } from './dhondt'
import { histogramYuzdelik, simuleEt, sapmaUygula } from './montecarlo'
import { hesapla, hedefDizisi } from './projeksiyon'
import { blokOzeti, kosulluOzet, partiOzetleri } from './ozet'
import { Rastgele } from './rastgele'
import { tabanHazirla } from './taban'
import type { Senaryo } from './tipler'
import { varsayimlar } from './varsayimlar'
import { anket20261205, ittifaklar2023, partiler2023, veri } from './yardimci.test-util'

describe('rastgele sayı üreteci', () => {
  it('aynı tohum aynı diziyi verir', () => {
    const a = new Rastgele(42)
    const b = new Rastgele(42)
    for (let i = 0; i < 100; i++) expect(a.duzgun()).toBe(b.duzgun())
  })

  it('normal ve t5 birim varyanslı', () => {
    const r = new Rastgele(7)
    const n = 200_000
    for (const f of [() => r.normal(), () => r.t5()]) {
      let s = 0
      let s2 = 0
      for (let i = 0; i < n; i++) {
        const v = f()
        s += v
        s2 += v * v
      }
      expect(Math.abs(s / n)).toBeLessThan(0.01)
      expect(s2 / n).toBeGreaterThan(0.95)
      expect(s2 / n).toBeLessThan(1.05)
    }
  })
})

describe('Monte Carlo — 2023 kalibrasyonu (araştırma raporu §6.4 ile karşılaştırma)', () => {
  // Rapor: girdi = 2023 gerçek yurt içi payları; AKP medyan 266 (224–300), P(Cumhur ≥ 301) = 0,80
  const taban = tabanHazirla(veri, { ortakListeDuzelt: false, girmedigiBolgeler: [], secim: '2023' })
  const hedef = Object.fromEntries(veri.partiler.map((p, k) => [p, taban.B23[k]]))
  const partiler = partiler2023.map((p) => (['akp', 'mhp', 'yrp', 'bbp'].includes(p.id) ? { ...p, hukumet: true } : p))
  const senaryo: Senaryo = { partiler, ittifaklar: ittifaklar2023, baraj: 7, hedef }
  const mc = simuleEt(senaryo, taban, { tur: 2000 })
  const oz = Object.fromEntries(partiOzetleri(mc).map((o) => [o.id, o]))

  it('her turda 600 sandalye dağıtılır', () => {
    const K = mc.partiler.length
    for (let s = 0; s < mc.tur; s++) {
      let t = 0
      for (let k = 0; k < K; k++) t += mc.sandalye[s * K + k]
      expect(t).toBe(600)
    }
  })

  it('tipik turun bölge sandalyeleri o turun parti toplamlarını verir', () => {
    const K = mc.partiler.length
    const I = mc.tipikBolgeSandalye.length / K
    expect(I).toBe(87)
    for (let k = 0; k < K; k++) {
      let t = 0
      for (let i = 0; i < I; i++) t += mc.tipikBolgeSandalye[i * K + k]
      expect(t).toBe(mc.sandalye[mc.tipikTur * K + k])
    }
  })

  it('tipik turun bölge oyları D\'Hondt ile o turun bölge sandalyelerini verir', () => {
    const K = mc.partiler.length
    for (let i = 0; i < taban.I; i++) {
      const oy = Array.from({ length: K }, (_, k) => (mc.tipikGecti[k] ? mc.tipikBolgeOy[i * K + k] : 0))
      expect(dhondt(oy, taban.sandalye[i])).toEqual(Array.from(mc.tipikBolgeSandalye.slice(i * K, (i + 1) * K)))
    }
    const G = mc.tipikToplamOy.reduce((a, v) => a + v, 0)
    mc.tipikToplamOy.forEach((v, k) => expect(v / G).toBeCloseTo(mc.toplamPay[mc.tipikTur * K + k], 5))
    expect(mc.tipikKatilim).toBeGreaterThan(0.85)
    expect(mc.tipikKatilim).toBeLessThan(0.93)
  })

  it('tipik tur çoğunluk desenine uyar: yarıdan fazla turda sandalye alan parti orada da sandalye alır', () => {
    const K = mc.partiler.length
    mc.partiler.forEach((id, k) => {
      let girdi = 0
      for (let s = 0; s < mc.tur; s++) if (mc.sandalye[s * K + k] > 0) girdi++
      expect(mc.sandalye[mc.tipikTur * K + k] > 0).toBe(girdi >= mc.tur / 2)
    })
  })

  it('tipik turda her parti 90% aralığının içinde, büyük partiler ortancaya yakın', () => {
    const K = mc.partiler.length
    mc.partiler.forEach((id, k) => {
      const v = mc.sandalye[mc.tipikTur * K + k]
      const d = oz[id].sandalye
      expect(v).toBeGreaterThanOrEqual(Math.floor(d.alt))
      expect(v).toBeLessThanOrEqual(Math.ceil(d.ust))
      if (d.medyan >= 50) expect(Math.abs(v - d.medyan)).toBeLessThanOrEqual(Math.max(8, d.medyan * 0.04))
    })
  })

  it('AKP medyanı ve aralığı raporla uyumlu', () => {
    expect(oz.akp.sandalye.medyan).toBeGreaterThan(255)
    expect(oz.akp.sandalye.medyan).toBeLessThan(277)
    expect(oz.akp.sandalye.ust - oz.akp.sandalye.alt).toBeGreaterThan(50)
    expect(oz.akp.sandalye.ust - oz.akp.sandalye.alt).toBeLessThan(110)
  })

  it('Cumhur çoğunluk olasılığı raporla uyumlu ve gerçek sonuç (323) dağılımın içinde', () => {
    const c = blokOzeti(mc, ['akp', 'mhp', 'yrp', 'bbp'])
    expect(c.olasilik[301]).toBeGreaterThan(0.65)
    expect(c.olasilik[301]).toBeLessThan(0.92)
    expect(c.sandalye.alt).toBeLessThan(323)
    expect(c.sandalye.ust).toBeGreaterThan(323)
  })

  it('ulusal pay belirsizliği raporla aynı büyüklükte (AKP SD ≈ 2,9 puan)', () => {
    const K = mc.partiler.length
    const k = mc.partiler.indexOf('akp')
    let s = 0
    let s2 = 0
    for (let t = 0; t < mc.tur; t++) {
      const v = mc.toplamPay[t * K + k] * 100
      s += v
      s2 += v * v
    }
    const sd = Math.sqrt(s2 / mc.tur - (s / mc.tur) ** 2)
    expect(sd).toBeGreaterThan(2.0)
    expect(sd).toBeLessThan(4.0)
  })
})

describe('Monte Carlo — 2026 senaryosu', () => {
  const taban = tabanHazirla(veri)
  const senaryo: Senaryo = {
    partiler: varsayimlar.partiler,
    // A senaryosu (DEVA/Saadet yok, CHP Cumhur'da)
    ittifaklar: varsayimlar.senaryolar[0].ittifaklar,
    baraj: varsayimlar.baraj,
    hedef: anket20261205,
  }

  it('aynı tohumla tekrarlanabilir', () => {
    const a = simuleEt(senaryo, taban, { tur: 200, tohum: 1 })
    const b = simuleEt(senaryo, taban, { tur: 200, tohum: 1 })
    expect(Array.from(a.sandalye)).toEqual(Array.from(b.sandalye))
  })

  it('bölge oy payı aralığı: alt ≤ ortanca ≤ üst, ortanca merkez senaryoya yakın, tipik tur çoğunlukla aralıkta', () => {
    const mc = simuleEt(senaryo, taban, { tur: 1500 })
    const det = hesapla(senaryo, taban)
    const K = mc.partiler.length
    let icinde = 0
    let n = 0
    for (let i = 0; i < taban.I; i++) {
      let top = 0
      for (let k = 0; k < K; k++) top += mc.tipikBolgeOy[i * K + k]
      for (const id of ['akp', 'yep', 'dem', 'chp']) {
        const k = mc.partiler.indexOf(id)
        const j = i * K + k
        expect(mc.bolgePayAlt[j]).toBeLessThanOrEqual(mc.bolgePayOrtanca[j])
        expect(mc.bolgePayOrtanca[j]).toBeLessThanOrEqual(mc.bolgePayUst[j])
        const merkez = det.bolgeOy[j] / det.bolgeOy.slice(i * K, (i + 1) * K).reduce((a, v) => a + v, 0)
        expect(Math.abs(mc.bolgePayOrtanca[j] - merkez)).toBeLessThan(0.02 + 0.1 * merkez)
        const t = mc.tipikBolgeOy[j] / top
        if (t >= mc.bolgePayAlt[j] && t <= mc.bolgePayUst[j]) icinde++
        n++
      }
    }
    // %80 aralık: tipik turun bölge payları kabaca %80'inde aralıkta
    expect(icinde / n).toBeGreaterThan(0.65)
  })

  it('anket ortalamasının belirsizliği ulusal dağılımı genişletir', () => {
    const sd = (mc: ReturnType<typeof simuleEt>, id: string) => {
      const K = mc.partiler.length
      const k = mc.partiler.indexOf(id)
      const v = Array.from({ length: mc.tur }, (_, s) => mc.toplamPay[s * K + k])
      const m = v.reduce((a, x) => a + x, 0) / v.length
      return Math.sqrt(v.reduce((a, x) => a + (x - m) ** 2, 0) / v.length)
    }
    const yalin = simuleEt(senaryo, taban, { tur: 1500 })
    const genis = simuleEt(senaryo, taban, { tur: 1500, anketSd: { akp: 1.06, yep: 1.18 } })
    expect(sd(genis, 'akp')).toBeGreaterThan(sd(yalin, 'akp') * 1.03)
    expect(sd(genis, 'akp')).toBeLessThan(sd(yalin, 'akp') * 1.3)
  })

  it('histogram yüzdeliği', () => {
    const h = new Uint16Array(400)
    h[Math.floor(Math.sqrt(0.25) * 400)] = 10 // hepsi %25 civarında
    expect(histogramYuzdelik(h, 10, 0.5)).toBeCloseTo(0.25, 2)
  })

  it('MC medyanları deterministik projeksiyona yakın', () => {
    const mc = simuleEt(senaryo, taban, { tur: 1500 })
    const det = hesapla(senaryo, taban)
    const oz = partiOzetleri(mc)
    for (const id of ['akp', 'yep', 'dem']) {
      const k = det.partiler.indexOf(id)
      const o = oz.find((x) => x.id === id)!
      expect(Math.abs(o.sandalye.medyan - det.sandalye[k]), id).toBeLessThan(15)
    }
  })

  it('tek başına kalan CHP ve İYİ için baraj belirsizliği ve koşullu sonuçlar', () => {
    // Araştırma prototipi: Cumhur = AKP + MHP, diğerleri tek başına → P(İYİ ≥ 7) ≈ 0,63, P(CHP ≥ 7) ≈ 0,27
    const yalniz: Senaryo = { ...senaryo, ittifaklar: [{ id: 'cumhur', ad: 'Cumhur', partiler: ['akp', 'mhp'] }] }
    const mc = simuleEt(yalniz, taban, { tur: 2000 })
    const oz = Object.fromEntries(partiOzetleri(mc).map((o) => [o.id, o]))
    expect(oz.iyi.pGecti).toBeGreaterThan(0.45)
    expect(oz.iyi.pGecti).toBeLessThan(0.8)
    expect(oz.chp.pGecti).toBeGreaterThan(0.12)
    expect(oz.chp.pGecti).toBeLessThan(0.42)
    const k = kosulluOzet(mc, 'iyi', ['akp', 'mhp'])
    expect(k.gecerse && k.gecmezse).toBeTruthy()
    // İYİ barajı geçemezse onun oyları sandalyeye dönüşmez → Cumhur'un çoğunluk olasılığı artar
    expect(k.gecmezse!.olasilik[301]).toBeGreaterThan(k.gecerse!.olasilik[301])
  })

  it('tarihsel sapma hükümet bloğunu güçlendirir, toplamı korur', () => {
    const T = hedefDizisi(senaryo)
    const S = sapmaUygula(senaryo.partiler, T, 2)
    expect(S.reduce((a, v) => a + v, 0)).toBeCloseTo(1, 12)
    const yep = senaryo.partiler.findIndex((p) => p.id === 'yep')
    expect(T[yep] - S[yep]).toBeCloseTo(0.02, 12)
    const a = blokOzeti(simuleEt(senaryo, taban, { tur: 800 }), ['akp', 'mhp', 'yrp', 'bbp'])
    const b = blokOzeti(simuleEt(senaryo, taban, { tur: 800, tarihselSapma: true }), ['akp', 'mhp', 'yrp', 'bbp'])
    expect(b.sandalye.medyan).toBeGreaterThan(a.sandalye.medyan)
  })

  it('5000 tur makul sürede biter', () => {
    const t0 = performance.now()
    simuleEt(senaryo, taban, { tur: 5000 })
    expect(performance.now() - t0).toBeLessThan(8000)
  })
})
