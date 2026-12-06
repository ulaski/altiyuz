import { describe, expect, it } from 'vitest'
import { enBuyukArtik, ortakYuzdelik, uzlasiHedefi, uzlasiMatrisi } from './uzlasi'

describe('uzlaşı meclisi', () => {
  it('en büyük artık toplamı tutturur', () => {
    expect(enBuyukArtik([1.6, 2.3, 0.1], 4)).toEqual([2, 2, 0])
    expect(enBuyukArtik([1.5, 1.5], 3)).toEqual([2, 1])
  })

  it('ortak yüzdelik: toplamı tutan aynı yüzdelik', () => {
    const a = Float64Array.from([0, 1, 2, 3, 4])
    const b = Float64Array.from([10, 11, 12, 13, 14])
    const { hedef, q } = ortakYuzdelik([a, b], 16)
    expect(hedef.reduce((x, y) => x + y, 0)).toBe(16)
    expect(q).toBeGreaterThan(0.5)
  })

  it('hedef: ittifak toplamı ortancasına yakın, ittifak içi toplamı tutar, az kazanan parti 0', () => {
    // 3 parti, 5 tur, 10 sandalye: 0 ve 1 ittifak; 2 turların çoğunda 0
    const s = [6, 4, 0, 5, 4, 1, 6, 3, 1, 7, 3, 0, 5, 5, 0]
    const { hedef } = uzlasiHedefi(s, 5, 3, [[0, 1]], 10)
    expect(hedef.reduce((a, v) => a + v, 0)).toBe(10)
    expect(hedef[2]).toBe(0)
  })

  it('matris: satır ve sütun toplamları tutar, ortalamaya en yakın tamsayılar', () => {
    // 3 bölge × 2 parti
    const m = [1.6, 0.4, 2.5, 1.5, 0.2, 0.8]
    const x = uzlasiMatrisi(m, 3, 2, [2, 4, 1], [4, 3])
    expect(Array.from(x)).toEqual([2, 0, 2, 2, 0, 1])
    for (let n = 0; n < m.length; n++) expect(Math.abs(x[n] - m[n])).toBeLessThan(1)
  })

  it('matris: hiç kazanılmamış hücreye sandalye konmaz', () => {
    const m = [2, 0, 0.5, 0.5]
    const x = uzlasiMatrisi(m, 2, 2, [2, 1], [2, 1])
    expect(x[1]).toBe(0)
  })
})
