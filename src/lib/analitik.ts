/**
 * Ziyaretçi davranışı olayları (Umami, analitik.geribesleme.com).
 *
 * Betik yalnız üretim derlemesinde yüklenir (vite.config.ts, analitik); geliştirmede ve testte bu işlevler hiçbir şey
 * yapmaz. Yalnız hangi etkileşimin olduğu gönderilir; simülasyonun içeriği (oy oranları, ittifaklar) gönderilmez.
 * Olayların listesi ve anlamı: README, "Yayın".
 */
type Veri = Record<string, string | number | boolean>

declare global {
  interface Window {
    umami?: { track(ad: string, veri?: Veri): void }
  }
}

const bekleyen: [string, Veri | undefined][] = []
let bekleme: ReturnType<typeof setInterval> | undefined

/** Olayı gönderir. Betik henüz yüklenmediyse (sayfa açılışı) en çok 10 sn bekletir. */
export function olay(ad: string, veri?: Veri): void {
  if (typeof window === 'undefined') return
  if (window.umami) {
    window.umami.track(ad, veri)
    return
  }
  if (!import.meta.env.PROD) return
  bekleyen.push([ad, veri])
  if (bekleme) return
  let n = 0
  bekleme = setInterval(() => {
    const u = window.umami
    if (u) for (const [a, v] of bekleyen.splice(0)) u.track(a, v)
    if (u || ++n >= 40) {
      clearInterval(bekleme)
      bekleme = undefined
      bekleyen.length = 0
    }
  }, 250)
}

const gonderilen = new Set<string>()

/** Aynı anahtarlı olayı sayfa açık kaldıkça bir kez gönderir (sürgü gibi sürekli etkileşimler için) */
export function birKez(anahtar: string, ad: string, veri?: Veri): void {
  if (gonderilen.has(anahtar)) return
  gonderilen.add(anahtar)
  olay(ad, veri)
}

/**
 * <details> kullanıcı tarafından ilk açıldığında bir kez olay gönderir; <summary onclick={acilinca(...)}> olarak
 * bağlanır. toggle olayı kullanılmaz: açık başlayan bir <details> da toggle üretir ve sahte sayım olurdu.
 */
export function acilinca(ad: string, veri?: Veri) {
  const anahtar = `${ad}:${JSON.stringify(veri ?? {})}`
  return (e: Event) => {
    const d = (e.currentTarget as HTMLElement).parentElement
    // Tıklama anında henüz kapalıysa bu tıklama açıyor
    if (d instanceof HTMLDetailsElement && !d.open) birKez(anahtar, ad, veri)
  }
}
