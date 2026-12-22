import { describe, expect, it } from 'vitest'
import { oyAgirliklari } from './katilim'
import { hedefDizisi, hesapla } from './projeksiyon'
import { demografiCarpani, tabanHazirla, yapisal, yerelEgimliTaban, type Taban23 } from './taban'
import { anket20261205, ittifaklar2023, partiler2023, veri } from './yardimci.test-util'
import type { Senaryo } from './tipler'
import { dogrula, varsayimlar } from './varsayimlar'
import { ANKET_ORTALAMASI, senaryoBul, senaryoHedefi } from '../lib/varsayilanSenaryo'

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

/** Mekanik testler için sabit ittifak yapısı (varsayımlardaki senaryolardan bağımsız) */
const ITTIFAKLAR_SABIT = [
  { id: 'cumhur', ad: 'Cumhur İttifakı', partiler: ['akp', 'mhp', 'yrp', 'bbp'] },
  { id: 'millet', ad: 'Millet İttifakı', partiler: ['yep', 'iyi'] },
  { id: 'emek', ad: 'Emek ve Özgürlük İttifakı', partiler: ['dem', 'tip'] },
]

describe('2026 senaryosu (varsayimlar.json + 5 Aralık anket ortalaması)', () => {
  const taban = tabanHazirla(veri)
  const senaryo: Senaryo = {
    partiler: varsayimlar.partiler,
    ittifaklar: ITTIFAKLAR_SABIT,
    baraj: varsayimlar.baraj,
    hedef: anket20261205,
  }
  const s = hesapla(senaryo, taban)
  const K = s.partiler.length
  const k = (id: string) => s.partiler.indexOf(id)

  it('varsayımlar dosyası geçerli: her senaryonun ittifakları, ek partileriyle birlikte', () => {
    expect(varsayimlar.senaryolar.length).toBeGreaterThanOrEqual(1)
    for (const sn of varsayimlar.senaryolar) {
      const ek = varsayimlar.ekPartiler.filter((p) => sn.ekli.includes(p.id))
      expect(ek.length, sn.id).toBe(sn.ekli.length)
      expect(dogrula([...varsayimlar.partiler, ...ek], sn.ittifaklar), sn.id).toEqual([])
    }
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
    const chp23 = taban.partiler23.indexOf('chp')
    for (const id of ['aksaray', 'yozgat', 'mus']) {
      const i = veri.bolgeler.findIndex((b) => b.id === id)
      // CHP'nin bu illerdeki 2023 oyu (YSK kesin sonuçlarında 0) İYİ listesinden ayrıştırılmasa YEP ~%0 kalırdı.
      // Ayrıştırılmış 2023 CHP tabanının en az yarısı kadar: Aksaray ve Yozgat %12–14, Muş %1,8 (θ = 0,5, v2.2:
      // kazanç tabana yöneldiği için CHP'nin zayıf olduğu Muş'ta YEP ≈ 2023 CHP oyu)
      const taban23 = taban.q[i * taban.K23 + chp23]
      expect(taban23, id).toBeGreaterThan(0.01)
      expect(s.bolgePay[i * K + k('yep')], id).toBeGreaterThan(0.5 * taban23)
    }
  })

  it('YEP / (YEP + CHP) oranı bölgeden bölgeye eğilse de ulusal orana yakın kalır', () => {
    const oran = s.yurticiPay[k('yep')] / (s.yurticiPay[k('yep')] + s.yurticiPay[k('chp')])
    // CHP'nin eğimi (η = −1) ve demografik çarpanı oranı bölgeye göre eğer; akış da ikisini farklı etkiler. En çok
    // CHP'nin 2023'te zayıf olduğu Kürt illerinde eğilir (Hakkâri ≈ 0,58, ülke ≈ 0,81); sapma yine sınırlı kalmalı
    for (let i = 0; i < taban.I; i++) {
      const y = s.bolgePay[i * K + k('yep')]
      const c = s.bolgePay[i * K + k('chp')]
      if (y + c > 0.05) expect(y / (y + c), veri.bolgeler[i].ad).toBeGreaterThan(oran - 0.3)
    }
    // Kalan CHP oyu düz dağılır ama hiçbir bölgede ülke payının çok üstüne çıkmaz
    for (let i = 0; i < taban.I; i++) expect(s.bolgePay[i * K + k('chp')]).toBeLessThan(1.5 * s.yurticiPay[k('chp')])
  })

  it('yurt dışında güçlü AKP\'nin toplam payı yurt içinden yüksektir', () => {
    expect(s.toplamPay[k('akp')]).toBeGreaterThan(s.yurticiPay[k('akp')])
  })
})

