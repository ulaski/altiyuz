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

  it('matris, oy sırası: aynı bölgede oyu yüksek olan parti daha az sandalye almaz', () => {
    // 2 bölge × 3 parti (A, M, Z). 0. bölgede M'nin oyu Z'den yüksek ama Z'nin ortalaması biraz fazla:
    // kısıtsız çözüm Z'ye verir (M 0, Z 1); sıralı çözümde M ≥ Z, ülke toplamları yine tutar
    const m = [1.5, 0.74, 0.76, 1.3, 0.7, 0]
    const pay = [0.45, 0.26, 0.25, 0.6, 0.35, 0.05]
    expect(Array.from(uzlasiMatrisi(m, 2, 3, [3, 2], [3, 1, 1]))).toEqual([2, 0, 1, 1, 1, 0])
    expect(Array.from(uzlasiMatrisi(m, 2, 3, [3, 2], [3, 1, 1], pay))).toEqual([1, 1, 1, 2, 0, 0])
  })

  it('matris, oy sırası ülke toplamlarıyla bağdaşmazsa kısıtsız çözüm (toplamlar her koşulda tutar)', () => {
    // Z yalnız 0. bölgede kazanabiliyor ve orada M'nin altında: Z'ye sandalye için M'ye de gerekir, M'nin toplamı yetmez
    const m = [1.0, 0.48, 0.52, 1.2, 0.8, 0]
    const pay = [0.5, 0.26, 0.24, 0.6, 0.4, 0]
    expect(Array.from(uzlasiMatrisi(m, 2, 3, [2, 2], [2, 1, 1], pay))).toEqual([1, 0, 1, 1, 1, 0])
  })

  it('matris, makullük: simülasyonlarda nadir görülen sayı, yerine sık görülen varsa seçilmez', () => {
    // 2 bölge × 2 parti, B'nin ülke toplamı 1. 0. bölgede B turların %10'unda, 1. bölgede %40'ında sandalye alıyor;
    // ortalamaya uzaklık 1. bölgeyi zaten seçer, makul aralık da 0. bölgeyi dışlar
    const H = 4
    const tur = 100
    const sayac = new Array(2 * 2 * H).fill(0)
    sayac[0 * H + 3] = 90 // 0. bölge A: 3 sandalye %90
    sayac[0 * H + 2] = 10
    sayac[1 * H + 0] = 90 // 0. bölge B: 0 sandalye %90
    sayac[1 * H + 1] = 10
    sayac[2 * H + 3] = 60 // 1. bölge A
    sayac[2 * H + 2] = 40
    sayac[3 * H + 0] = 60 // 1. bölge B
    sayac[3 * H + 1] = 40
    const m = [2.9, 0.1, 2.6, 0.4]
    const pay = [0.8, 0.2, 0.7, 0.3]
    const x = uzlasiMatrisi(m, 2, 2, [3, 3], [5, 1], pay, { sayac, H, tur })
    expect(Array.from(x)).toEqual([3, 0, 2, 1])
  })

  it('matris: hiç kazanılmamış hücreye sandalye konmaz', () => {
    const m = [2, 0, 0.5, 0.5]
    const x = uzlasiMatrisi(m, 2, 2, [2, 1], [2, 1])
    expect(x[1]).toBe(0)
  })
})
