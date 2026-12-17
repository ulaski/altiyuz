import { describe, expect, it } from 'vitest'
import type { IttifakTanimi } from '../engine/tipler'
import { simCoz } from './durum.svelte'
import { ittifakAdlariniGuncelle, uyelerdenAd } from './ittifakAdi'
import { varsayilanSim } from './projeksiyonKur'

const bul = (l: IttifakTanimi[], id: string) => l.find((i) => i.id === id)!

describe('üyelerinden adlandırılan ittifaklar', () => {
  it('varsayımlardaki ad, üyelerinden kurulan adla aynı', () => {
    expect(uyelerdenAd(['iyi', 'zafer', 'anahtar'])).toBe('İYİ–Zafer–Anahtar İttifakı')
    expect(uyelerdenAd(['zafer', 'anahtar', 'deva', 'sp'])).toBe('Zafer–Anahtar–DEVA–Saadet İttifakı')
  })

  it('bir parti başka ittifaka geçince ad değişir; gerçek adlı ittifakın adı değişmez', () => {
    const s = varsayilanSim('a')
    for (const i of s.ittifaklar) i.partiler = i.partiler.filter((p) => p !== 'anahtar')
    bul(s.ittifaklar, 'cumhur').partiler.push('anahtar')
    ittifakAdlariniGuncelle(s.ittifaklar)
    expect(bul(s.ittifaklar, 'iza').ad).toBe('İYİ–Zafer İttifakı')
    expect(bul(s.ittifaklar, 'cumhur').ad).toBe('Cumhur İttifakı')
  })

  it('katılan partinin adı eklenir; adı varsayımlarda geçmeyen parti kısa adıyla', () => {
    const s = varsayilanSim('a')
    bul(s.ittifaklar, 'iza').partiler.push('gelecek')
    ittifakAdlariniGuncelle(s.ittifaklar)
    expect(bul(s.ittifaklar, 'iza').ad).toBe('İYİ–Zafer–Anahtar–GP İttifakı')
  })

  it('bütün üyeler çıkınca seçicide varsayımlardaki adıyla kalır', () => {
    const s = varsayilanSim('a')
    bul(s.ittifaklar, 'iza').partiler = []
    ittifakAdlariniGuncelle(s.ittifaklar)
    expect(bul(s.ittifaklar, 'iza').ad).toBe('İYİ–Zafer–Anahtar İttifakı')
  })

  it('paylaşılan link açılınca ad üyelere göre kurulur', () => {
    const s = simCoz(
      new URLSearchParams('o=akp_30-yep_25-iyi_9-zafer_5-anahtar_3.5&i=cumhur_akp.anahtar-iza_iyi.zafer'),
      'a',
    )!
    expect(bul(s.ittifaklar, 'iza').ad).toBe('İYİ–Zafer İttifakı')
    expect(bul(s.ittifaklar, 'cumhur').ad).toBe('Cumhur İttifakı')
  })
})