describe('ittifak barajı', () => {
  const taban = tabanHazirla(veri)
  const temel: Senaryo = {
    partiler: varsayimlar.partiler,
    ittifaklar: ITTIFAKLAR_SABIT,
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

describe('ittifak senaryoları (varsayimlar.json senaryolar)', () => {
  const taban = tabanHazirla(veri)
  const kur = (id: string) => {
    const sn = senaryoBul(id)
    const ek = varsayimlar.ekPartiler.filter((p) => sn.ekli.includes(p.id))
    const kalan = varsayimlar.partiler.filter((p) => p.taban.tur === 'kalan')
    const partiler = [...varsayimlar.partiler.filter((p) => p.taban.tur !== 'kalan'), ...ek, ...kalan]
    const hedef = senaryoHedefi(sn)
    const r = hesapla({ partiler, ittifaklar: sn.ittifaklar, baraj: varsayimlar.baraj, hedef }, taban)
    const k = (p: string) => r.partiler.indexOf(p)
    return { sn, hedef, r, k }
  }

  it('tek senaryo: CHP, TİP, Zafer ve Anahtar ittifakla barajı geçer; YRP Cumhur dışında', () => {
    expect(varsayimlar.senaryolar.map((s) => s.id)).toEqual(['a'])
    const { r, k, sn } = kur('a')
    const uye = (id: string) => sn.ittifaklar.find((i) => i.id === id)!.partiler
    expect(uye('cumhur')).toEqual(['akp', 'mhp', 'bbp'])
    expect(uye('demchp')).toContain('chp')
    for (const p of ['yep', 'tip', 'dem', 'chp', 'iyi', 'zafer', 'anahtar', 'bbp']) expect(r.gecti[k(p)], p).toBe(1)
    for (const p of ['chp', 'zafer', 'anahtar', 'iyi', 'tip']) expect(r.sandalye[k(p)], p).toBeGreaterThan(0)
    expect(toplam(r.sandalye)).toBe(600)
  })

  it('Saadet–DEVA–YRP: barajı ancak toplamı %7\'yi geçerse aşar', () => {
    const { r, k, hedef } = kur('a')
    const t = hedef.sp + hedef.deva + hedef.yrp
    // Eşik toplam oyda (yurt dışı dahil) olduğu için sınırın hemen çevresi sınanmaz
    if (t < 6.5) for (const p of ['sp', 'deva', 'yrp']) expect(r.sandalye[k(p)], p).toBe(0)
    if (t > 7.5) for (const p of ['sp', 'deva', 'yrp']) expect(r.gecti[k(p)], p).toBe(1)
  })

  it('ek partilerin oyu yalnız Diğer\'den alınır; ölçülen partiler anket ortalamasında kalır', () => {
    const { hedef } = kur('a')
    for (const [p, v] of Object.entries(ANKET_ORTALAMASI)) if (p !== 'diger') expect(hedef[p], p).toBe(v)
    expect(hedef.sp).toBeGreaterThan(0)
    expect(hedef.deva).toBeGreaterThan(0)
    expect(hedef.diger).toBeGreaterThanOrEqual(0)
    expect(hedef.sp + hedef.deva + hedef.diger).toBeCloseTo(ANKET_ORTALAMASI.diger, 6)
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
  const s: Senaryo = { partiler, ittifaklar: ITTIFAKLAR_SABIT, baraj: 7, hedef }
  const r = hesapla(s, taban)
  const K = r.partiler.length
  const bolge = (id: string) => veri.bolgeler.findIndex((b) => b.id === id)

  it('tanımlar geçerli ve projeksiyon partileriyle çakışmıyor', () => {
    expect(ek.length).toBeGreaterThanOrEqual(6)
    expect(dogrula(partiler, ITTIFAKLAR_SABIT)).toEqual([])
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

  it('Saadet ve DEVA profili 2024 meclis coğrafyasını izler', () => {
    for (const [id, y] of [['sp', 'saadet'], ['deva', 'deva']] as const) {
      const k = r.partiler.indexOf(id)
      const sirali = veri.bolgeler.map((b, i) => [b.yerel2024[y] ?? 0, i] as const).sort((a, b) => a[0] - b[0])
      const [enAz, enCok] = [sirali[0][1], sirali[86][1]]
      expect(r.bolgePay[enCok * K + k], id).toBeGreaterThan(r.bolgePay[enAz * K + k] * 2)
    }
  })
})

describe('2024 yerel meclis eğimi (DEM)', () => {
  const taban = tabanHazirla(veri)
  const P = varsayimlar.partiler
  const c = taban.partiler23.indexOf('ysp')
  const { I, K23, w } = taban
  const r = taban.yerelOran.dem
  const i = (id: string) => veri.bolgeler.findIndex((b) => b.id === id)
  const egik = yerelEgimliTaban(taban, P)
  const pay = (q: Float64Array, b: string) => q[i(b) * K23 + c]

  it('λ = 0 ve eğimsiz tanım tabanı değiştirmez', () => {
    expect(yerelEgimliTaban(taban, P, { yerel: { dem: 0 } }).q).toBe(taban.q)
    const yalin = P.map((p) => (p.id === 'dem' ? { ...p, taban: { tur: 'mevcut' as const, kolon: 'ysp' as const } } : p))
    expect(yerelEgimliTaban(taban, yalin).q).toBe(taban.q)
  })

  it('oran 58 bölgede var; İstanbul\'da (DEM listesi az) yok ve o bölgeler aynen kalır', () => {
    expect(Array.from(r).filter((x) => !Number.isNaN(x)).length).toBe(58)
    for (const b of ['istanbul1', 'istanbul2', 'istanbul3']) {
      expect(Number.isNaN(r[i(b)])).toBe(true)
      for (let k = 0; k < K23; k++) expect(egik.q[i(b) * K23 + k]).toBe(taban.q[i(b) * K23 + k])
    }
  })

  it('satırlar 1 eder; oranı yüksek doğuda DEM artar, batıda azalır; eğim λ ile büyür', () => {
    for (let b = 0; b <= I; b++) {
      let t = 0
      for (let k = 0; k < K23; k++) t += egik.q[b * K23 + k]
      expect(t).toBeCloseTo(1, 12)
    }
    expect(pay(egik.q, 'van')).toBeGreaterThan(pay(taban.q, 'van'))
    expect(pay(egik.q, 'ankara1')).toBeLessThan(pay(taban.q, 'ankara1'))
    const guclu = yerelEgimliTaban(taban, P, { yerel: { dem: 0.5 } })
    expect(pay(guclu.q, 'van') - pay(taban.q, 'van')).toBeGreaterThan(pay(egik.q, 'van') - pay(taban.q, 'van'))
  })

  it('oranı olan bölgelerde DEM\'in 2023 oyuyla toplamı neredeyse korunur (ρ)', () => {
    let once = 0
    let sonra = 0
    for (let b = 0; b < I; b++) {
      if (Number.isNaN(r[b])) continue
      once += w[b] * taban.q[b * K23 + c]
      sonra += w[b] * egik.q[b * K23 + c]
    }
    // Satır normalleştirmesi yüzünden birebir değil (~%1,3); ulusal düzeyi zaten akış adımı hedefe getirir
    expect(Math.abs(sonra / once - 1)).toBeLessThan(0.02)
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

  it('TİP girmediği bölgelerde gizli oy alır; YSP\'nin en fazla %65\'i; Kürt illerinde küçük kalır', () => {
    for (const ad of ['Ankara I', 'İzmir I', 'Aydın']) {
      expect(ham.q[i(ad) * K + ix('tip')]).toBe(0)
      expect(t.q[i(ad) * K + ix('tip')]).toBeGreaterThan(0.015)
      expect(t.q[i(ad) * K + ix('ysp')]).toBeGreaterThanOrEqual(ham.q[i(ad) * K + ix('ysp')] * 0.35 - 1e-12)
    }
    // Ankara I: TİP'in girdiği Ankara III'te TİP ≈ YSP; Ankara I daha da kentli ve eğitimli
    expect(t.q[i('Ankara I') * K + ix('tip')]).toBeGreaterThan(t.q[i('Ankara I') * K + ix('ysp')])
    for (const ad of ['Diyarbakır', 'Hakkâri', 'Şırnak', 'Van']) expect(t.q[i(ad) * K + ix('tip')]).toBeLessThan(0.015)
    // TİP'in girdiği bölgeler değişmez
    expect(t.q[i('Hatay') * K + ix('tip')]).toBeCloseTo(ham.q[i('Hatay') * K + ix('tip')], 12)
  })

  it('2024 yerel meclis oyu yüksek olan Ankara I\'de gizli TİP YSP\'ye sığmaz, kalanı CHP\'den gelir', () => {
    const r = i('Ankara I')
    const ysp = (x: Taban23) => x.q[r * K + ix('ysp')]
    const chp = (x: Taban23) => x.q[r * K + ix('chp')]
    expect(ysp(t)).toBeCloseTo(ysp(ham) * 0.35, 9)
    expect(chp(t)).toBeLessThan(chp(ham))
    expect(chp(t)).toBeGreaterThanOrEqual(chp(ham) * 0.9 - 1e-12)
    expect(t.q[r * K + ix('tip')]).toBeCloseTo(ysp(ham) - ysp(t) + chp(ham) - chp(t), 9)
    // 2024'te TİP'in Ankara'daki en güçlü yeri Ankara I: tabanı TİP'in girdiği Ankara III'ten yüksek
    expect(t.q[r * K + ix('tip')]).toBeGreaterThan(t.q[i('Ankara III') * K + ix('tip')])
  })

  it('Zafer girmediği doğu illerinde sıfır olmaz, MHP + İYİ\'den alır', () => {
    const r = i('Kars')
    expect(ham.q[r * K + ix('zafer')]).toBe(0)
    expect(t.q[r * K + ix('zafer')]).toBeGreaterThan(0.005)
    const mi = (x: Taban23) => x.q[r * K + ix('mhp')] + x.q[r * K + ix('iyi')]
    expect(mi(ham) - mi(t)).toBeCloseTo(t.q[r * K + ix('zafer')], 9)
  })
})

describe('Bölünmede eğim ve demografik çarpan', () => {
  const taban = tabanHazirla(veri)
  const P = varsayimlar.partiler
  const K = P.length
  const T = hedefDizisi({ partiler: P, ittifaklar: [], baraj: 7, hedef: anket20261205 })
  const k = (id: string) => P.findIndex((p) => p.id === id)
  const i = (id: string) => veri.bolgeler.findIndex((b) => b.id === id)
  const ic = taban.partiler23.indexOf('chp')
  const duz = P.map((p) =>
    p.taban.tur === 'bolunme' ? { ...p, taban: { tur: 'bolunme' as const, kaynak: p.taban.kaynak } } : p,
  )
  const p = yapisal(taban, P, T)
  const p0 = yapisal(taban, duz, T)
  const ulusal = (m: Float64Array, j: number) => {
    let s = 0
    for (let r = 0; r < taban.I; r++) s += (taban.w[r] * m[r * K + j]) / taban.W
    return s
  }

  it('ulusal CHP ve YENİ payı eğimsiz bölünmeyle aynı (hedef oran φ korunur)', () => {
    // Bölünme 2023 oyuyla ulusal φ'yi tam korur; ardından yeni partilere yer açılırken satırlar küçülür
    expect(ulusal(p, k('chp'))).toBeCloseTo(ulusal(p0, k('chp')), 4)
    expect(ulusal(p, k('yep'))).toBeCloseTo(ulusal(p0, k('yep')), 4)
  })

  it('bölünme yalnızca CHP tabanını paylaştırır; kalan CHP hiçbir yerde onu aşmaz', () => {
    for (let r = 0; r <= taban.I; r++) {
      const c = p[r * K + k('chp')] + p[r * K + k('yep')]
      expect(c).toBeCloseTo(p0[r * K + k('chp')] + p0[r * K + k('yep')], 12)
      expect(p[r * K + k('chp')]).toBeLessThanOrEqual(c)
      expect(p[r * K + k('chp')]).toBeLessThanOrEqual(taban.q[r * taban.K23 + ic])
    }
  })

  it('negatif eğim: kalan CHP oranı CHP\'nin zayıf olduğu bölgede güçlü olduğundan büyük', () => {
    const oran = (id: string) => p[i(id) * K + k('chp')] / taban.q[i(id) * taban.K23 + ic]
    expect(oran('konya')).toBeGreaterThan(oran('izmir1'))
  })

  it('demografik çarpan 2023 oyuyla ağırlıklı ortalamada 1; yaşlı bölgede kalan CHP için 1\'in altında', () => {
    const m = demografiCarpani(taban, varsayimlar.demografi.chp_yep)
    let ort = 0
    for (let r = 0; r < taban.I; r++) ort += (taban.w[r] * m[r]) / taban.W
    // Yaş ve eğitim çarpanlarının çarpımı: ortalaması tam 1 değil ama yakın
    expect(ort).toBeGreaterThan(0.97)
    expect(ort).toBeLessThan(1.03)
    expect(m[taban.I]).toBe(1)
    const yasli = veri.bolgeler.reduce((a, b, j) => (b.profil.yas[4] > veri.bolgeler[a].profil.yas[4] ? j : a), 0)
    expect(m[yasli]).toBeLessThan(1)
  })

  it('yeni partinin demografik eğilimi ulusal payını değiştirmez', () => {
    const yalin = P.map((x) => (x.taban.tur === 'yeni' ? { ...x, taban: { ...x.taban, demografi: undefined } } : x))
    expect(ulusal(p, k('anahtar'))).toBeCloseTo(ulusal(yapisal(taban, yalin, T), k('anahtar')), 10)
  })
})
