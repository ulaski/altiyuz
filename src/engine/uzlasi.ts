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
 * 2. Bölge sandalyeleri (`uzlasiMatrisi`): satır toplamı bölge kontenjanı, sütun toplamı parti sayısı olan tamsayı
 *    matris. Kurallar: aynı bölgede oyu (ortanca) yüksek olan parti daha az sandalye almaz; her sayı o hücrenin
 *    simülasyonlardaki dağılımında makul aralıktadır (iki uçtan en az %25, olmazsa %15, %10, %5 olasılıkla görülen);
 *    bu koşullar içinde bölge ortalama sandalyelerine en yakın (Σ (x − m)² en küçük). Hiçbir turda kazanılmamış
 *    hücreye sandalye konmaz. Koşullar ülke toplamlarıyla bağdaşmazsa önce makullük, en sonda sıra bırakılır.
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

/** Makullük eşikleri, sıkıdan gevşeğe */
export const MAKUL_ESIKLER = [0.25, 0.15, 0.1, 0.05]

/** Her hücre için [alt, üst]: P(X ≤ alt) ≥ q olan en küçük alt, P(X ≥ üst) ≥ q olan en büyük üst */
function makulAralik(d: BolgeDagilimi, N: number, q: number): { alt: Int32Array; ust: Int32Array } {
  const alt = new Int32Array(N)
  const ust = new Int32Array(N)
  for (let n = 0; n < N; n++) {
    let birikim = 0
    let a = -1
    let u = 0
    for (let v = 0; v < d.H; v++) {
      const c = d.sayac[n * d.H + v]
      if (a < 0 && birikim + c >= q * d.tur) a = v
      // P(X ≥ v) = 1 − P(X < v)
      if (d.tur - birikim >= q * d.tur) u = v
      birikim += c
    }
    alt[n] = Math.max(0, a)
    ust[n] = u
  }
  return { alt, ust }
}

/** Bölge × parti sandalye sayısı sayaçları: sayac[(i·K + k)·H + s] = s sandalyenin görüldüğü tur sayısı */
export interface BolgeDagilimi {
  sayac: ArrayLike<number>
  H: number
  tur: number
}

/**
 * Bölge × parti tamsayı matrisi: satır toplamı = kontenjan, sütun toplamı = hedef, Σ (x − m)² en küçük.
 * m_ik = 0 olan hücreye sandalye konmaz.
 *
 * Oy sırası kısıtı (`sira`: bölge oy payı ortancası): aynı bölgede oyu yüksek olan parti, düşük olandan az sandalye
 * alamaz. D'Hondt tek bir seçimde bunu hiç yapmaz; kısıt olmadan, bir partinin ülke toplamı için gereken fazladan
 * sandalye oy sırasına bakılmadan sapmayı en az artıran bölgeye konuyordu (İstanbul III'te %3,9'luk parti 2,
 * %4,2'lik parti 1 sandalye). Ülke toplamları simülasyonlardan gelmeye devam eder: gösterilen ortanca oylara tek bir
 * D'Hondt uygulamak küçük partilerin yalnızca bazı turlarda kazandığı sandalyeleri siler (Cumhur +12, Zafer 9 → 3).
 * Kısıt yalnızca o bölgede sandalye alabilen partiler (m > 0, hedef > 0) arasında geçerlidir.
 * @param m I × K bölge ortalama sandalyeleri
 * @param sira I × K bölge oy payları (ortanca); verilmezse kısıtsız
 * @param dagilim bölge × parti sandalye sayısının simülasyonlardaki dağılımı. Verilirse her sayı makul aralıkta kalır
 *   (`MAKUL_ESIKLER`: iki uçtan en az q olasılıkla görülen değerler; ör. turların %10'unda sandalye alan partiye
 *   sandalye verilmez). Amaç yine Σ (x − m)²: −ln P amacı büyük bölgeleri fark yutan yere çeviriyordu.
 */
