import { readFileSync } from 'node:fs'
import { describe, expect, it } from 'vitest'
import { dhondt } from '../engine/dhondt'
import type { BolgeVerisi } from './veri'

const veri: BolgeVerisi = JSON.parse(
  readFileSync(new URL('../../public/data/bolgeler.json', import.meta.url), 'utf8'),
)
const harita = JSON.parse(
  readFileSync(new URL('../../public/data/harita.topo.json', import.meta.url), 'utf8'),
)

describe('bolgeler.json', () => {
  it('87 bölge ve 600 sandalye içerir (2023 ve YSK 2026/109)', () => {
    expect(veri.bolgeler).toHaveLength(87)
    expect(veri.bolgeler.reduce((a, b) => a + b.sandalye, 0)).toBe(600)
    expect(veri.bolgeler.reduce((a, b) => a + b.sandalye2023, 0)).toBe(600)
    const il = (ad: string) => veri.bolgeler.filter((b) => b.il === ad).reduce((a, b) => a + b.sandalye, 0)
    expect(il('istanbul')).toBe(96)
    expect(il('ankara')).toBe(37)
  })

  it('seçmen ve oy toplamları YSK 2023/1255 ile aynıdır', () => {
    const top = (f: (b: (typeof veri.bolgeler)[number]) => number) => veri.bolgeler.reduce((a, b) => a + f(b), 0)
    expect(top((b) => b.secmen2023)).toBe(60_774_566)
    expect(top((b) => b.kullanan2023)).toBe(53_994_049)
    expect(top((b) => b.oy.reduce((x, y) => x + y, 0))).toBe(52_628_182)
    expect(veri.yurtdisi.oy.reduce((x, y) => x + y, 0)).toBe(1_814_406)
    for (const b of veri.bolgeler) {
      expect(b.kullanan2023, b.id).toBeLessThan(b.secmen2023)
      expect(b.oy.reduce((x, y) => x + y, 0), b.id).toBeLessThan(b.kullanan2023)
    }
    // Seçmen tahmini: 7 Mayıs 2028 için yurt içi ~65,1 milyon
    expect(top((b) => b.secmen)).toBeGreaterThan(64_500_000)
    expect(top((b) => b.secmen)).toBeLessThan(65_500_000)
  })

  it('bölge yurt içi oyları ulusal yurt içi toplamla tutarlıdır', () => {
    veri.partiler.forEach((_, i) => {
      const toplam = veri.bolgeler.reduce((a, b) => a + b.oy[i], 0)
      expect(Math.abs(toplam - veri.ulusal2023.yurtici[i])).toBeLessThanOrEqual(87)
    })
  })

  it('2023 sandalyelerini resmî sonuçla birebir üretir (298 md. 94/B yurt dışı dağıtımı + %7 ittifak barajı)', () => {
    const P = veri.partiler
    const ittifaklar = [['akp', 'mhp', 'yrp', 'bbp'], ['chp', 'iyi'], ['ysp', 'tip'], ['zafer']]
    const genel = P.map((_, i) => veri.ulusal2023.yurtici[i] + veri.yurtdisi.oy[i])
    const G = genel.reduce((a, b) => a + b, 0)
    const pay = (p: string) => genel[P.indexOf(p as never)] / G
    const gecen = new Set<string>()
    for (const itt of ittifaklar) {
      if (itt.reduce((a, p) => a + pay(p), 0) >= 0.07) itt.forEach((p) => gecen.add(p))
    }
    const W = veri.bolgeler.reduce((a, b) => a + b.oy.reduce((x, y) => x + y, 0), 0)
    const ulusal: Record<string, number> = {}
    for (const b of veri.bolgeler) {
      const gecerli = b.oy.reduce((x, y) => x + y, 0)
      const oy = P.map((p, i) => (gecen.has(p) ? b.oy[i] + (veri.yurtdisi.oy[i] * gecerli) / W : 0))
      const mv = dhondt(oy, b.sandalye2023)
      expect(mv.slice(0, 5), b.id).toEqual(b.mv2023)
      expect(mv[P.indexOf('yrp')] + mv[P.indexOf('tip')], b.id).toBe(b.digerMv2023)
      P.forEach((p, i) => (ulusal[p] = (ulusal[p] ?? 0) + mv[i]))
    }
    expect(P.map((p) => ulusal[p])).toEqual(veri.ulusal2023.sandalye)
  })
})

describe('harita.topo.json', () => {
  it('her bölge için bir geometri içerir', () => {
    const ids = new Set(harita.objects.bolgeler.geometries.map((g: { id: string }) => g.id))
    expect(ids.size).toBe(87)
    for (const b of veri.bolgeler) expect(ids.has(b.id), b.id).toBe(true)
  })
})
