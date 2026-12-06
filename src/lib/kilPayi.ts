/**
 * Kıl payı bölgeler, bütün simülasyonlardan: son sandalyenin hangi partiye gideceği simülasyonlarda en çok değişen
 * bölgeler. Bir partinin bölgedeki ortalama sandalyesi tam sayıdan ne kadar uzaksa (2,5 gibi) o partinin son
 * sandalyesi turlar arasında o kadar gidip geliyor. Bölgenin puanı partilerin tam sayıya uzaklıkları toplamı
 * (iki parti arasında yarı yarıya el değiştiren tek sandalye ≈ 1). Tek bir simülasyonun "66 oy" gibi tesadüfü yerine
 * gerçek belirsizlik; olasılık yüzdesi yerine ortalama sandalye gösterilir.
 */
export interface BelirsizBolge {
  i: number
  puan: number
  /**
   * Sandalyesi belirsiz partiler (tam sayıya uzaklığı ≥ 0,25), ortalama sandalyesi en büyük en fazla dört parti,
   * büyükten küçüğe
   */
  partiler: { id: string; ort: number }[]
}

export function belirsizBolgeler(ortSandalye: ArrayLike<number>, partiler: string[], I: number, enAz = 0.2): BelirsizBolge[] {
  const K = partiler.length
  const out: BelirsizBolge[] = []
  for (let i = 0; i < I; i++) {
    let puan = 0
    const cekisen: { id: string; ort: number; u: number }[] = []
    for (let k = 0; k < K; k++) {
      const m = ortSandalye[i * K + k]
      const f = m - Math.floor(m)
      const u = Math.min(f, 1 - f)
      puan += u
      if (u >= 0.25) cekisen.push({ id: partiler[k], ort: m, u })
    }
    if (puan >= enAz && cekisen.length >= 2) {
      const ilk = cekisen.sort((a, b) => b.ort - a.ort).slice(0, 4)
      out.push({ i, puan, partiler: ilk.map(({ id, ort }) => ({ id, ort })) })
    }
  }
  return out.sort((a, b) => b.puan - a.puan)
}
