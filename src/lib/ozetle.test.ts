import { describe, expect, it } from 'vitest'
import { simuleEt } from '../engine/montecarlo'
import { tabanHazirla } from '../engine/taban'
import { veri } from '../engine/yardimci.test-util'
import { onHesapAc, onHesapPaketle, ozetle } from './ozetle'
import { projeksiyonGirdisi } from './projeksiyonKur'

describe('önceden hesaplanmış projeksiyon dosyası', () => {
  const g = projeksiyonGirdisi('a')
  const mc = simuleEt(g.senaryo, tabanHazirla(veri), { ...g.secenek, tur: 300 })
  const oz = ozetle(mc, g.senaryo.ittifaklar)
  const girdi = JSON.stringify(g)
  // Dosya JSON olarak gidip gelir
  const dosya = JSON.parse(JSON.stringify(onHesapPaketle(oz, girdi)))

  it('JSON üzerinden kayıpsız döner', () => {
    const acik = onHesapAc(dosya, girdi)!
    expect(acik).not.toBeNull()
    for (const alan of ['bolgeOrtSandalye', 'bolgePayOrtanca', 'bolgePayAlt', 'bolgePayUst', 'uzlasiSandalye', 'uzlasiBolgeSandalye'] as const)
      expect(Array.from(acik.mc[alan]), alan).toEqual(Array.from(oz.mc[alan]))
    expect(acik.mc.partiler).toEqual(oz.mc.partiler)
    expect(acik.partiler).toEqual(oz.partiler)
    expect(acik.bloklar).toEqual(oz.bloklar)
  })

  it('girdisi ya da sürümü tutmayan dosya kullanılmaz', () => {
    const baska = { ...g, senaryo: { ...g.senaryo, baraj: 5 } }
    expect(onHesapAc(dosya, JSON.stringify(baska))).toBeNull()
    expect(onHesapAc({ ...dosya, surum: 0 }, girdi)).toBeNull()
  })
})
