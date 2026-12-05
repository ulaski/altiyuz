import { describe, expect, it } from 'vitest'
import { dhondt } from './dhondt'

describe('dhondt', () => {
  it('2023 Adana sonucunu üretir (15 sandalye)', () => {
    // AKP, CHP, MHP, İYİ, YSP — kaynak: 2023 seçim bölgesi sonuçları
    const votes = [440010, 408253, 157286, 153214, 138737]
    expect(dhondt(votes, 15)).toEqual([5, 5, 2, 2, 1])
  })

  it('toplam sandalye sayısını korur', () => {
    const seats = dhondt([30, 25, 20, 15, 10], 98)
    expect(seats.reduce((a, b) => a + b, 0)).toBe(98)
  })

  it('oyu sıfır olan partiye sandalye vermez', () => {
    expect(dhondt([10, 0, 5], 3)).toEqual([2, 0, 1])
  })
})
