/**
 * Uzlaşı meclisi: ekranda gösterilen tek meclis, bütün Monte Carlo turlarının özetinden kurulur.
 *
 * Tek bir turu seçmek ("temsilî tur", v1) ortancalardan 10 sandalyeye kadar sapıyor ve tohuma çok duyarlıydı:
 * 5.000 tur içinde bütün parti ve ittifak ortancalarına aynı anda uyan bir tur yok. Bunun yerine:
 *
 * 1. Parti sayıları (`uzlasiHedefi`), yukarıdan aşağı:
 *    - Bloklar (ittifaklar ve ittifaksız partiler) için ortak yüzdelik q: Σ_b Q_b(q) = 600. Parti ortancalarının
 *      toplamı 600 etmez (küçük partilerin dağılımı sağa çarpık; bugün ≈ 589), bu yüzden bütün bloklar aynı
 *      yüzdeliğe (≈ %50,5) kaydırılır. Kesirli değerler en büyük artıkla tamsayıya yuvarlanır.
 *    - Her ittifakın içinde üyeler yine ortak bir yüzdelikle ittifakın sandalyesine tamamlanır.
 *    Böylece her sayı ortancasının birkaç sandalye yakınındadır; turların yarısından azında sandalye alan
 *    parti 0 kalır.
 * 2. Bölge sandalyeleri (`uzlasiMatrisi`): satır toplamı bölge kontenjanı, sütun toplamı parti sayısı olan ve
 *    bölge ortalama sandalyelerine (bütün turlardan) en yakın (Σ (x − m)² en küçük) tamsayı matris. Hiçbir turda
 *    kazanılmamış hücreye sandalye konmaz. Ayrılabilir dışbükey ulaştırma problemi: satır satır açgözlü başlangıç,
 *    parti çizgesinde en kısa yollarla dengeleme, sonra negatif döngü iyileştirmesi.
 *
 * Kaynaklar ve karşılaştırma: YONTEM.md §7.4. Benzer uygulama: Europe Elects AP projeksiyonu (ortancalar +
 * toplamı meclis büyüklüğüne eşitleme); kontrollü yuvarlama (Cox ve Ernst 1982), çift oranlı dağıtım (Balinski
 * ve Demange).
 */

/** Sıralı dizide doğrusal aradeğerlemeli yüzdelik */
function yuzdelik(sirali: Float64Array, q: number): number {
  const n = sirali.length
  const h = (n - 1) * q
  const a = Math.floor(h)
  const b = Math.min(n - 1, a + 1)
  return sirali[a] + (sirali[b] - sirali[a]) * (h - a)
}

/** En büyük artık: kesirli değerleri toplamı `toplam` olan tamsayılara yuvarlar (eşitlikte küçük indis) */
export function enBuyukArtik(kesirli: number[], toplam: number): number[] {
  const taban = kesirli.map((v) => Math.floor(v + 1e-9))
  let kalan = toplam - taban.reduce((a, v) => a + v, 0)
  const sira = kesirli.map((v, k) => [v - taban[k], k] as const).sort((a, b) => b[0] - a[0] || a[1] - b[1])
  for (let j = 0; kalan > 0 && sira.length; j = (j + 1) % sira.length, kalan--) taban[sira[j][1]]++
  return taban
}

/** Ortak yüzdelik: Σ Q_k(q) = toplam olan q (ikiye bölme), sonra en büyük artıkla tamsayı */
export function ortakYuzdelik(siraliDiziler: Float64Array[], toplam: number): { q: number; hedef: number[] } {
  const T = (q: number) => siraliDiziler.reduce((a, s) => a + yuzdelik(s, q), 0)
  let lo = 0
  let hi = 1
  for (let it = 0; it < 50; it++) {
    const orta = (lo + hi) / 2
    if (T(orta) < toplam) lo = orta
    else hi = orta
  }
  const q = (lo + hi) / 2
  return { q, hedef: enBuyukArtik(siraliDiziler.map((s) => yuzdelik(s, q)), toplam) }
}

