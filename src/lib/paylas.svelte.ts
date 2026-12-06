/**
 * Paylaşım: üst çubuktaki ve telefonda alt şeritteki "Paylaş" düğmeleri aynı işi yapar. Dokunmatik cihazda sistemin
 * paylaşım menüsü, yoksa panoya kopyalama; ikisi de olmazsa link elle kopyalansın diye gösterilir. Sonuç kısa bir
 * bildirimle söylenir (Ust.svelte gösterir).
 */
import { olay } from './analitik'
import { durum } from './durum.svelte'
import { t } from './i18n.svelte'

export const bildirim = $state({ metin: '' })
let zaman: ReturnType<typeof setTimeout> | undefined

function goster(metin: string) {
  bildirim.metin = metin
  clearTimeout(zaman)
  zaman = setTimeout(() => (bildirim.metin = ''), 2200)
}

/** Clipboard API yoksa ya da reddederse (güvenli olmayan bağlam, izin) eski yöntemle kopyala */
function yedekKopyala(metin: string): boolean {
  const alan = document.createElement('textarea')
  alan.value = metin
  alan.setAttribute('readonly', '')
  alan.style.position = 'fixed'
  alan.style.opacity = '0'
  document.body.appendChild(alan)
  alan.select()
  let tamam = false
  try {
    tamam = document.execCommand('copy')
  } catch {
    tamam = false
  }
  alan.remove()
  return tamam
}

/** `yer`: düğmenin yeri (analitik için) */
export async function paylas(yer: 'ust' | 'alt' = 'ust') {
  const url = durum.mod === 'simulasyon' ? durum.paylasimLinki() : durum.projeksiyonLinki()
  const say = (yontem: 'menu' | 'iptal' | 'kopya' | 'elle') => olay('paylas', { mod: durum.mod, yontem, yer })
  if (navigator.share && matchMedia('(pointer: coarse)').matches) {
    try {
      await navigator.share({ title: t('urun.baslik'), url })
      say('menu')
      return
    } catch (e) {
      // Kullanıcı paylaşım menüsünü kapattıysa bir şey yapma; başka hatada kopyalamaya geç
      if (e instanceof DOMException && e.name === 'AbortError') return say('iptal')
    }
  }
  try {
    await navigator.clipboard.writeText(url)
    goster(t('paylas.kopyalandi'))
    say('kopya')
  } catch {
    if (yedekKopyala(url)) {
      goster(t('paylas.kopyalandi'))
      say('kopya')
    } else {
      window.prompt(t('paylas.elle'), url)
      say('elle')
    }
  }
}
