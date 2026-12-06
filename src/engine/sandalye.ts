import type { IttifakTanimi, PartiTanimi } from './tipler'

export interface SandalyeGirdisi {
  /** (I + 1) × K pay matrisi; son satır yurt dışı */
  p: Float64Array
  K: number
  /** Bölge yurt içi geçerli oyu */
  w: Float64Array
  /** Yurt dışı + gümrük geçerli oy toplamı */
  A: number
  /** Doluysa I × K bölge oyları (yurt dışı payı eklenmiş, D'Hondt'a giren) buraya yazılır; tüm partiler */
  bolgeOy?: Float64Array
  sandalye: Int32Array
  partiler: PartiTanimi[]
  ittifaklar: IttifakTanimi[]
  /** Baraj, oran (ör. 0.07) */
  baraj: number
}

export interface SandalyeSonucu {
  /** Yurt içi + yurt dışı toplam oy payı (barajda kullanılan) */
  toplamPay: Float64Array
  /** Barajı geçti mi (tek başına ya da ittifakla) */
  gecti: Uint8Array
  /** Ülke geneli sandalye */
  sandalye: Int32Array
  /** I × K bölge sandalyeleri */
  bolgeSandalye: Int32Array
}

/**
 * 2839 sayılı Kanun (7393 ile değişik) uyarınca sandalye dağıtımı:
 * 1. Baraj: toplam oyun %baraj'ını geçen (tam baraj yetmez; 2839 md. 33 "geçmeyen") parti ya da toplamı
 *    barajı geçen ittifakın üyesi.
 * 2. Yurt dışı oyları (298 md. 94/B): her bölgenin geçerli oyu aynı oranda (A / W) artırılır, bu ek oy
 *    partilere yurt dışı oydaki payları oranında bölünür: v_ik + A_k · w_i / W.
 * 3. Her bölgede barajı geçen partilerin KENDİ oylarına D'Hondt uygulanır.
 * "Diğer" hiçbir zaman sandalye almaz.
 */
export function sandalyeDagit(g: SandalyeGirdisi): SandalyeSonucu {
  const { p, K, w, A, sandalye, partiler, ittifaklar, baraj, bolgeOy } = g
  const I = w.length

  const yurtici = new Float64Array(K)
  for (let i = 0; i < I; i++) for (let k = 0; k < K; k++) yurtici[k] += w[i] * p[i * K + k]
  let W = 0
  for (let i = 0; i < I; i++) W += w[i]
  const disOy = new Float64Array(K)
  for (let k = 0; k < K; k++) disOy[k] = A * p[I * K + k]
  const toplamPay = new Float64Array(K)
  for (let k = 0; k < K; k++) toplamPay[k] = (yurtici[k] + disOy[k]) / (W + A)

  const gecti = new Uint8Array(K)
  const idx = new Map(partiler.map((pt, k) => [pt.id, k]))
  partiler.forEach((pt, k) => {
    if (pt.taban.tur !== 'kalan' && toplamPay[k] > baraj) gecti[k] = 1
  })
  for (const itt of ittifaklar) {
    const uyeler = itt.partiler.map((id) => idx.get(id)).filter((k): k is number => k !== undefined)
    const s = uyeler.reduce((a, k) => a + toplamPay[k], 0)
    if (s > baraj) for (const k of uyeler) if (partiler[k].taban.tur !== 'kalan') gecti[k] = 1
  }


  const bolgeSandalye = new Int32Array(I * K)
  const ulusal = new Int32Array(K)
  const oy = new Float64Array(K)
  for (let i = 0; i < I; i++) {
    const ek = w[i] / W
    for (let k = 0; k < K; k++) {
      const v = w[i] * p[i * K + k] + disOy[k] * ek
      if (bolgeOy) bolgeOy[i * K + k] = v
      oy[k] = gecti[k] ? v : 0
    }
    const S = sandalye[i]
    const s = bolgeSandalye.subarray(i * K, (i + 1) * K)
    for (let n = 0; n < S; n++) {
      let enIyi = -1
      let enIyiBolum = 0
      for (let k = 0; k < K; k++) {
        if (oy[k] <= 0) continue
        const b = oy[k] / (s[k] + 1)
        if (b > enIyiBolum || (b === enIyiBolum && enIyi >= 0 && oy[k] > oy[enIyi])) {
          enIyiBolum = b
          enIyi = k
        }
      }
      if (enIyi < 0) break
      s[enIyi]++
    }
    for (let k = 0; k < K; k++) ulusal[k] += s[k]
  }
  return { toplamPay, gecti, sandalye: ulusal, bolgeSandalye }
}