/**
 * Parti sayıları (uzunluk K, toplam `toplam`): bloklar arasında, sonra ittifak içinde ortak yüzdelik.
 * @param sandalye tur × K parti sandalyeleri
 * @param gruplar ittifakların parti indisleri (boş olmayan); ittifaksız partiler tek başına blok sayılır
 */
export function uzlasiHedefi(
  sandalye: ArrayLike<number>,
  tur: number,
  K: number,
  gruplar: number[][],
  toplam = 600,
): { hedef: number[]; q: number } {
  const sutun = (f: (s: number) => number) => Float64Array.from({ length: tur }, (_, s) => f(s)).sort()
  const parti = Array.from({ length: K }, (_, k) => sutun((s) => sandalye[s * K + k]))
  const icinde = new Set(gruplar.flat())
  const bloklar = [...gruplar.filter((g) => g.length), ...Array.from({ length: K }, (_, k) => k).filter((k) => !icinde.has(k)).map((k) => [k])]
  const ust = ortakYuzdelik(
    bloklar.map((g) => (g.length === 1 ? parti[g[0]] : sutun((s) => g.reduce((t, k) => t + sandalye[s * K + k], 0)))),
    toplam,
  )
  const hedef = new Array<number>(K).fill(0)
  bloklar.forEach((g, b) => {
    if (g.length === 1) hedef[g[0]] = ust.hedef[b]
    else {
      const ic = ortakYuzdelik(g.map((k) => parti[k]), ust.hedef[b])
      g.forEach((k, j) => (hedef[k] = ic.hedef[j]))
    }
  })
  return { hedef, q: ust.q }
}

/**
 * Bölge × parti tamsayı matrisi: satır toplamı = kontenjan, sütun toplamı = hedef, Σ (x − m)² en küçük.
 * m_ik = 0 olan hücreye sandalye konmaz.
 * @param m I × K bölge ortalama sandalyeleri
 */