export function uzlasiMatrisi(
  m: ArrayLike<number>,
  I: number,
  K: number,
  kontenjan: ArrayLike<number>,
  hedef: number[],
  sira?: ArrayLike<number>,
  dagilim?: BolgeDagilimi,
): Uint8Array {
  if (!sira) return serbestMatris(m, I, K, kontenjan, hedef)
  let x: Int32Array | null = null
  // Makullük sınırı: gösterilen sayı, hücrenin simülasyonlardaki dağılımında iki uçtan en az q olasılıkla görülen
  // aralıkta. Ülke toplamları tutmazsa sınır gevşer; en sonda sınırsız.
  for (const q of dagilim ? MAKUL_ESIKLER : []) {
    try {
      const r = siraliMatris(m, I, K, kontenjan, hedef, sira, makulAralik(dagilim!, I * K, q))
      if (r.tamam) {
        x = r.x
        break
      }
    } catch {
      // Bu eşikte bir bölge sırayla doldurulamadı: gevşet
    }
  }
  if (!x) {
    try {
      const r = siraliMatris(m, I, K, kontenjan, hedef, sira)
      if (r.tamam) x = r.x
    } catch {
      // aşağıda kısıtsız
    }
  }
  // Son çare: sırasız (ülke toplamları her koşulda tutar; Tek Meclis bozulmaz)
  if (!x) return serbestMatris(m, I, K, kontenjan, hedef)
  const out = new Uint8Array(I * K)
  for (let n = 0; n < I * K; n++) out[n] = x[n]
  return out
}

/**
 * Oy sırasına uyan matris (sütun toplamı tutturulamazsa en yakın; çağıran sütun toplamlarını ülke sayısı olarak alır).
 *
 * Lagrange ayrıştırması: her partiye bir fiyat π_k. Fiyatlar verildiğinde her bölge ayrı ayrı ve kesin çözülür:
 * oy sırasına göre dizili partilerde sandalyeler artmayan bir dizi, toplamı kontenjan, Σ (x − m)² − π_k x en küçük
 * (dinamik programlama). Fiyatlar, ülke toplamı eksik kalan partide artırılır, fazla olanda azaltılır. Kalan birkaç
 * sandalyelik fark sırayı koruyan tek ve iki hamleli taşımalarla kapatılır, sonra Σ (x − m)²'yi düşüren takaslar.
 * `sinir` verilirse her hücre [alt, üst] içinde kalır (hem DP hem taşımalar); verilmezse üst sınır ⌈m⌉ + 2.
 */
