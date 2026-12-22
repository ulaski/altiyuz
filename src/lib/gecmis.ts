/**
 * Model sürümleri ve tahminin geçmişi.
 *
 * - Sürümler `data/surumler/surumler.json`'da elle yazılır (ne değişti, neden). Etkisi yazılmaz, kayıtlardan hesaplanır.
 * - Günlük kayıtlar `public/data/gecmis.json`'da: her anket ortalaması tarihi ve model sürümü için bir özet.
 *   Kayıtlar yalnızca eklenir; aynı (anket tarihi, sürüm) yeniden hesaplanırsa yerine yazılır, geçmiş kayıt değişmez.
 * - Kaydı `pipeline/scripts/gecmis.mjs` üretir; uygulama yalnızca okur. Olasılık yüzdesi saklanmaz.
 *
 * Runes ve Node API'si kullanmaz: hem uygulamada hem betikte hem testte çalışır.
 */
import ham from '../../data/surumler/surumler.json'
import type { MCSonucu } from '../engine/montecarlo'
import { blokOzeti, partiOzetleri } from '../engine/ozet'
import type { IttifakTanimi } from '../engine/tipler'
import { partiHaritasi } from './partiler'

export interface SurumMetni {
  baslik: string
  ne: string[]
  neden: string
}

export interface Surum extends SurumMetni {
  /** v1, v2, ara sürüm v1.1 */
  id: string
  /** Yayım tarihi (YYYY-AA-GG) */
  tarih: string
  en: SurumMetni
}

export interface GecmisBlok {
  id: string
  ad: string
  partiler: string[]
  /** Temsilî turdaki sandalye: o gün şeritte ve mecliste gösterilen sayı */
  s: number
  ortanca: number
  /** %90 olası aralık */
  alt: number
  ust: number
}

export interface GecmisParti {
  id: string
  s: number
  ortanca: number
  alt: number
  ust: number
}

export interface GecmisSenaryo {
  /** Temsilî tura göre büyükten küçüğe; sandalyesiz ittifaksız partiler yok */
  bloklar: GecmisBlok[]
  partiler: GecmisParti[]
}

export interface GecmisKaydi {
  /** Anket ortalamasının tarihi: zaman çizelgesinin ekseni */
  anketTarihi: string
  surum: string
  /** Kaydın hesaplandığı gün (bilgi için; karşılaştırmada kullanılmaz) */
  hesapTarihi: string
  /** Girdi: ulusal anket ortalaması, yüzde */
  girdi: Record<string, number>
  senaryolar: Record<string, GecmisSenaryo>
}

export interface GecmisDosyasi {
  $aciklama?: string
  kayitlar: GecmisKaydi[]
}

const TARIH = /^\d{4}-\d{2}-\d{2}$/
const SURUM_KIMLIK = /^v\d+(\.\d+)?$/

export function surumleriDogrula(liste: Surum[]): string[] {
  const hata: string[] = []
  if (!liste.length) hata.push('en az bir sürüm olmalı')
  const gorulen = new Set<string>()
  liste.forEach((s, i) => {
    if (!SURUM_KIMLIK.test(s.id)) hata.push(`${s.id}: kimlik v1, v2, v1.1 biçiminde olmalı`)
    if (gorulen.has(s.id)) hata.push(`${s.id}: tekrar eden kimlik`)
    gorulen.add(s.id)
    if (!TARIH.test(s.tarih)) hata.push(`${s.id}: tarih YYYY-AA-GG olmalı`)
    if (i > 0 && s.tarih < liste[i - 1].tarih) hata.push(`${s.id}: tarih bir öncekinden eski`)
    for (const m of [s, s.en]) {
      if (!m?.baslik?.trim() || !m.neden?.trim() || !m.ne?.length || m.ne.some((x) => !x.trim()))
        hata.push(`${s.id}: başlık, ne ve neden (TR ve EN) dolu olmalı`)
    }
  })
  return hata
}

export const SURUMLER: Surum[] = (ham as { surumler: Surum[] }).surumler
{
  const h = surumleriDogrula(SURUMLER)
  if (h.length) throw new Error(`surumler.json geçersiz: ${h.join('; ')}`)
}
/** Şu anki model sürümü: listenin sonuncusu */
export const GUNCEL_SURUM: Surum = SURUMLER[SURUMLER.length - 1]

const sirasi = (surumler: Surum[], id: string) => surumler.findIndex((s) => s.id === id)

