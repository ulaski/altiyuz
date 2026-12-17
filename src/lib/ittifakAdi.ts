/**
 * Üyelerinden adlandırılan ittifaklar (`adPartilerden`): simülasyonda bir parti çıkınca ya da katılınca ad
 * yeniden kurulur. Runes kullanmaz; durum ve link çözümü bunu çağırır.
 */
import type { IttifakTanimi } from '../engine/tipler'
import { ITTIFAK_SONEKI, varsayimlar } from '../engine/varsayimlar'
import { partiHaritasi } from './partiler'

/** Partinin ittifak adlarındaki karşılığı ("A Parti" → "Anahtar"), varsayımlardaki adlardan çıkarılır */
const adParcasi: Record<string, string> = {}
/** İttifakın varsayımlardaki adı: bütün üyeleri çıkınca seçicide bununla görünür */
const ozgunAd: Record<string, string> = {}
for (const sn of varsayimlar.senaryolar)
  for (const i of sn.ittifaklar) {
    if (!i.adPartilerden) continue
    ozgunAd[i.id] ??= i.ad
    i.ad
      .slice(0, -ITTIFAK_SONEKI.length)
      .split('–')
      .forEach((parca, j) => (adParcasi[i.partiler[j]] ??= parca))
  }

/** Üyelerden ittifak adı: "İYİ–Zafer İttifakı". Adı varsayımlarda geçmeyen parti kısa adıyla yazılır. */
export function uyelerdenAd(uyeler: string[]): string {
  return uyeler.map((p) => adParcasi[p] ?? partiHaritasi[p]?.kisa ?? p).join('–') + ITTIFAK_SONEKI
}

/** `adPartilerden` ittifakların adını güncel üyelere göre yeniden kurar (yerinde) */
export function ittifakAdlariniGuncelle(ittifaklar: IttifakTanimi[]): void {
  for (const i of ittifaklar) {
    if (!i.adPartilerden) continue
    i.ad = i.partiler.length ? uyelerdenAd(i.partiler) : (ozgunAd[i.id] ?? i.ad)
  }
}
