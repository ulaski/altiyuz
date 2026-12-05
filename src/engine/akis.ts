/**
 * Genelleştirilmiş geçiş (akış) modeli — Electoral Calculus "Transition Model".
 * Ayrıntı ve geri test: docs/arastirma/oy-modeli-raporu.md §7.3
 *
 * Ulusal hedefe ulaşmak için oy kaybeden partilerin kaybı, kazanan partilere
 * kazançları oranında akar (F_jk). Her bölgede akış, kaybeden partinin o bölgedeki
 * payıyla orantılıdır; θ > 0 ise kazanan partinin güçlü olduğu bölgelere yönelir.
 *
 * Özellikler: ulusal yurt içi toplam hedefle tam tutar, hiçbir pay negatif olmaz,
 * satır toplamları korunur. θ = 0 iken kapalı formdur.
 */

const KAPPA = 0.02
const KIRPMA = 0.98

/**
 * @param p (R × K) pay matrisi. İlk I satır yurt içi bölgeler; kalan satırlar
 *   (yurt dışı gibi) aynı akışla dönüştürülür ama ulusal kısıta katılmaz.
 * @param w İlk I satırın ağırlıkları (yurt içi geçerli oy)
 * @param T Yurt içi ulusal hedef paylar (toplamı 1)
 * @param theta Parti başına yakınlık üssü
 * @returns Yeni (R × K) pay matrisi
 */
export function akis(
  p: Float64Array,
  R: number,
  K: number,
  w: Float64Array,
  T: Float64Array,
  theta: Float64Array,
): Float64Array {
  const I = w.length
  let W = 0
  for (let i = 0; i < I; i++) W += w[i]

  const B = new Float64Array(K)
  for (let i = 0; i < I; i++) for (let k = 0; k < K; k++) B[k] += (w[i] * p[i * K + k]) / W

  // Kazanan / kaybeden ve ulusal akış matrisi F_jk = (B_j − T_j) · g_k / Γ
  const kazanan: number[] = []
  const kaybeden: number[] = []
  let Gamma = 0
  for (let k = 0; k < K; k++) {
    const g = T[k] - B[k]
    if (g > 1e-12) {
      kazanan.push(k)
      Gamma += g
    } else if (g < -1e-12) kaybeden.push(k)
  }
  const out = p.slice()
  if (Gamma <= 1e-12) return out

  const F = new Float64Array(K * K)
  for (const j of kaybeden) for (const k of kazanan) F[j * K + k] = ((B[j] - T[j]) * (T[k] - B[k])) / Gamma

  // Yakınlık a_rk ve normalizasyon D_jk = Σᵢ wᵢ p_ij a_ik / W
  const thetaVar = kazanan.some((k) => theta[k] !== 0)
  let a: Float64Array | null = null
  const D = new Float64Array(K * K)
  if (thetaVar) {
    a = new Float64Array(R * K)
    for (let r = 0; r < R; r++) {
      for (const k of kazanan) {
        a[r * K + k] = theta[k] === 0 ? 1 : Math.pow((p[r * K + k] + KAPPA) / (B[k] + KAPPA), theta[k])
      }
    }
    for (let i = 0; i < I; i++) {
      for (const j of kaybeden) {
        const pij = (w[i] * p[i * K + j]) / W
        for (const k of kazanan) D[j * K + k] += pij * a[i * K + k]
      }
    }
  } else {
    for (const j of kaybeden) for (const k of kazanan) D[j * K + k] = B[j]
  }

  let kirpildi = false
  for (let r = 0; r < R; r++) {
    for (const j of kaybeden) {
      const pj = p[r * K + j]
      if (pj <= 0) continue
      let cikis = 0
      for (const k of kazanan) {
        const d = D[j * K + k]
        if (d > 0) cikis += (F[j * K + k] * pj * (a ? a[r * K + k] : 1)) / d
      }
      let olcek = 1
      if (cikis > KIRPMA * pj) {
        olcek = (KIRPMA * pj) / cikis
        if (r < I) kirpildi = true
      }
      for (const k of kazanan) {
        const d = D[j * K + k]
        if (d <= 0) continue
        const f = ((F[j * K + k] * pj * (a ? a[r * K + k] : 1)) / d) * olcek
        out[r * K + k] += f
        out[r * K + j] -= f
      }
    }
  }

  // Kırpma olduysa ulusal toplamlar biraz kayar: çarpımsal yeniden merkezleme
  if (kirpildi) yenidenMerkezle(out, R, K, w, T, 5)
  return out
}

/**
 * Pay matrisini ulusal yurt içi toplamları T olacak şekilde çarpımsal olarak ayarlar
 * (IPF benzeri: sütun ölçekle, satırı normalize et). Monte Carlo'da coğrafi şoktan sonra da kullanılır.
 */
export function yenidenMerkezle(
  p: Float64Array,
  R: number,
  K: number,
  w: Float64Array,
  T: Float64Array,
  tur: number,
): void {
  const I = w.length
  let W = 0
  for (let i = 0; i < I; i++) W += w[i]
  const N = new Float64Array(K)
  for (let t = 0; t < tur; t++) {
    N.fill(0)
    for (let i = 0; i < I; i++) for (let k = 0; k < K; k++) N[k] += (w[i] * p[i * K + k]) / W
    for (let r = 0; r < R; r++) {
      let s = 0
      for (let k = 0; k < K; k++) {
        const v = N[k] > 0 ? (p[r * K + k] * T[k]) / N[k] : 0
        p[r * K + k] = v
        s += v
      }
      if (s > 0) for (let k = 0; k < K; k++) p[r * K + k] /= s
    }
  }
}
