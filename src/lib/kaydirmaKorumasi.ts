/**
 * Dokunmatik sürgü koruması (Svelte eylemi: <input type="range" use:kaydirmaKorumasi>).
 *
 * Chromium'da parmak sürgünün rayına değdiği anda değer o noktaya atlar. Parmak sayfayı kaydırmak için yukarı-aşağı
 * giderse tarayıcı hareketi kaydırmaya çevirir ve pointercancel gönderir; ama değer çoktan değişmiştir. Kullanıcı
 * formu kaydırırken farkında olmadan oy oranını bozmasın diye o durumda değer dokunuştan önceki haline döner.
 * Bilerek dokunup bırakmak (pointerup) ve yatay sürüklemek değeri değiştirmeye devam eder.
 */
export function kaydirmaKorumasi(el: HTMLInputElement) {
  let onceki: string | null = null

  const bas = (e: PointerEvent) => {
    onceki = e.pointerType === 'mouse' ? null : el.value
  }
  const iptal = () => {
    const eski = onceki
    onceki = null
    if (eski === null || el.value === eski) return
    el.value = eski
    // Bileşenin oninput işleyicisi durumu eski değere döndürsün
    el.dispatchEvent(new Event('input', { bubbles: true }))
  }
  const bitti = () => {
    onceki = null
  }

  el.addEventListener('pointerdown', bas)
  el.addEventListener('pointercancel', iptal)
  el.addEventListener('pointerup', bitti)
  return {
    destroy() {
      el.removeEventListener('pointerdown', bas)
      el.removeEventListener('pointercancel', iptal)
      el.removeEventListener('pointerup', bitti)
    },
  }
}
