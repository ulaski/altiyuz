import { describe, expect, it } from 'vitest'
import { dhondt } from '../engine/dhondt'
import { dhondtAnaliz } from './dhondtAnaliz'

describe('dhondtAnaliz', () => {
  // Klasik örnek: 7 sandalye, A 100.000, B 80.000, C 30.000, D 20.000 → A 3, B 3, C 1, D 0
  const oy = [100_000, 80_000, 30_000, 20_000]
  const a = dhondtAnaliz(oy, [1, 1, 1, 1], 7)

  it('sandalyeler D\'Hondt ile aynı', () => {
    expect(a.satirlar.map((s) => s.sandalye)).toEqual(dhondt(oy, 7))
    expect(a.satirlar.map((s) => s.sandalye)).toEqual([3, 3, 1, 0])
  })

  it('son sandalye ve sıradaki bölüm', () => {
    // Bölümler: 100k, 80k, 50k, 40k, 33.3k, 30k, 26.7k | 25k (A/4), 20k …
    expect(a.son).toEqual({ k: 1, bolum: 80_000 / 3 })
    expect(a.siradaki).toEqual({ k: 0, bolum: 25_000 })
  })

  it('gereken oy, eklenince gerçekten bir sandalye kazandırır ve bir eksiği kazandırmaz', () => {
    for (const s of a.satirlar) {
      const arti = oy.slice()
      arti[s.k] += s.gereken
      expect(dhondt(arti, 7)[s.k], `parti ${s.k}`).toBe(s.sandalye + 1)
      const eksik = oy.slice()
      eksik[s.k] += Math.max(0, s.gereken - 1)
      expect(dhondt(eksik, 7)[s.k], `parti ${s.k}`).toBe(s.sandalye)
      // Sandalyeyi kaybeden kimden olarak gösterilen parti
      const yeni = dhondt(arti, 7)
      const kayip = dhondt(oy, 7).findIndex((v, j) => yeni[j] < v)
      expect(kayip).toBe(s.kimden)
    }
  })

  it('barajı geçmeyen parti yarışa girmez', () => {
    const b = dhondtAnaliz(oy, [1, 1, 0, 1], 7)
    expect(b.satirlar[2].sandalye).toBe(0)
    expect(Number.isNaN(b.satirlar[2].gereken)).toBe(true)
    expect(b.satirlar.map((s) => s.sandalye).reduce((x, y) => x + y, 0)).toBe(7)
  })

  it('kıl payı en az ek oyla kazanılacak sandalyedir', () => {
    const enAz = Math.min(...a.satirlar.map((s) => s.gereken))
    expect(a.kilPayi?.gereken).toBe(enAz)
  })
})
