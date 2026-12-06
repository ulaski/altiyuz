import { describe, expect, it } from 'vitest'
import { simCoz, simKodla } from './durum.svelte'
import { VARSAYILAN_SENARYO } from './varsayilanSenaryo'

const coz = (q: string) => simCoz(new URLSearchParams(q), VARSAYILAN_SENARYO)

describe('paylaşım linki (simCoz / simKodla)', () => {
  it('gidiş-dönüş: kodlanan senaryo aynen geri çözülür', () => {
    const s = coz('o=akp_30-yep_25-chp_6-diger_3&i=cumhur_akp.chp-millet_yep&b=5&k=85&s=1')!
    expect(s).not.toBeNull()
    const t = simCoz(simKodla(s), VARSAYILAN_SENARYO)!
    expect(simKodla(t).toString()).toBe(simKodla(s).toString())
    expect(t.baraj).toBe(5)
    expect(t.katilim).toBe(85)
    expect(t.sapma).toBe(true)
  })

  it('bir parti iki ittifakta ya da yinelenen ittifak kimliği: ilk geçerli olur, sayfa düşmez', () => {
    const a = coz('o=akp_30-yep_25&i=cumhur_akp-emek_akp')!
    expect(a.ittifaklar.find((i) => i.id === 'cumhur')!.partiler).toEqual(['akp'])
    expect(a.ittifaklar.find((i) => i.id === 'emek')!.partiler).toEqual([])
    const b = coz('o=akp_30-yep_25&i=y1_akp-y1_yep')!
    expect(b.ittifaklar.filter((i) => i.id === 'y1')).toHaveLength(1)
  })

  it('Diğer ittifaka giremez; bilinmeyen ve prototip adları yok sayılır', () => {
    const s = coz('o=akp_30-constructor_5-zzz_4-diger_3&i=cumhur_akp.diger')!
    expect(s.ittifaklar.find((i) => i.id === 'cumhur')!.partiler).toEqual(['akp'])
    expect(Object.hasOwn(s.hedef, 'constructor')).toBe(false)
  })

  it('baraj parametresi yoksa varsayılan baraj kalır (0 olmaz)', () => {
    expect(coz('mod=sim&o=akp_31')!.baraj).toBe(7)
  })

  it('bütün oylar 0 ise geçersiz sayılır (null → varsayılan senaryo)', () => {
    const sifir = 'o=' + ['akp', 'yep', 'chp', 'dem', 'mhp', 'iyi', 'zafer', 'anahtar', 'yrp', 'tip', 'bbp', 'diger'].map((p) => `${p}_0`).join('-')
    expect(coz(sifir)).toBeNull()
  })

  it('link yoksa null', () => {
    expect(coz('mod=sim')).toBeNull()
  })
})
