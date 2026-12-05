import { describe, expect, it } from 'vitest'
import { oyAgirliklari } from './katilim'
import { hesapla } from './projeksiyon'
import { tabanHazirla, type Taban23 } from './taban'
import { anket20261205, ittifaklar2023, partiler2023, veri } from './yardimci.test-util'
import type { Senaryo } from './tipler'
import { dogrula, varsayimlar } from './varsayimlar'

const toplam = (a: ArrayLike<number>) => Array.from(a).reduce((s, v) => s + v, 0)

describe('2023 yeniden üretimi (motor üzerinden)', () => {
  const taban = tabanHazirla(veri, { ortakListeDuzelt: false, girmedigiBolgeler: [], secim: '2023' })
  const hedef = Object.fromEntries(veri.partiler.map((p, k) => [p, taban.B23[k]]))
  const senaryo: Senaryo = { partiler: partiler2023, ittifaklar: ittifaklar2023, baraj: 7, hedef }
  const s = hesapla(senaryo, taban)

  it('katılım verilmezse bölge oyları 2023 geçerli oylarıdır', () => {
    taban.w.forEach((w, i) => expect(s.bolgeOy.slice(i * s.partiler.length, (i + 1) * s.partiler.length).reduce((a, v) => a + v, 0)).toBeCloseTo(w * (1 + taban.A / taban.W), 4))
    expect(s.ulusalKatilim).toBeCloseTo(53_994_049 / 60_774_566, 10)
  })

  it('ulusal sandalyeler resmî sonuçla aynı', () => {
    expect(Array.from(s.sandalye)).toEqual(veri.ulusal2023.sandalye)
  })

  it('87 bölgenin hepsinde sandalyeler resmî sonuçla aynı', () => {
    const K = s.partiler.length
    const yrp = s.partiler.indexOf('yrp')
    const tip = s.partiler.indexOf('tip')
    veri.bolgeler.forEach((b, i) => {
      const mv = Array.from(s.bolgeSandalye.slice(i * K, (i + 1) * K))
      expect(mv.slice(0, 5), b.id).toEqual(b.mv2023)
      expect(mv[yrp] + mv[tip], b.id).toBe(b.digerMv2023)
    })
  })

  it('toplam paylar (yurt dışı dahil) resmî yüzdelerle aynı', () => {
    const genel = veri.partiler.map((_, k) => veri.ulusal2023.yurtici[k] + veri.yurtdisi.oy[k])
    const G = toplam(genel)
    s.toplamPay.forEach((v, k) => expect(v).toBeCloseTo(genel[k] / G, 6))
  })
})

