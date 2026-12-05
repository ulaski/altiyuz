import { akis } from './akis'
import { sandalyeDagit } from './sandalye'
import { yapisal, type Taban23 } from './taban'
import type { Senaryo } from './tipler'

export interface ProjeksiyonSonucu {
  partiler: string[]
  /** Yurt içi ulusal pay (normalize edilmiş hedef) */
  yurticiPay: Float64Array
  /** Yurt içi + yurt dışı toplam pay */
  toplamPay: Float64Array
  gecti: Uint8Array
  sandalye: Int32Array
  /** I × K bölge yurt içi payları */
  bolgePay: Float64Array
  /** Yurt dışı birimindeki paylar */
  yurtdisiPay: Float64Array
  /** I × K bölge sandalyeleri */
  bolgeSandalye: Int32Array
  ittifakSandalye: Record<string, number>
}

/** Senaryodaki hedefleri parti sırasına göre oran dizisine çevirir (toplamı 1). */
export function hedefDizisi(senaryo: Senaryo): Float64Array {
  const T = new Float64Array(senaryo.partiler.length)
  senaryo.partiler.forEach((p, k) => (T[k] = Math.max(0, senaryo.hedef[p.id] ?? 0)))
  const s = T.reduce((a, v) => a + v, 0)
  if (!(s > 0)) throw new Error('Senaryoda oy payı girilmemiş')
  for (let k = 0; k < T.length; k++) T[k] /= s
  return T
}

/**
 * Deterministik merkez projeksiyon: senaryo → bölge payları → sandalyeler.
 * Monte Carlo (Faz 3) aynı adımları gürültüyle tekrarlar.
 */
export function hesapla(senaryo: Senaryo, taban: Taban23): ProjeksiyonSonucu {
  const { partiler, ittifaklar } = senaryo
  const K = partiler.length
  const I = taban.I
  const T = hedefDizisi(senaryo)
  const theta = new Float64Array(K)
  partiler.forEach((p, k) => (theta[k] = p.theta ?? 0))

  const p0 = yapisal(taban, partiler, T)
  const p = akis(p0, I + 1, K, taban.w, T, theta)
  const s = sandalyeDagit({
    p, K, w: taban.w, A: taban.A, sandalye: taban.sandalye,
    partiler, ittifaklar, baraj: senaryo.baraj / 100,
  })

  const ittifakSandalye: Record<string, number> = {}
  for (const itt of ittifaklar) {
    ittifakSandalye[itt.id] = itt.partiler.reduce((a, id) => {
      const k = partiler.findIndex((pt) => pt.id === id)
      return a + (k >= 0 ? s.sandalye[k] : 0)
    }, 0)
  }

  return {
    partiler: partiler.map((pt) => pt.id),
    yurticiPay: T,
    toplamPay: s.toplamPay,
    gecti: s.gecti,
    sandalye: s.sandalye,
    bolgePay: p.slice(0, I * K),
    yurtdisiPay: p.slice(I * K, (I + 1) * K),
    bolgeSandalye: s.bolgeSandalye,
    ittifakSandalye,
  }
}
