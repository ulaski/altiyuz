import { describe, expect, it } from 'vitest'
import { akis } from './akis'
import { tabanHazirla, yapisal } from './taban'
import { partiler2023, veri } from './yardimci.test-util'

const taban = tabanHazirla(veri, { ortakListeDuzelt: false, girmedigiBolgeler: [] })
const K = partiler2023.length
const I = taban.I
const R = I + 1
const p0 = yapisal(taban, partiler2023, taban.B23)
const sifirTheta = new Float64Array(K)
const k = (id: string) => partiler2023.findIndex((p) => p.id === id)

function ulusal(p: Float64Array): Float64Array {
  const N = new Float64Array(K)
  for (let i = 0; i < I; i++) for (let j = 0; j < K; j++) N[j] += (taban.w[i] * p[i * K + j]) / taban.W
  return N
}

/** AKP −6, CHP +4, YSP +1, MHP −1, YRP +2 puan */
function senaryo(): Float64Array {
  const T = taban.B23.slice()
  T[k('akp')] -= 0.06
  T[k('chp')] += 0.04
  T[k('ysp')] += 0.01
  T[k('mhp')] -= 0.01
  T[k('yrp')] += 0.02
  return T
}

describe('akış modeli', () => {
  it('hedef = taban ise matrisi değiştirmez', () => {
    const p = akis(p0, R, K, taban.w, taban.B23, sifirTheta)
    expect(Array.from(p)).toEqual(Array.from(p0))
  })

  it('ulusal yurt içi hedefi tam tutturur, negatif pay üretmez, satırlar 1e toplanır', () => {
    const T = senaryo()
    const p = akis(p0, R, K, taban.w, T, sifirTheta)
    const N = ulusal(p)
    for (let j = 0; j < K; j++) expect(N[j]).toBeCloseTo(T[j], 10)
    for (let r = 0; r < R; r++) {
      let s = 0
      for (let j = 0; j < K; j++) {
        expect(p[r * K + j]).toBeGreaterThanOrEqual(0)
        s += p[r * K + j]
      }
      expect(s).toBeCloseTo(1, 10)
    }
  })

  it('θ = 0 iken kaybeden parti her bölgede aynı oranda (T/B) küçülür', () => {
    const T = senaryo()
    const p = akis(p0, R, K, taban.w, T, sifirTheta)
    const j = k('akp')
    const oran = T[j] / taban.B23[j]
    for (let r = 0; r < R; r++) expect(p[r * K + j]).toBeCloseTo(p0[r * K + j] * oran, 12)
  })

  it('θ = 0.5, bölgesel yoğun partinin kazancını zayıf olduğu yerlere daha az yayar', () => {
    const T = taban.B23.slice()
    T[k('ysp')] += 0.03
    T[k('akp')] -= 0.03
    const j = k('ysp')
    const theta = new Float64Array(K)
    theta[j] = 0.5
    const duz = akis(p0, R, K, taban.w, T, sifirTheta)
    const yogun = akis(p0, R, K, taban.w, T, theta)
    const rize = veri.bolgeler.findIndex((b) => b.id === 'rize')
    const diyarbakir = veri.bolgeler.findIndex((b) => b.id === 'diyarbakir')
    expect(yogun[rize * K + j]).toBeLessThan(duz[rize * K + j])
    expect(yogun[diyarbakir * K + j]).toBeGreaterThan(duz[diyarbakir * K + j])
    const N = ulusal(yogun)
    expect(N[j]).toBeCloseTo(T[j], 8)
  })
})
