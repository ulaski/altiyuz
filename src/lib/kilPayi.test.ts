import { describe, expect, it } from 'vitest'
import { belirsizBolgeler } from './kilPayi'

describe('kıl payı (bütün simülasyonlar)', () => {
  it('ortalaması tam sayıdan uzak bölgeler önce; kesin bölge listede yok', () => {
    const partiler = ['akp', 'yep', 'dem']
    // 0: kesin (2, 1, 0); 1: akp–yep yarı yarıya (1,5 / 1,5); 2: hafif çekişme (2,7 / 0,3)
    const ort = [2, 1, 0, 1.5, 1.5, 0, 2.7, 0.3, 0]
    const r = belirsizBolgeler(ort, partiler, 3)
    expect(r.map((x) => x.i)).toEqual([1, 2])
    expect(r[0].puan).toBeCloseTo(1)
    expect(r[0].partiler.map((p) => p.id)).toEqual(['akp', 'yep'])
    expect(r[1].partiler.map((p) => p.id)).toEqual(['akp', 'yep'])
  })

  it('en çok dört parti: sandalyesi belirsiz olanlardan en büyükleri, ortalamaya göre sıralı', () => {
    const partiler = ['akp', 'yep', 'mhp', 'chp', 'yrp', 'bbp']
    const ort = [7.6, 2.4, 1.7, 0.6, 0.5, 0.2]
    const r = belirsizBolgeler(ort, partiler, 1)
    expect(r[0].partiler.map((p) => p.id)).toEqual(['akp', 'yep', 'mhp', 'chp'])
  })
})
