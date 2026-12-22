import { describe, expect, it } from 'vitest'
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

  it('uzlaşı meclisi: bölge satırları kontenjanı, sütunlar parti sayılarını, toplam 600 verir', () => {
    const K = mc.partiler.length
    const I = mc.uzlasiBolgeSandalye.length / K
    expect(I).toBe(87)
    expect(mc.uzlasiSandalye.reduce((a, v) => a + v, 0)).toBe(600)
    for (let i = 0; i < I; i++) {
      let t = 0
      for (let k = 0; k < K; k++) t += mc.uzlasiBolgeSandalye[i * K + k]
      expect(t).toBe(taban.sandalye[i])
    }
    for (let k = 0; k < K; k++) {
      let t = 0
      for (let i = 0; i < I; i++) t += mc.uzlasiBolgeSandalye[i * K + k]
      expect(t).toBe(mc.uzlasiSandalye[k])
    }
  })

  it('uzlaşı meclisi: aynı bölgede oyu (ortanca) yüksek olan parti daha az sandalye almaz', () => {
    const K = mc.partiler.length
    const I = mc.uzlasiBolgeSandalye.length / K
    const ters: string[] = []
    for (let i = 0; i < I; i++)
      for (let a = 0; a < K; a++)
        for (let c = 0; c < K; c++) {
          const n = (k: number) => i * K + k
          if (mc.bolgeOrtSandalye[n(a)] <= 0 || mc.bolgeOrtSandalye[n(c)] <= 0) continue
          // Uzlaşı meclisinde sandalyesiz parti barajı geçmemiş sayılır: bölgede oyu yüksek olsa da 0
          if (mc.uzlasiSandalye[a] <= 0 || mc.uzlasiSandalye[c] <= 0) continue
          if (mc.bolgePayOrtanca[n(a)] > mc.bolgePayOrtanca[n(c)] && mc.uzlasiBolgeSandalye[n(a)] < mc.uzlasiBolgeSandalye[n(c)])
            ters.push(`${i}: ${mc.partiler[a]} < ${mc.partiler[c]}`)
        }
    expect(ters).toEqual([])
  })

  it('uzlaşı meclisi: her bölge hücresi ortalama sandalyenin tabanı ya da tavanı; hiç kazanılmamış hücre boş', () => {
    for (let n = 0; n < mc.uzlasiBolgeSandalye.length; n++) {
      const m = mc.bolgeOrtSandalye[n]
      const x = mc.uzlasiBolgeSandalye[n]
      expect(Math.abs(x - m)).toBeLessThan(1)
      if (m === 0) expect(x).toBe(0)
    }
  })

  it('uzlaşı meclisi çoğunluk desenine uyar: turların yarısından azında sandalye alan parti 0', () => {
    const K = mc.partiler.length
    mc.partiler.forEach((id, k) => {
      let girdi = 0
      for (let s = 0; s < mc.tur; s++) if (mc.sandalye[s * K + k] > 0) girdi++
      if (girdi < mc.tur * 0.45) expect(mc.uzlasiSandalye[k], id).toBe(0)
      if (girdi > mc.tur * 0.55) expect(mc.uzlasiSandalye[k], id).toBeGreaterThan(0)
    })
  })

  it('uzlaşı meclisinde her parti %90 aralığının içinde ve ortancasına yakın', () => {
    const K = mc.partiler.length
    mc.partiler.forEach((id, k) => {
      const v = mc.uzlasiSandalye[k]
      const d = oz[id].sandalye
      expect(v).toBeGreaterThanOrEqual(Math.floor(d.alt))
      expect(v).toBeLessThanOrEqual(Math.ceil(d.ust))
      expect(Math.abs(v - d.medyan), id).toBeLessThanOrEqual(Math.max(4, d.medyan * 0.03))
    })
    void K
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

describe('Uzlaşı meclisi — rastgele simülasyon girdileri', () => {
  // Simülasyon modunda kullanıcı her türlü oy ve barajı verebilir: bölge dağılımı her durumda oy sırasına uymalı,
  // satır ve sütun toplamları tutmalı
  const taban = tabanHazirla(veri)
  const r = new Rastgele(99)
  for (let s = 0; s < 6; s++) {
    const hedef: Record<string, number> = {}
    for (const [p, v] of Object.entries(anket20261205)) hedef[p] = Math.max(0.3, v * Math.exp(0.35 * r.normal()))
    const baraj = [7, 10, 5, 3, 10, 7][s]
    const ittifaklar = varsayimlar.senaryolar[s % varsayimlar.senaryolar.length].ittifaklar
    it(`girdi ${s + 1} (baraj %${baraj})`, () => {
      const mc = simuleEt({ partiler: varsayimlar.partiler, ittifaklar, baraj, hedef }, taban, { tur: 600, tohum: s + 1 })
      const K = mc.partiler.length
      const ters: string[] = []
      for (let i = 0; i < taban.I; i++) {
        let satir = 0
        for (let a = 0; a < K; a++) {
          satir += mc.uzlasiBolgeSandalye[i * K + a]
          for (let c = 0; c < K; c++) {
            if (mc.uzlasiSandalye[a] <= 0 || mc.uzlasiSandalye[c] <= 0) continue
            if (mc.bolgeOrtSandalye[i * K + a] <= 0 || mc.bolgeOrtSandalye[i * K + c] <= 0) continue
            if (mc.bolgePayOrtanca[i * K + a] > mc.bolgePayOrtanca[i * K + c] && mc.uzlasiBolgeSandalye[i * K + a] < mc.uzlasiBolgeSandalye[i * K + c])
              ters.push(`${i}: ${mc.partiler[a]} < ${mc.partiler[c]}`)
          }
        }
        expect(satir).toBe(taban.sandalye[i])
      }
      expect(ters).toEqual([])
      for (let k = 0; k < K; k++) {
        let t = 0
        for (let i = 0; i < taban.I; i++) t += mc.uzlasiBolgeSandalye[i * K + k]
        expect(t).toBe(mc.uzlasiSandalye[k])
      }
    })
  }
})

describe('Monte Carlo — 2026 senaryosu', () => {
  const taban = tabanHazirla(veri)
  const senaryo: Senaryo = {
    partiler: varsayimlar.partiler,
    // Beklenen ittifaklar; ek partiler (DEVA, Saadet) bu testte yok
    ittifaklar: varsayimlar.senaryolar[0].ittifaklar,
    baraj: varsayimlar.baraj,
    hedef: anket20261205,
  }

  it('aynı tohumla tekrarlanabilir', () => {
    const a = simuleEt(senaryo, taban, { tur: 200, tohum: 1 })
    const b = simuleEt(senaryo, taban, { tur: 200, tohum: 1 })
    expect(Array.from(a.sandalye)).toEqual(Array.from(b.sandalye))
  })

  it('bölge oy payı aralığı: alt ≤ ortanca ≤ üst, ortanca merkez senaryoya yakın, ortancaların toplamı ≈ 1', () => {
    const mc = simuleEt(senaryo, taban, { tur: 1500 })
    const det = hesapla(senaryo, taban)
    const K = mc.partiler.length
    for (let i = 0; i < taban.I; i++) {
      let top = 0
      for (let k = 0; k < K; k++) top += mc.bolgePayOrtanca[i * K + k]
      // Arayüz ortancaları bölgede 1'e ölçekler (durum.aktifOylar); ölçek küçük kalmalı
      expect(Math.abs(top - 1)).toBeLessThan(0.08)
      for (const id of ['akp', 'yep', 'dem', 'chp']) {
        const k = mc.partiler.indexOf(id)
        const j = i * K + k
        expect(mc.bolgePayAlt[j]).toBeLessThanOrEqual(mc.bolgePayOrtanca[j])
        expect(mc.bolgePayOrtanca[j]).toBeLessThanOrEqual(mc.bolgePayUst[j])
        const merkez = det.bolgeOy[j] / det.bolgeOy.slice(i * K, (i + 1) * K).reduce((a, v) => a + v, 0)
        expect(Math.abs(mc.bolgePayOrtanca[j] - merkez)).toBeLessThan(0.02 + 0.1 * merkez)
      }
    }
  })

  it('CHP–YENİ: toplam ve oran ayrı şoklanır; oranın logit yayılımı anketlerdeki oynaklığa yakın', () => {
    const mc = simuleEt(senaryo, taban, { tur: 3000 })
    const K = mc.partiler.length
    const c = mc.partiler.indexOf('chp')
    const y = mc.partiler.indexOf('yep')
    const oran = Array.from({ length: mc.tur }, (_, s) => {
      const r = mc.toplamPay[s * K + c] / (mc.toplamPay[s * K + c] + mc.toplamPay[s * K + y])
      return Math.log(r / (1 - r))
    })
    const top = Array.from({ length: mc.tur }, (_, s) => mc.toplamPay[s * K + c] + mc.toplamPay[s * K + y])
    const sd = (v: number[]) => {
      const m = v.reduce((a, x) => a + x, 0) / v.length
      return Math.sqrt(v.reduce((a, x) => a + (x - m) ** 2, 0) / v.length)
    }
    // 15 Ekim'den beri 19 ankette CHP/(CHP+YENİ) logit SD ≈ 0,61; model σ = 0,45 + anket ortalaması belirsizliği
    expect(sd(oran)).toBeGreaterThan(0.4)
    expect(sd(oran)).toBeLessThan(0.8)
    // Toplam (CHP + YENİ) oran şokundan etkilenmez: göreli yayılımı oranınkinden çok küçük
    expect(sd(top) / (top.reduce((a, x) => a + x, 0) / top.length)).toBeLessThan(0.15)
  })

  it('uzlaşı meclisi tohumdan tohuma kararlı ve ortancalara yakın', () => {
    const K = varsayimlar.partiler.length
    const gruplar = senaryo.ittifaklar
      .map((it) => it.partiler.map((id) => varsayimlar.partiler.findIndex((p) => p.id === id)).filter((k) => k >= 0))
      .filter((g) => g.length > 1)
    const ortanca = (v: number[]) => v.slice().sort((a, b) => a - b)[Math.floor(v.length / 2)]
    const goruldu: number[][] = []
    for (const tohum of [11, 12, 13]) {
      const mc = simuleEt(senaryo, taban, { tur: 3000, tohum })
      goruldu.push(Array.from(mc.uzlasiSandalye))
      for (let k = 0; k < K; k++) {
        const o = ortanca(Array.from({ length: mc.tur }, (_, r) => mc.sandalye[r * K + k]))
        expect(Math.abs(mc.uzlasiSandalye[k] - o), `${mc.partiler[k]} (tohum ${tohum})`).toBeLessThanOrEqual(o < 20 ? 3 : 6)
      }
      for (const g of gruplar) {
        const o = ortanca(Array.from({ length: mc.tur }, (_, r) => g.reduce((a, k) => a + mc.sandalye[r * K + k], 0)))
        const u = g.reduce((a, k) => a + mc.uzlasiSandalye[k], 0)
        expect(Math.abs(u - o), `blok (tohum ${tohum})`).toBeLessThanOrEqual(3)
      }
    }
    // Üç tohumda parti sayıları en çok 3 sandalye oynar (temsilî turda 15–19 oynuyordu)
    for (let k = 0; k < K; k++) {
      const v = goruldu.map((g) => g[k])
      expect(Math.max(...v) - Math.min(...v), varsayimlar.partiler[k].id).toBeLessThanOrEqual(3)
    }
  }, 60_000)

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
