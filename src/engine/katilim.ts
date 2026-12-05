/**
 * Katılım ve oy ağırlıkları: bölge oyu = kayıtlı seçmen × katılım × geçerli oy oranı.
 *
 * Bölge katılımı 2023 değerinden ortak bir log-odds kaymasıyla (δ) taşınır: bölgeler arası fark korunur,
 * oranlar %0–100 içinde kalır. 2018–2023 bölge katılımlarının korelasyonu 0,90; bkz.
 * docs/arastirma/secmen-verisi-raporu.md §4. Yurt dışı katılımı 2023 düzeyinde sabit tutulur.
 */
import { expit, logit } from './rastgele'
import type { Taban23 } from './taban'

export interface OyAgirliklari {
  /** Bölge başına beklenen yurt içi geçerli oy */
  w: Float64Array
  /** Yurt dışı + gümrük beklenen geçerli oy */
  A: number
  /** Bölge katılımı (oran) */
  katilim: Float64Array
  /** Yurt içi ulusal katılım (oran, seçmen ağırlıklı) */
  ulusalKatilim: number
}

/** 2023 bölge katılımları hesaplanan seçimin seçmeniyle ağırlıklandığında ulusal katılım (oran) */
export function varsayilanKatilim(t: Taban23): number {
  let s = 0
  let n = 0
  for (let i = 0; i < t.I; i++) {
    s += t.secmen[i] * t.katilim23[i]
    n += t.secmen[i]
  }
  return s / n
}

/** Ulusal katılım hedefini (oran) veren ortak log-odds kayması δ */
export function katilimKaymasi(t: Taban23, hedef: number): number {
  const h = Math.min(Math.max(hedef, 0.2), 0.995)
  let n = 0
  for (let i = 0; i < t.I; i++) n += t.secmen[i]
  const ulusal = (d: number) => {
    let s = 0
    for (let i = 0; i < t.I; i++) s += t.secmen[i] * expit(logit(t.katilim23[i]) + d)
    return s / n
  }
  let alt = -6
  let ust = 6
  for (let k = 0; k < 60; k++) {
    const orta = (alt + ust) / 2
    if (ulusal(orta) < h) alt = orta
    else ust = orta
  }
  return (alt + ust) / 2
}

/**
 * @param delta Ortak log-odds kayması (katilimKaymasi)
 * @param bolgeSapma İsteğe bağlı bölge başına ek log-odds sapması (Monte Carlo)
 */
export function oyAgirliklari(t: Taban23, delta = 0, bolgeSapma?: Float64Array): OyAgirliklari {
  const w = new Float64Array(t.I)
  const katilim = new Float64Array(t.I)
  let s = 0
  let n = 0
  for (let i = 0; i < t.I; i++) {
    const e = delta + (bolgeSapma ? bolgeSapma[i] : 0)
    const k = e === 0 ? t.katilim23[i] : expit(logit(t.katilim23[i]) + e)
    katilim[i] = k
    w[i] = t.secmen[i] * k * t.gecerliOran[i]
    s += t.secmen[i] * k
    n += t.secmen[i]
  }
  return { w, A: t.ydSecmen * t.ydKatilim23 * t.ydGecerliOran, katilim, ulusalKatilim: s / n }
}
