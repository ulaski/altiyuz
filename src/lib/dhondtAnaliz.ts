/**
 * Bir bölgenin D'Hondt dağılımını açıklayan hesaplar: bölen tablosu, son sandalye ve kıl payı.
 * Girdi, meclis grafiğindeki simülasyonun bölge oylarıdır (yurt dışı payı eklenmiş).
 */

export interface DhondtSatiri {
  /** Parti indeksi (girdi sırasıyla) */
  k: number
  oy: number
  sandalye: number
  /** Barajı geçti mi (geçmeyen parti sandalye alamaz, bölümleri yarışa girmez) */
  gecti: boolean
  /** oy / 1, oy / 2, … oy / n */
  bolumler: number[]
  /**
   * Bir sandalye daha için gereken ek oy (diğer partilerin oyu sabitken); barajı geçmeyen parti için NaN.
   * Bu oyla `kimden` partisinin son sandalyesini alır.
   */
  gereken: number
  kimden: number
}

export interface DhondtAnalizi {
  satirlar: DhondtSatiri[]
  /** Sandalye kazanan en küçük bölüm ve sahibi */
  son: { k: number; bolum: number } | null
  /** Sandalye kazanamayan en büyük bölüm ve sahibi */
  siradaki: { k: number; bolum: number } | null
  /** Bölgenin kıl payı: en az ek oyla sandalye kazanacak parti */
  kilPayi: { k: number; kimden: number; gereken: number } | null
}

/**
 * @param oy Parti oyları (girdi sırası korunur)
 * @param gecti Barajı geçenler
 * @param S Bölgenin sandalye sayısı
 * @param n Tabloda gösterilecek bölen sayısı (varsayılan S)
 */
export function dhondtAnaliz(oy: ArrayLike<number>, gecti: ArrayLike<number | boolean>, S: number, n = S): DhondtAnalizi {
  const K = oy.length
  const bolumler: { k: number; d: number; q: number }[] = []
  for (let k = 0; k < K; k++) {
    if (!gecti[k] || !(oy[k] > 0)) continue
    for (let d = 1; d <= S; d++) bolumler.push({ k, d, q: oy[k] / d })
  }
  // Büyükten küçüğe; eşitlikte toplam oyu büyük olan önce (sandalyeDagit ile aynı)
  bolumler.sort((a, b) => b.q - a.q || oy[b.k] - oy[a.k])
  const kazanan = bolumler.slice(0, S)
  const sandalye = new Array<number>(K).fill(0)
  for (const b of kazanan) sandalye[b.k]++

  const satirlar: DhondtSatiri[] = []
  for (let k = 0; k < K; k++) {
    const g = !!gecti[k] && oy[k] > 0
    let gereken = NaN
    let kimden = -1
    if (g) {
      // k bir sandalye daha alırsa, diğerlerinin bölümleri arasında (S − s_k)'inci en büyüğü dışarıda kalır
      const digerleri = bolumler.filter((b) => b.k !== k)
      const esik = digerleri[S - sandalye[k] - 1]
      if (esik) {
        // Bölüm eşitliğinde toplam oyu büyük olan kazanır
        const t = esik.q * (sandalye[k] + 1) - oy[k]
        let x = Math.ceil(t)
        if (x === t && oy[k] + x <= oy[esik.k]) x++
        gereken = Math.max(0, x)
        kimden = esik.k
      }
    }
    satirlar.push({
      k,
      oy: oy[k],
      sandalye: sandalye[k],
      gecti: g,
      bolumler: Array.from({ length: n }, (_, d) => oy[k] / (d + 1)),
      gereken,
      kimden,
    })
  }

  const sonB = kazanan[kazanan.length - 1]
  const siraB = bolumler[S]
  let kilPayi: DhondtAnalizi['kilPayi'] = null
  for (const s of satirlar) {
    if (s.kimden >= 0 && (!kilPayi || s.gereken < kilPayi.gereken)) kilPayi = { k: s.k, kimden: s.kimden, gereken: s.gereken }
  }
  return {
    satirlar,
    son: sonB ? { k: sonB.k, bolum: sonB.q } : null,
    siradaki: siraB ? { k: siraB.k, bolum: siraB.q } : null,
    kilPayi,
  }
}