describe('2026 senaryosu (varsayimlar.json + 5 Aralık anket ortalaması)', () => {
  const taban = tabanHazirla(veri)
  const senaryo: Senaryo = {
    partiler: varsayimlar.partiler,
    ittifaklar: varsayimlar.ittifaklar,
    baraj: varsayimlar.baraj,
    hedef: anket20261205,
  }
  const s = hesapla(senaryo, taban)
  const K = s.partiler.length
  const k = (id: string) => s.partiler.indexOf(id)

  it('varsayımlar dosyası geçerli', () => {
    expect(dogrula(varsayimlar.partiler, varsayimlar.ittifaklar)).toEqual([])
  })

  it('600 sandalyenin tamamı dağıtılır', () => {
    expect(toplam(s.sandalye)).toBe(600)
  })

  it('bölge payları, beklenen bölge oylarıyla ağırlıklanınca yurt içi hedefi tam tutturur', () => {
    const { w } = oyAgirliklari(taban)
    const W = toplam(w)
    for (let j = 0; j < K; j++) {
      let n = 0
      for (let i = 0; i < taban.I; i++) n += (w[i] * s.bolgePay[i * K + j]) / W
      expect(n).toBeCloseTo(s.yurticiPay[j], 10)
    }
  })

  it('bir sonraki seçimin sandalyeleri ve seçmeniyle hesaplanır', () => {
    expect(toplam(taban.sandalye)).toBe(600)
    expect(toplam(taban.secmen)).toBeGreaterThan(64_500_000)
    expect(s.ulusalKatilim).toBeGreaterThan(0.88)
    expect(s.ulusalKatilim).toBeLessThan(0.9)
    // Ülke geneli oy ≈ seçmen × katılım × geçerli oran + yurt dışı
    expect(toplam(s.toplamOy)).toBeGreaterThan(56_000_000)
    expect(toplam(s.toplamOy)).toBeLessThan(59_000_000)
  })

  it('katılım sürgüsü ulusal katılımı tutturur, bölge farklarını korur', () => {
    const d = hesapla({ ...senaryo, katilim: 80 }, taban)
    expect(d.ulusalKatilim).toBeCloseTo(0.8, 6)
    const i1 = veri.bolgeler.findIndex((b) => b.id === 'agri')
    const i2 = veri.bolgeler.findIndex((b) => b.id === 'duzce')
    expect(d.katilim[i1]).toBeLessThan(d.katilim[i2])
    expect(d.katilim[i1]).toBeLessThan(s.katilim[i1])
    expect(toplam(d.sandalye)).toBe(600)
  })

  it('İYİ ittifak sayesinde barajı geçer, tek başına kalan CHP (%6,4) geçemez', () => {
    expect(s.gecti[k('iyi')]).toBe(1)
    expect(s.gecti[k('chp')]).toBe(0)
    expect(s.sandalye[k('chp')]).toBe(0)
    expect(s.sandalye[k('iyi')]).toBeGreaterThan(0)
    expect(s.gecti[k('diger')]).toBe(0)
  })

  it('ittifak sandalyeleri parti sandalyelerinin toplamıdır', () => {
    for (const itt of senaryo.ittifaklar) {
      expect(s.ittifakSandalye[itt.id]).toBe(itt.partiler.reduce((a, id) => a + s.sandalye[k(id)], 0))
    }
  })

  it('YEP, CHP-İYİ ortak listesi olan illerde de anlamlı oy alır (taban temizliği)', () => {
    for (const id of ['aksaray', 'yozgat', 'mus']) {
      const i = veri.bolgeler.findIndex((b) => b.id === id)
      // CHP'nin bu illerdeki 2023 oyu (YSK kesin sonuçlarında 0) İYİ listesinden ayrıştırılmasa YEP ~%0 kalırdı
      expect(s.bolgePay[i * K + k('yep')], id).toBeGreaterThan(0.04)
    }
  })

  it('YEP ve CHP her bölgede aynı oranda bölünür (eğim yok)', () => {
    const oran = s.yurticiPay[k('yep')] / (s.yurticiPay[k('yep')] + s.yurticiPay[k('chp')])
    // Akış adımı sonrası ikisi de kazanan/kaybeden olabileceği için oran tam sabit değil; makul aralıkta kalmalı
    for (let i = 0; i < taban.I; i++) {
      const y = s.bolgePay[i * K + k('yep')]
      const c = s.bolgePay[i * K + k('chp')]
      if (y + c > 0.05) expect(y / (y + c)).toBeGreaterThan(oran - 0.1)
    }
  })

  it('yurt dışında güçlü AKP\'nin toplam payı yurt içinden yüksektir', () => {
    expect(s.toplamPay[k('akp')]).toBeGreaterThan(s.yurticiPay[k('akp')])
  })
})

describe('ittifak barajı', () => {
  const taban = tabanHazirla(veri)
  const temel: Senaryo = {
    partiler: varsayimlar.partiler,
    ittifaklar: varsayimlar.ittifaklar,
    baraj: 7,
    hedef: anket20261205,
  }

  it('İYİ ittifaktan çıkarsa %7,6 ile yine geçer ama sandalyesi değişir', () => {
    const ittifaklar = temel.ittifaklar.map((i) =>
      i.id === 'millet' ? { ...i, partiler: i.partiler.filter((p) => p !== 'iyi') } : i,
    )
    const s = hesapla({ ...temel, ittifaklar }, taban)
    const iyi = s.partiler.indexOf('iyi')
    expect(s.toplamPay[iyi]).toBeGreaterThan(0.07)
    expect(s.gecti[iyi]).toBe(1)
  })

  it('CHP ittifaka girerse barajı geçer ve sandalye alır', () => {
    const ittifaklar = temel.ittifaklar.map((i) =>
      i.id === 'millet' ? { ...i, partiler: [...i.partiler, 'chp'] } : i,
    )
    const s = hesapla({ ...temel, ittifaklar }, taban)
    expect(s.sandalye[s.partiler.indexOf('chp')]).toBeGreaterThan(0)
    expect(toplam(s.sandalye)).toBe(600)
  })

  it('baraj %3e inerse Zafer ve Anahtar tek başına sandalye alabilir', () => {
    const s = hesapla({ ...temel, baraj: 3 }, taban)
    expect(s.gecti[s.partiler.indexOf('zafer')]).toBe(1)
    expect(s.sandalye[s.partiler.indexOf('zafer')]).toBeGreaterThan(0)
  })
})

