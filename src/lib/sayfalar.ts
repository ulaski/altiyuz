/**
 * Arama motorları için derlemede üretilen düz HTML sayfaların adresleri (pipeline/scripts/sayfalar.mjs). Uygulama
 * da bu sayfalara aynı adreslerle bağlanır.
 */

export const ANKETLER_YOLU = '/anketler'
export const BOLGELER_YOLU = '/bolgeler'

/** istanbul3 → /bolge/istanbul-3, adana → /bolge/adana */
export function bolgeYolu(id: string): string {
  return `/bolge/${id.replace(/(\d+)$/, '-$1')}`
}

/** Aramada kullanılan ad: "İstanbul 3. Bölge"; tek bölgeli ilde il adı */
export function bolgeUzunAd(b: { id: string; ilAd: string; ad: string }): string {
  const m = b.id.match(/(\d+)$/)
  return m ? `${b.ilAd} ${m[1]}. Bölge` : b.ad
}