function siraliMatris(
  m: ArrayLike<number>,
  I: number,
  K: number,
  kontenjan: ArrayLike<number>,
  hedef: number[],
  sira: ArrayLike<number>,
  sinir?: { alt: Int32Array; ust: Int32Array },
): { x: Int32Array; tamam: boolean } {
  const uygun = (n: number, k: number) => m[n] > 0 && hedef[k] > 0
  const deger = (n: number, v: number) => (v - m[n]) ** 2
  /** Hücrenin alabileceği en az / en çok sandalye */
  const altS = (n: number) => (sinir ? sinir.alt[n] : 0)
  const ustS = (n: number) => (sinir ? sinir.ust[n] : Math.ceil(m[n]) + 2)
  const dizi: number[][] = []
  for (let i = 0; i < I; i++) {
    const ks = Array.from({ length: K }, (_, k) => k).filter((k) => uygun(i * K + k, k))
    ks.sort((a, b) => sira[i * K + b] - sira[i * K + a] || a - b)
    dizi.push(ks)
  }
  const esit = (i: number, a: number, b: number) => Math.abs(sira[i * K + a] - sira[i * K + b]) <= 1e-9

  const x = new Int32Array(I * K)
  /** Bir bölgeyi verilen fiyatlarla kesin çöz (x'e yazar). Eşit oylu komşular arasında sıra serbest değil: basitlik için
   *  onlar da sıralı kabul edilir; eşit oy pratikte görülmez. */
  // DP tamponları bir kez ayrılır (simülasyon modunda her değişiklikte yüzlerce kez çağrılır)
  let Smaks = 0
  for (let i = 0; i < I; i++) Smaks = Math.max(Smaks, kontenjan[i])
  const Wm = Smaks + 1
  let gA = new Float64Array(Wm * Wm)
  let gB = new Float64Array(Wm * Wm)
  const secim = new Int16Array(K * Wm * Wm)
  const bolgeCoz = (i: number, pi: Float64Array) => {
    const ks = dizi[i]
    const n = ks.length
    const S = kontenjan[i]
    if (n === 0) return
    const W = S + 1
    // g(r, c): sıradaki partiler r sandalyeyi, her biri c'yi geçmeden paylaşırsa en küçük maliyet.
    // g(r, c) = min(g(r, c − 1), h(r, c)), h(r, v) = maliyet(v) + g'(r − v, v): c üzerinde birikimli en küçük, O(S²)
    let sonraki = gA
    let simdi = gB
    for (let r = 0; r <= S; r++) for (let c = 0; c <= S; c++) sonraki[r * W + c] = r === 0 ? 0 : Infinity
    for (let t = n - 1; t >= 0; t--) {
      const k = ks[t]
      const n0 = i * K + k
      const p = pi[k]
      const ust = Math.min(S, ustS(n0))
      const alt = altS(n0)
      const sec = t * Wm * Wm
      for (let r = 0; r <= S; r++) {
        let en = Infinity
        let enX = -1
        for (let c = 0; c <= S; c++) {
          if (c >= alt && c <= ust && c <= r) {
            const f = deger(n0, c) - p * c + sonraki[(r - c) * W + c]
            if (f < en - 1e-12) {
              en = f
              enX = c
            }
          }
          simdi[r * W + c] = en
          secim[sec + r * W + c] = enX
        }
      }
      const g = sonraki
      sonraki = simdi
      simdi = g
    }
    gA = sonraki
    gB = simdi
    if (sonraki[S * W + S] === Infinity) throw new Error(`Uzlaşı: ${i}. bölge sırayla doldurulamadı`)
    let r = S
    let c = S
    for (let t = 0; t < n; t++) {
      const v = secim[t * Wm * Wm + r * W + c]
      x[i * K + ks[t]] = v
      r -= v
      c = v
    }
  }


  const pi = new Float64Array(K)
  const sut = new Int32Array(K)
  const hesapla = () => {
    x.fill(0)
    for (let i = 0; i < I; i++) bolgeCoz(i, pi)
    sut.fill(0)
    for (let i = 0; i < I; i++) for (let k = 0; k < K; k++) sut[k] += x[i * K + k]
    let fark = 0
    for (let k = 0; k < K; k++) fark += Math.abs(sut[k] - hedef[k])
    return fark
  }
  // Fiyat araması: alt gradyan, adım küçülerek; en iyi (en küçük fark) çözüm saklanır
  let enIyi = x.slice()
  let enFark = hesapla()
  enIyi = x.slice()
  for (let it = 0; it < 120 && enFark > 0; it++) {
    const adim = 1.2 / (1 + it / 8)
    for (let k = 0; k < K; k++) pi[k] += adim * Math.sign(hedef[k] - sut[k])
    const f = hesapla()
    if (f < enFark) {
      enFark = f
      enIyi = x.slice()
    }
  }
  x.set(enIyi)
  sut.fill(0)
  for (let i = 0; i < I; i++) for (let k = 0; k < K; k++) sut[k] += x[i * K + k]

  /** i bölgesinde a'dan c'ye bir sandalye taşınırsa sıra korunur mu (dizideki komşulara bakmak yeter) */
  const olur = (i: number, a: number, c: number): boolean => {
    if (a === c || x[i * K + a] <= 0 || !uygun(i * K + c, c)) return false
    if (x[i * K + a] - 1 < altS(i * K + a) || x[i * K + c] + 1 > ustS(i * K + c)) return false
    const d = dizi[i]
    const yeni = (k: number) => x[i * K + k] - (k === a ? 1 : 0) + (k === c ? 1 : 0)
    for (const k of [a, c]) {
      const j = d.indexOf(k)
      if (j > 0 && !esit(i, d[j - 1], k) && yeni(d[j - 1]) < yeni(k)) return false
      if (j < d.length - 1 && !esit(i, k, d[j + 1]) && yeni(k) < yeni(d[j + 1])) return false
    }
    return true
  }
  const maliyet = (i: number, a: number, c: number) => {
    const na = i * K + a
    const nc = i * K + c
    return deger(na, x[na] - 1) - deger(na, x[na]) + deger(nc, x[nc] + 1) - deger(nc, x[nc])
  }
  const tasi = (i: number, a: number, c: number) => {
    x[i * K + a]--
    x[i * K + c]++
  }

  // Kalan farkı kapat: tek hamle, olmazsa iki hamleli zincir (ikinci hamle birinci uygulanmışken değerlendirilir)
  for (let adim = 0; adim < 200; adim++) {
    const fazla: number[] = []
    const eksik: number[] = []
    for (let k = 0; k < K; k++) {
      if (sut[k] > hedef[k]) fazla.push(k)
      else if (sut[k] < hedef[k]) eksik.push(k)
    }
    if (!fazla.length) break
    let en: number[] | null = null
    let enM = Infinity
    for (const a of fazla)
      for (const c of eksik)
        for (let i = 0; i < I; i++)
          if (olur(i, a, c) && maliyet(i, a, c) < enM) {
            enM = maliyet(i, a, c)
            en = [i, a, c, -1, -1]
          }
    if (!en)
      for (const a of fazla)
        for (let b = 0; b < K; b++)
          for (let i = 0; i < I; i++) {
            if (b === a || !olur(i, a, b)) continue
            const v1 = maliyet(i, a, b)
            tasi(i, a, b)
            for (const c of eksik)
              for (let j = 0; j < I; j++)
                if (c !== b && olur(j, b, c) && v1 + maliyet(j, b, c) < enM) {
                  enM = v1 + maliyet(j, b, c)
                  en = [i, a, b, j, c]
                }
            tasi(i, b, a)
          }
    if (!en) break
    tasi(en[0], en[1], en[2])
    sut[en[1]]--
    sut[en[2]]++
    if (en[3] >= 0) {
      tasi(en[3], en[2], en[4])
      sut[en[2]]--
      sut[en[4]]++
    }
  }

  // Takaslar: a → c bir bölgede, c → a başka bölgede; sütunlar ve sıra korunur, maliyet düşerse uygula
  for (let tur = 0; tur < 2000; tur++) {
    let en: number[] | null = null
    let enM = -1e-9
    for (let i = 0; i < I; i++)
      for (const a of dizi[i])
        for (const c of dizi[i]) {
          if (!olur(i, a, c)) continue
          const v1 = maliyet(i, a, c)
          tasi(i, a, c)
          for (let j = 0; j < I; j++)
            if (j !== i && olur(j, c, a) && v1 + maliyet(j, c, a) < enM) {
              enM = v1 + maliyet(j, c, a)
              en = [i, j, a, c]
            }
          tasi(i, c, a)
        }
    if (!en) break
    tasi(en[0], en[2], en[3])
    tasi(en[1], en[3], en[2])
  }
  let tamam = true
  for (let k = 0; k < K; k++) if (sut[k] !== hedef[k]) tamam = false
  return { x, tamam }
}

/** Kısıtsız matris: satır toplamı = kontenjan, sütun toplamı = hedef, Σ (x − m)² en küçük; m_ik = 0 hücre boş */
function serbestMatris(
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