export function uzlasiMatrisi(
  m: ArrayLike<number>,
  I: number,
  K: number,
  kontenjan: ArrayLike<number>,
  hedef: number[],
): Uint8Array {
  const x = new Int32Array(I * K)
  // Bir sandalye eklemenin / çıkarmanın amaç fonksiyonuna katkısı ((x ± 1 − m)² − (x − m)²)
  const arti = (n: number, k: number) => (m[n] <= 0 || hedef[k] <= 0 ? Infinity : 2 * (x[n] - m[n]) + 1)
  const eksi = (n: number) => (x[n] <= 0 ? Infinity : -2 * (x[n] - m[n]) + 1)

  // 1) Satır satır açgözlü: her sandalye en ucuz partiye
  for (let i = 0; i < I; i++) {
    for (let j = 0; j < kontenjan[i]; j++) {
      let en = -1
      let enM = Infinity
      for (let k = 0; k < K; k++) {
        const c = arti(i * K + k, k)
        if (c < enM) {
          enM = c
          en = k
        }
      }
      if (en < 0) throw new Error(`Uzlaşı: ${i}. bölge doldurulamadı`)
      x[i * K + en]++
    }
  }

  /** a → c kenarı: bir bölgede a'dan bir sandalye alıp c'ye vermenin en ucuz maliyeti ve bölgesi */
  const kenarlar = () => {
    const w = new Float64Array(K * K).fill(Infinity)
    const hangi = new Int32Array(K * K).fill(-1)
    for (let i = 0; i < I; i++) {
      for (let a = 0; a < K; a++) {
        const ca = eksi(i * K + a)
        if (ca === Infinity) continue
        for (let c = 0; c < K; c++) {
          if (c === a) continue
          const v = ca + arti(i * K + c, c)
          if (v < w[a * K + c]) {
            w[a * K + c] = v
            hangi[a * K + c] = i
          }
        }
      }
    }
    return w
  }
  /** Yolu ya da döngüyü uygular; her kenarın bölgesi o anki duruma göre yeniden seçilir */
  const uygula = (yol: [number, number][]) => {
    for (const [a, c] of yol) {
      let en = -1
      let enM = Infinity
      for (let i = 0; i < I; i++) {
        const v = eksi(i * K + a) + arti(i * K + c, c)
        if (v < enM) {
          enM = v
          en = i
        }
      }
      if (en < 0) throw new Error('Uzlaşı: kenar uygulanamadı')
      x[en * K + a]--
      x[en * K + c]++
    }
  }

  // 2) Dengeleme: fazlası olan partilerden eksiği olanlara en kısa yol (Bellman–Ford)
  const sut = new Int32Array(K)
  for (let i = 0; i < I; i++) for (let k = 0; k < K; k++) sut[k] += x[i * K + k]
  for (let adim = 0; ; adim++) {
    if (adim > 10_000) throw new Error('Uzlaşı: dengeleme yakınsamadı')
    const fazla: number[] = []
    const eksik: number[] = []
    for (let k = 0; k < K; k++) {
      if (sut[k] > hedef[k]) fazla.push(k)
      else if (sut[k] < hedef[k]) eksik.push(k)
    }
    if (!fazla.length) break
    const w = kenarlar()
    const uz = new Float64Array(K).fill(Infinity)
    const once = new Int32Array(K).fill(-1)
    for (const a of fazla) uz[a] = 0
    for (let t = 0; t < K; t++) {
      let degisti = false
      for (let a = 0; a < K; a++) {
        if (uz[a] === Infinity) continue
        for (let c = 0; c < K; c++) {
          const v = uz[a] + w[a * K + c]
          if (v < uz[c] - 1e-12) {
            uz[c] = v
            once[c] = a
            degisti = true
          }
        }
      }
      if (!degisti) break
    }
    let son = -1
    for (const b of eksik) if (son < 0 || uz[b] < uz[son]) son = b
    if (son < 0 || uz[son] === Infinity) throw new Error('Uzlaşı: matris kurulamadı')
    const yol: [number, number][] = []
    for (let c = son; once[c] >= 0 && !fazla.includes(c); c = once[c]) {
      yol.push([once[c], c])
      if (yol.length > K) throw new Error('Uzlaşı: döngü')
    }
    yol.reverse()
    uygula(yol)
    sut[yol[0][0]]--
    sut[son]++
  }

  // 3) Negatif döngü iyileştirmesi: sütun toplamlarını koruyarak amaç fonksiyonunu düşüren takaslar
  const amac = () => {
    let f = 0
    for (let n = 0; n < I * K; n++) f += (x[n] - m[n]) ** 2
    return f
  }
  for (let tur = 0; tur < 1000; tur++) {
    const w = kenarlar()
    const uz = new Float64Array(K)
    const once = new Int32Array(K).fill(-1)
    let son = -1
    for (let t = 0; t <= K; t++) {
      son = -1
      for (let a = 0; a < K; a++) {
        for (let c = 0; c < K; c++) {
          const v = uz[a] + w[a * K + c]
          if (v < uz[c] - 1e-9) {
            uz[c] = v
            once[c] = a
            son = c
          }
        }
      }
      if (son < 0) break
    }
    if (son < 0) break
    // K kez geri giderek döngünün içine düş, sonra döngüyü topla
    for (let t = 0; t < K; t++) son = once[son]
    const dongu: [number, number][] = []
    let c = son
    do {
      dongu.push([once[c], c])
      c = once[c]
    } while (c !== son && dongu.length <= K)
    const once0 = amac()
    const yedek = x.slice()
    uygula(dongu.reverse())
    if (amac() >= once0 - 1e-9) {
      x.set(yedek)
      break
    }
  }

  const out = new Uint8Array(I * K)
  for (let n = 0; n < I * K; n++) out[n] = x[n]
  return out
}