/** Bir senaryonun Monte Carlo sonucundan kayıt özeti (uygulamadaki şerit ve tablolarla aynı sayılar) */
export function senaryoOzeti(mc: MCSonucu, ittifaklar: IttifakTanimi[]): GecmisSenaryo {
  const K = mc.partiler.length
  // Gösterilen sayı: uzlaşı meclisi (v2'den önce temsilî tur)
  const goster = (id: string) => mc.uzlasiSandalye[mc.partiler.indexOf(id)] ?? 0
  const po = partiOzetleri(mc)
  const dolu = ittifaklar.filter((i) => i.partiler.length > 0)
  const ittifakli = new Set(dolu.flatMap((i) => i.partiler))
  const blok = (id: string, ad: string, partiler: string[]): GecmisBlok => {
    const d = blokOzeti(mc, partiler).sandalye
    return {
      id,
      ad,
      partiler: [...partiler],
      s: partiler.reduce((a, p) => a + goster(p), 0),
      ortanca: Math.round(d.medyan),
      alt: Math.round(d.alt),
      ust: Math.round(d.ust),
    }
  }
  const bloklar = [
    ...dolu.map((i) => blok(i.id, i.ad, i.partiler)),
    ...po.filter((p) => !ittifakli.has(p.id)).map((p) => blok(p.id, partiHaritasi[p.id]?.kisa ?? p.id, [p.id])),
  ]
    .filter((b) => b.s > 0 || b.ust > 0)
    .sort((a, b) => b.s - a.s || b.ortanca - a.ortanca)
  const partiler = po.map((p) => ({
    id: p.id,
    s: goster(p.id),
    ortanca: Math.round(p.sandalye.medyan),
    alt: Math.round(p.sandalye.alt),
    ust: Math.round(p.sandalye.ust),
  }))
  return { bloklar, partiler }
}

/** Yeni kaydı ekler; aynı (anket tarihi, sürüm) varsa yerine koyar. Sıra: anket tarihi, sonra sürüm sırası. */
export function kayitEkle(kayitlar: GecmisKaydi[], yeni: GecmisKaydi, surumler: Surum[] = SURUMLER): GecmisKaydi[] {
  const surumSirasi = (id: string) => sirasi(surumler, id)
  const kalan = kayitlar.filter((k) => !(k.anketTarihi === yeni.anketTarihi && k.surum === yeni.surum))
  return [...kalan, yeni].sort((a, b) =>
    a.anketTarihi === b.anketTarihi ? surumSirasi(a.surum) - surumSirasi(b.surum) : a.anketTarihi < b.anketTarihi ? -1 : 1,
  )
}

/** Karşılaştırma için kayıt (hesap tarihi hariç) */
export function karsilastirmaIcin(k: GecmisKaydi): Omit<GecmisKaydi, 'hesapTarihi'> {
  const { hesapTarihi: _, ...geri } = k
  return geri
}

export function gecmisiDogrula(d: GecmisDosyasi, surumler: Surum[] = SURUMLER): string[] {
  const hata: string[] = []
  const kimlikler = new Set(surumler.map((s) => s.id))
  const surumSirasi = (id: string) => sirasi(surumler, id)
  d.kayitlar.forEach((k, i) => {
    const ad = `${k.anketTarihi}/${k.surum}`
    if (!TARIH.test(k.anketTarihi) || !TARIH.test(k.hesapTarihi)) hata.push(`${ad}: tarih biçimi`)
    if (!kimlikler.has(k.surum)) hata.push(`${ad}: sürüm surumler.json'da yok`)
    const onceki = d.kayitlar[i - 1]
    if (onceki && (onceki.anketTarihi > k.anketTarihi || (onceki.anketTarihi === k.anketTarihi && surumSirasi(onceki.surum) >= surumSirasi(k.surum))))
      hata.push(`${ad}: sıra bozuk ya da tekrar`)
    if (!Object.keys(k.senaryolar).length) hata.push(`${ad}: senaryo yok`)
    for (const [id, s] of Object.entries(k.senaryolar)) {
      const toplam = s.partiler.reduce((a, p) => a + p.s, 0)
      if (toplam !== 600) hata.push(`${ad}/${id}: gösterilen sandalye toplamı ${toplam}, 600 olmalı`)
    }
  })
  return hata
}

export interface SurumEtkisi {
  surum: string
  onceki: GecmisKaydi
  sonraki: GecmisKaydi
  /** İki kayıt aynı anket ortalamasıyla mı hesaplandı (yalnızca model farkı) */
  ayniAnket: boolean
}

/**
 * Bir sürümün etkisi: sürümün ilk kaydı ile önceki sürümün aynı ya da daha eski anket tarihli son kaydı.
 * İlk sürümde ya da önceki sürümün kaydı yoksa null.
 */
export function surumEtkisi(kayitlar: GecmisKaydi[], surumId: string, surumler: Surum[] = SURUMLER): SurumEtkisi | null {
  const surumSirasi = (id: string) => sirasi(surumler, id)
  const sira = surumSirasi(surumId)
  if (sira <= 0) return null
  const sonraki = kayitlar.find((k) => k.surum === surumId)
  if (!sonraki) return null
  const onceki = kayitlar.filter((k) => surumSirasi(k.surum) < sira && k.anketTarihi <= sonraki.anketTarihi).at(-1)
  if (!onceki) return null
  return { surum: surumId, onceki, sonraki, ayniAnket: onceki.anketTarihi === sonraki.anketTarihi }
}

