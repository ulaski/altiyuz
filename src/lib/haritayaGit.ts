/**
 * Telefonda (tek sütun) haritanın altındaki bir listeden (kıl payı, benzer bölgeler) bölge seçilince seçim yukarıdaki
 * haritada açılır ve görünmez kalırdı; haritaya kaydırır. Geniş ekranda harita zaten hep görünür.
 */
export function haritayaGit() {
  if (matchMedia('(min-width: 1024px)').matches) return
  const harita = document.querySelector('[data-harita-alani]')
  if (!harita) return
  const az = matchMedia('(prefers-reduced-motion: reduce)').matches
  harita.scrollIntoView({ behavior: az ? 'auto' : 'smooth', block: 'start' })
}
