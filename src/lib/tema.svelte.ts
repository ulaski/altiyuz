/**
 * Açık / koyu tema. Varsayılan sistem tercihidir; kullanıcı seçerse localStorage'da saklanır.
 * <html data-tema="acik|koyu"> özniteliği CSS değişkenlerini değiştirir.
 */
type Secim = 'acik' | 'koyu' | null

class Tema {
  private secim = $state<Secim>(null)
  private sistemKoyu = $state(false)

  koyu = $derived(this.secim ? this.secim === 'koyu' : this.sistemKoyu)
  /** Harita renk karışımlarında kullanılan zemin rengi (app.css --zemin ile aynı) */
  zemin = $derived(this.koyu ? '#121417' : '#f5f5f2')

  baslat() {
    const mq = matchMedia('(prefers-color-scheme: dark)')
    this.sistemKoyu = mq.matches
    mq.addEventListener('change', (e) => (this.sistemKoyu = e.matches))
    try {
      const k = localStorage.getItem('altiyuz-tema')
      if (k === 'acik' || k === 'koyu') this.secim = k
    } catch {
      /* depolama kapalı */
    }
    $effect.root(() => {
      $effect(() => {
        const kok = document.documentElement
        kok.dataset.tema = this.koyu ? 'koyu' : 'acik'
        document.querySelector('meta[name="theme-color"]')?.setAttribute('content', this.zemin)
      })
    })
  }

  degistir() {
    this.secim = this.koyu ? 'acik' : 'koyu'
    try {
      localStorage.setItem('altiyuz-tema', this.secim)
    } catch {
      /* depolama kapalı */
    }
  }
}

export const tema = new Tema()