/** v3'ten önce iki ittifak senaryosu vardı; o sürümlerin etkisi SURUMLER.md'de bu adlarla yazılır */
export const ESKI_SENARYO_ADLARI: Record<string, string> = { a: 'A (YENİ ve İYİ ayrı)', b: 'B (YENİ ve İYİ birlikte)' }

export interface BlokFarki {
  id: string
  ad: string
  /** null: blok önceki sürümde yoktu (ittifak varsayımı değişti) */
  once: number | null
  sonra: number
}

/**
 * Etkinin blok farkları: senaryo başına, değişen bloklar (önce → sonra). İttifaklar değiştiyse yeni kurulan
 * blokta `once` null'dur; üyeleri başka bloklara dağılan eski bloklar listelenmez.
 */
export function blokFarklari(e: SurumEtkisi, senaryoId: string): BlokFarki[] {
  const a = e.onceki.senaryolar[senaryoId]?.bloklar ?? []
  const b = e.sonraki.senaryolar[senaryoId]?.bloklar ?? []
  // Sandalyesi ve aralığı 0 olan blok kayda girmez; ittifaklar aynı kaldıysa eksik blok 0 sayılır
  const yeniUyeler = new Set(b.flatMap((x) => x.partiler))
  const eskiUyeler = new Set(a.flatMap((x) => x.partiler))
  const kuruldu = (x: (typeof a)[number]) => x.partiler.some((p) => eskiUyeler.has(p))
  const dagildi = (x: (typeof a)[number]) => x.partiler.some((p) => yeniUyeler.has(p))
  const ids = [...new Set([...b.map((x) => x.id), ...a.filter((x) => b.some((y) => y.id === x.id) || !dagildi(x)).map((x) => x.id)])]
  return ids
    .map((id) => {
      const x = a.find((q) => q.id === id)
      const y = b.find((q) => q.id === id)
      return { id, ad: (y ?? x)!.ad, once: x ? x.s : kuruldu(y!) ? null : 0, sonra: y?.s ?? 0 }
    })
    .filter((f) => f.once !== f.sonra)
}

/** SURUMLER.md içeriği (tek kaynak surumler.json + kayıtlardan hesaplanan etki) */
export function surumlerMd(surumler: Surum[], kayitlar: GecmisKaydi[], senaryoAdlari: Record<string, string>): string {
  const s: string[] = ['# Model sürümleri', '']
  s.push('<!-- Bu dosya data/surumler/surumler.json ve public/data/gecmis.json dosyalarından `npm run gecmis:kaydet` ile üretilir. Elle düzenlemeyin. -->', '')
  s.push(
    'Modelin her sürümü: ne değişti, neden ve sonuca etkisi. Etki, aynı anket ortalamasıyla önceki sürümün ve yeni sürümün gösterilen sandalyeleri karşılaştırılarak hesaplanır (v2 ve sonrasında uzlaşı meclisi, v1 içinde temsilî simülasyon). Varsayım değişikliklerinin ayrıntısı: [DEGISIKLIKLER.md](../varsayimlar/DEGISIKLIKLER.md).',
    '',
  )
  for (const sr of [...surumler].reverse()) {
    s.push(`## ${sr.id}: ${sr.baslik} (${sr.tarih})`, '')
    for (const x of sr.ne) s.push(`- ${x}`)
    s.push('', `**Neden:** ${sr.neden}`, '')
    const e = surumEtkisi(kayitlar, sr.id, surumler)
    if (!e) {
      s.push(sirasi(surumler, sr.id) === 0 ? '**Etki:** İlk sürüm.' : '**Etki:** Henüz kayıt yok.', '')
      continue
    }
    s.push(`**Etki** (${e.ayniAnket ? `${e.sonraki.anketTarihi} anket ortalamasıyla` : `${e.onceki.anketTarihi} ve ${e.sonraki.anketTarihi} anket ortalamaları arasında; anket değişimi de içinde`}):`, '')
    const idler = Object.keys(e.sonraki.senaryolar)
    for (const id of idler) {
      const f = blokFarklari(e, id)
      const metin = f.length ? f.map((x) => (x.once === null ? `${x.ad} ${x.sonra} (yeni)` : `${x.ad} ${x.once} → ${x.sonra}`)).join(', ') : 'blok sandalyeleri değişmedi'
      s.push(idler.length === 1 ? `- ${metin}` : `- ${senaryoAdlari[id] ?? id}: ${metin}`)
    }
    s.push('')
  }
  return s.join('\n').replace(/\n+$/, '\n')
}