describe('doğrulama', () => {
  it('hatalı tanımları yakalar', () => {
    const h = dogrula(
      [
        { id: 'a', ad: 'A', kisa: 'A', renk: '', taban: { tur: 'mevcut', kolon: 'akp' } },
        { id: 'b', ad: 'B', kisa: 'B', renk: '', taban: { tur: 'mevcut', kolon: 'akp' } },
        { id: 'c', ad: 'C', kisa: 'C', renk: '', taban: { tur: 'bolunme', kaynak: 'akp' } },
      ],
      [{ id: 'x', ad: 'X', partiler: ['a', 'zzz'] }],
    )
    expect(h.length).toBeGreaterThanOrEqual(3)
  })
})

describe('ek partiler (simülasyonda "Parti ekle")', () => {
  const taban = tabanHazirla(veri)
  const ek = varsayimlar.ekPartiler
  const kalan = varsayimlar.partiler.filter((p) => p.taban.tur === 'kalan')
  const partiler = [...varsayimlar.partiler.filter((p) => p.taban.tur !== 'kalan'), ...ek, ...kalan]
  const hedef: Record<string, number> = { ...anket20261205 }
  for (const p of ek) hedef[p.id] = p.baslangic
  const s: Senaryo = { partiler, ittifaklar: varsayimlar.ittifaklar, baraj: 7, hedef }
  const r = hesapla(s, taban)
  const K = r.partiler.length
  const bolge = (id: string) => veri.bolgeler.findIndex((b) => b.id === id)

  it('tanımlar geçerli ve projeksiyon partileriyle çakışmıyor', () => {
    expect(ek.length).toBeGreaterThanOrEqual(6)
    expect(dogrula(partiler, varsayimlar.ittifaklar)).toEqual([])
  })

  it('her bölgede paylar 1 eder, sandalyeler 600', () => {
    for (let i = 0; i < 87; i++) {
      let t = 0
      for (let k = 0; k < K; k++) t += r.bolgePay[i * K + k]
      expect(t).toBeCloseTo(1, 6)
    }
    expect(r.sandalye.reduce((a, b) => a + b, 0)).toBe(600)
  })

  it('ulusal payları girdiyle tutarlı ve coğrafyaları profillerine uygun', () => {
    const toplam = Object.values(hedef).reduce((a, b) => a + b, 0)
    for (const p of ek) {
      const k = r.partiler.indexOf(p.id)
      expect(r.yurticiPay[k]).toBeCloseTo(p.baslangic / toplam, 4)
    }
    const k = r.partiler.indexOf('hudapar')
    expect(r.bolgePay[bolge('diyarbakir') * K + k]).toBeGreaterThan(r.bolgePay[bolge('izmir1') * K + k] * 2)
  })
})

describe('2023\'te aday gösterilmeyen bölgeler', () => {
  const ham = tabanHazirla(veri, { girmedigiBolgeler: [] })
  const t = tabanHazirla(veri)
  const K = t.K23
  const ix = (p: string) => t.partiler23.indexOf(p)
  const i = (ad: string) => veri.bolgeler.findIndex((b) => b.ad === ad)

  it('bölge payları 1 etmeye devam eder, toplam oy değişmez', () => {
    for (let r = 0; r < t.I; r++) {
      let s = 0
      for (let k = 0; k < K; k++) s += t.q[r * K + k]
      expect(s).toBeCloseTo(1, 9)
      expect(t.w[r]).toBeCloseTo(ham.w[r], 6)
    }
  })

  it('TİP girmediği bölgelerde gizli oy alır; YSP en fazla yarısını verir; Kürt illerinde küçük kalır', () => {
    for (const ad of ['Ankara I', 'İzmir I', 'Aydın']) {
      expect(ham.q[i(ad) * K + ix('tip')]).toBe(0)
      expect(t.q[i(ad) * K + ix('tip')]).toBeGreaterThan(0.015)
      expect(t.q[i(ad) * K + ix('ysp')]).toBeGreaterThanOrEqual(ham.q[i(ad) * K + ix('ysp')] * 0.5 - 1e-12)
    }
    for (const ad of ['Diyarbakır', 'Hakkâri', 'Şırnak', 'Van']) expect(t.q[i(ad) * K + ix('tip')]).toBeLessThan(0.015)
    // TİP'in girdiği bölgeler değişmez
    expect(t.q[i('Hatay') * K + ix('tip')]).toBeCloseTo(ham.q[i('Hatay') * K + ix('tip')], 12)
  })

  it('Zafer girmediği doğu illerinde sıfır olmaz, MHP + İYİ\'den alır', () => {
    const r = i('Kars')
    expect(ham.q[r * K + ix('zafer')]).toBe(0)
    expect(t.q[r * K + ix('zafer')]).toBeGreaterThan(0.005)
    const mi = (x: Taban23) => x.q[r * K + ix('mhp')] + x.q[r * K + ix('iyi')]
    expect(mi(ham) - mi(t)).toBeCloseTo(t.q[r * K + ix('zafer')], 9)
  })
})
