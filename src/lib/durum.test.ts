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

  it('linkte olmayan ek parti varsayılan ittifakından da çıkar, link geçersiz sayılmaz', () => {
    const s = coz('mod=sim&o=akp_31-yrp_4')!
    expect(s.ekli).toEqual([])
    expect(s.ittifaklar.find((i) => i.id === 'sdy')!.partiler).toEqual(['yrp'])
  })

  it('eski senaryoların linkleri ittifakları kendi adlarıyla açar', () => {
    const s = coz('o=akp_30-yep_25-iyi_8-dem_9-tip_2&i=cumhur_akp-millet_yep.iyi-emek_dem.tip')!
    expect(s.ittifaklar.filter((i) => i.partiler.length).map((i) => i.ad)).toEqual(['Cumhur İttifakı', 'Millet İttifakı', 'Emek ve Özgürlük İttifakı'])
  })

  it('bütün oylar 0 ise geçersiz sayılır (null → varsayılan senaryo)', () => {
    const sifir = 'o=' + ['akp', 'yep', 'chp', 'dem', 'mhp', 'iyi', 'zafer', 'anahtar', 'yrp', 'tip', 'bbp', 'diger'].map((p) => `${p}_0`).join('-')
    expect(coz(sifir)).toBeNull()
  })

  it('link yoksa null', () => {
    expect(coz('mod=sim')).toBeNull()
  })
})

describe('kullanıcının verdiği ittifak adı', () => {
  it('ad linke yazılır ve geri çözülür; hesap anahtarını değiştirmez', () => {
    const s = coz('o=akp_30-yep_25-iyi_9-zafer_5-anahtar_3.5&i=cumhur_akp.anahtar-iza_iyi.zafer')!
    s.ittifaklar.find((i) => i.id === 'iza')!.ad = 'Milliyetçi İttifak'
    const q = simKodla(s)
    expect(q.getAll('a')).toEqual(['iza_Milliyetçi İttifak'])
    const t = simCoz(q, VARSAYILAN_SENARYO)!
    expect(t.ittifaklar.find((i) => i.id === 'iza')!.ad).toBe('Milliyetçi İttifak')
    expect(t.ittifaklar.find((i) => i.id === 'cumhur')!.ad).toBe('Cumhur İttifakı')
    expect(simKodla(t, false).toString()).toBe(simKodla(coz(q.toString().replace(/&a=[^&]*/g, ''))!, false).toString())
    expect(simKodla(s, false).has('a')).toBe(false)
  })

  it('değişmemiş ad linke yazılmaz', () => {
    const s = coz('o=akp_30-yep_25&i=cumhur_akp.chp-y1_yep')!
    expect(simKodla(s).has('a')).toBe(false)
  })

  it('linkteki ad temizlenir; bilinmeyen kimlik ve boş ad atlanır', () => {
    const uzun = 'x'.repeat(60)
    const s = coz(`o=akp_30-yep_25&i=cumhur_akp-millet_yep&a=millet_${encodeURIComponent('  Yeni\n  Cephe ')}&a=yok_Ad&a=cumhur_${uzun}&a=iza_`)!
    expect(s.ittifaklar.find((i) => i.id === 'millet')!.ad).toBe('Yeni Cephe')
    expect(s.ittifaklar.find((i) => i.id === 'cumhur')!.ad).toBe('x'.repeat(40))
    expect(s.ittifaklar.find((i) => i.id === 'iza')!.ad).toBe('İYİ–Zafer–Anahtar İttifakı')
  })
})
