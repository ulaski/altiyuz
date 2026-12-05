/**
 * D'Hondt yöntemiyle sandalye dağıtımı.
 *
 * Eşitlik durumunda daha yüksek toplam oya sahip parti, o da eşitse
 * dizideki ilk parti önceliklidir. (YSK'da eşitlikte kura çekilir;
 * simülasyonda deterministik kalmak için bu kural kullanılıyor.)
 *
 * @param votes Her partinin oyu (yüzde veya ham sayı olabilir)
 * @param seats Dağıtılacak sandalye sayısı
 * @returns votes ile aynı sırada sandalye sayıları
 */
export function dhondt(votes: ArrayLike<number>, seats: number): number[] {
  const n = votes.length
  const result = new Array<number>(n).fill(0)
  for (let s = 0; s < seats; s++) {
    let best = -1
    let bestQuotient = 0
    for (let i = 0; i < n; i++) {
      const v = votes[i]
      if (v <= 0) continue
      const q = v / (result[i] + 1)
      if (q > bestQuotient || (q === bestQuotient && best >= 0 && v > votes[best])) {
        bestQuotient = q
        best = i
      }
    }
    if (best < 0) break
    result[best]++
  }
  return result
}
