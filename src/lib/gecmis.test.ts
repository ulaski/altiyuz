import { readFileSync } from 'node:fs'
import { describe, expect, it } from 'vitest'
import { simuleEt } from '../engine/montecarlo'
import { tabanHazirla } from '../engine/taban'
import { veri } from '../engine/yardimci.test-util'
import {
  blokFarklari,
  ESKI_SENARYO_ADLARI,
  gecmisiDogrula,
  GUNCEL_SURUM,
  kayitEkle,
  karsilastirmaIcin,
  senaryoOzeti,
  surumEtkisi,
  SURUMLER,
  surumleriDogrula,
  surumlerMd,
  type GecmisDosyasi,
  type GecmisKaydi,
  type Surum,
} from './gecmis'
import { projeksiyonGirdisi } from './projeksiyonKur'
import { ANKET_ORTALAMASI, ANKET_TARIHI, SENARYOLAR } from './varsayilanSenaryo'

const kok = new URL('../../', import.meta.url)
const dosya = JSON.parse(readFileSync(new URL('public/data/gecmis.json', kok), 'utf8')) as GecmisDosyasi

describe('sürümler ve geçmiş dosyası', () => {
  it('surumler.json ve gecmis.json geçerli', () => {
    expect(surumleriDogrula(SURUMLER)).toEqual([])
    expect(gecmisiDogrula(dosya)).toEqual([])
  })

  it('SURUMLER.md güncel (değiştiyse: npm run gecmis:kaydet)', () => {
    expect(readFileSync(new URL('data/surumler/SURUMLER.md', kok), 'utf8')).toBe(surumlerMd(SURUMLER, dosya.kayitlar, ESKI_SENARYO_ADLARI))
  })
})

describe('katı sürüm koruması', () => {
  it('bugünkü anket ortalaması ve güncel sürüm için kayıt var, yeniden hesap ona birebir eşit', () => {
    const kayit = dosya.kayitlar.find((k) => k.anketTarihi === ANKET_TARIHI && k.surum === GUNCEL_SURUM.id)
    expect(
      kayit,
      `${ANKET_TARIHI} / ${GUNCEL_SURUM.id} kaydı yok: npm run gecmis:kaydet çalıştırın (model değiştiyse önce surumler.json'a yeni sürüm ekleyin)`,
    ).toBeDefined()
    const taban = tabanHazirla(veri)
    const senaryolar = Object.fromEntries(
      SENARYOLAR.map((sn) => {
        const g = projeksiyonGirdisi(sn.id)
        return [sn.id, senaryoOzeti(simuleEt(g.senaryo, taban, g.secenek), g.senaryo.ittifaklar)]
      }),
    )
    const yeniden: GecmisKaydi = { anketTarihi: ANKET_TARIHI, surum: GUNCEL_SURUM.id, hesapTarihi: '', girdi: { ...ANKET_ORTALAMASI }, senaryolar }
    expect(
      karsilastirmaIcin(yeniden),
      `Sonuç ${GUNCEL_SURUM.id} kaydından farklı: model ya da varsayımlar sonucu değiştirdi. surumler.json'a yeni sürüm ekleyip (ne, neden) npm run gecmis:kaydet çalıştırın.`,
    ).toEqual(karsilastirmaIcin(kayit!))
  }, 30_000)
})

describe('kayıt ve etki mantığı', () => {
  const metin = { baslik: 'b', ne: ['n'], neden: 'x' }
  const surumler: Surum[] = [
    { id: 'v1', tarih: '2026-12-06', ...metin, en: metin },
    { id: 'v2', tarih: '2026-12-20', ...metin, en: metin },
  ]
  const blok = (id: string, s: number) => ({ id, ad: id, partiler: [id], s, ortanca: s, alt: s - 10, ust: s + 10 })
  const kayit = (anketTarihi: string, surum: string, cumhur: number): GecmisKaydi => ({
    anketTarihi,
    surum,
    hesapTarihi: anketTarihi,
    girdi: {},
    senaryolar: {
      a: {
        bloklar: [blok('cumhur', cumhur), blok('yep', 600 - cumhur)],
        partiler: [
          { id: 'akp', s: cumhur, ortanca: cumhur, alt: 0, ust: 0 },
          { id: 'yep', s: 600 - cumhur, ortanca: 0, alt: 0, ust: 0 },
        ],
      },
    },
  })

  it('aynı (tarih, sürüm) yerine yazılır; sıra tarih, sonra sürüm', () => {
    let k: GecmisKaydi[] = []
    k = kayitEkle(k, kayit('2026-12-10', 'v1', 300), surumler)
    k = kayitEkle(k, kayit('2026-12-05', 'v1', 310), surumler)
    k = kayitEkle(k, kayit('2026-12-10', 'v2', 290), surumler)
    k = kayitEkle(k, kayit('2026-12-10', 'v1', 305), surumler)
    expect(k.map((x) => `${x.anketTarihi}/${x.surum}/${x.senaryolar.a.bloklar[0].s}`)).toEqual([
      '2026-12-05/v1/310',
      '2026-12-10/v1/305',
      '2026-12-10/v2/290',
    ])
    expect(gecmisiDogrula({ kayitlar: k }, surumler)).toEqual([])
    expect(gecmisiDogrula({ kayitlar: [...k].reverse() }, surumler).length).toBeGreaterThan(0)
  })

  it('sürüm etkisi aynı anket ortalamasındaki önceki sürüm kaydına göre', () => {
    const k = [kayit('2026-12-05', 'v1', 310), kayit('2026-12-10', 'v1', 305), kayit('2026-12-10', 'v2', 290)]
    expect(surumEtkisi(k, 'v1', surumler)).toBeNull()
    const e = surumEtkisi(k, 'v2', surumler)!
    expect(e.ayniAnket).toBe(true)
    expect(e.onceki.senaryolar.a.bloklar[0].s).toBe(305)
    expect(blokFarklari(e, 'a')).toEqual([
      { id: 'cumhur', ad: 'cumhur', once: 305, sonra: 290 },
      { id: 'yep', ad: 'yep', once: 295, sonra: 310 },
    ])
    // Tek senaryolu kayıtta senaryo adı yazılmaz
    const md = surumlerMd(surumler, k, { a: 'A' })
    expect(md).toContain('- cumhur 305 → 290, yep 295 → 310')
    expect(md.indexOf('## v2')).toBeLessThan(md.indexOf('## v1'))
  })

  it('ittifaklar değiştiyse yeni blok işaretlenir, üyeleri dağılan blok listelenmez', () => {
    const once = kayit('2026-12-10', 'v1', 300)
    const sonra = kayit('2026-12-10', 'v2', 280)
    sonra.senaryolar.a.bloklar = [blok('cumhur', 280), { ...blok('yenitip', 320), partiler: ['yep', 'tip'] }]
    const e = surumEtkisi([once, sonra], 'v2', surumler)!
    expect(blokFarklari(e, 'a')).toEqual([
      { id: 'cumhur', ad: 'cumhur', once: 300, sonra: 280 },
      { id: 'yenitip', ad: 'yenitip', once: null, sonra: 320 },
    ])
  })

  it('gösterilen toplam 600 değilse ve sürüm bilinmiyorsa hata', () => {
    const bozuk = kayit('2026-12-05', 'v9', 300)
    bozuk.senaryolar.a.partiler[0].s = 1
    const h = gecmisiDogrula({ kayitlar: [bozuk] }, surumler)
    expect(h.some((x) => x.includes('sürüm'))).toBe(true)
    expect(h.some((x) => x.includes('600'))).toBe(true)
  })
})
