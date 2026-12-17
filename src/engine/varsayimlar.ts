import ham from '../../data/varsayimlar/varsayimlar.json'
import type { TabanParti } from '../lib/veri'
import type { IttifakTanimi, PartiTanimi, Varsayimlar } from './tipler'

/** İttifak adlarının soneki; arayüz kısaltırken ve İngilizceye çevirirken bunu değiştirir */
export const ITTIFAK_SONEKI = ' İttifakı'

export const TABAN_PARTILERI: readonly TabanParti[] = [
  'akp', 'chp', 'mhp', 'iyi', 'ysp', 'yrp', 'zafer', 'tip', 'bbp', 'memleket', 'diger',
]

/**
 * Parti ve ittifak tanımlarındaki hataları bulur. Boş dizi = geçerli.
 * Hem varsayımlar dosyası hem kullanıcının simülatörde kurduğu senaryolar için kullanılır.
 */
export function dogrula(partiler: PartiTanimi[], ittifaklar: IttifakTanimi[]): string[] {
  const hatalar: string[] = []
  const ids = new Set<string>()
  const mevcutKolon = new Map<string, string>()
  const bolunmeKaynak = new Set<string>()
  const tabanMi = (k: string) => (TABAN_PARTILERI as readonly string[]).includes(k)

  for (const p of partiler) {
    if (ids.has(p.id)) hatalar.push(`Tekrarlanan parti kimliği: ${p.id}`)
    ids.add(p.id)
    const t = p.taban
    if (t.tur === 'mevcut') {
      if (!tabanMi(t.kolon)) hatalar.push(`${p.id}: bilinmeyen 2023 kolonu ${t.kolon}`)
      const onceki = mevcutKolon.get(t.kolon)
      if (onceki) hatalar.push(`${p.id} ve ${onceki} aynı 2023 kolonunu (${t.kolon}) kullanıyor; bölünme tanımlayın`)
      mevcutKolon.set(t.kolon, p.id)
      if (t.yerel) {
        const { agirlik, enFazla } = t.yerel
        if (!(agirlik >= 0 && agirlik <= 1)) hatalar.push(`${p.id}: yerel eğim ağırlığı 0–1 arasında olmalı`)
        if (enFazla !== undefined && !(enFazla >= 0 && enFazla <= 1)) hatalar.push(`${p.id}: yerel eğim enFazla 0–1 arasında olmalı`)
      }
    } else if (t.tur === 'bolunme') {
      if (!tabanMi(t.kaynak)) hatalar.push(`${p.id}: bilinmeyen bölünme kaynağı ${t.kaynak}`)
      bolunmeKaynak.add(t.kaynak)
    } else if (t.tur === 'yeni') {
      const agirliklar = [...Object.values(t.donorler), ...Object.values(t.yerelDonorler ?? {})].map((v) => v ?? 0)
      const toplam = t.duz + agirliklar.reduce((a, b) => a + b, 0)
      if (!(toplam > 0)) hatalar.push(`${p.id}: yeni parti ağırlıklarının toplamı sıfır`)
      if (t.duz < 0 || agirliklar.some((v) => v < 0)) hatalar.push(`${p.id}: negatif ağırlık`)
      for (const d of Object.keys(t.donorler)) if (!tabanMi(d)) hatalar.push(`${p.id}: bilinmeyen donör ${d}`)
    }
  }
  for (const k of bolunmeKaynak) {
    if (mevcutKolon.has(k)) hatalar.push(`${k} hem 'mevcut' hem 'bolunme' kaynağı olarak kullanılıyor`)
  }
  if (partiler.filter((p) => p.taban.tur === 'kalan').length > 1) hatalar.push(`Birden fazla 'kalan' parti var`)

  const ittifakta = new Map<string, string>()
  for (const itt of ittifaklar) {
    for (const pid of itt.partiler) {
      if (!ids.has(pid)) hatalar.push(`${itt.ad}: bilinmeyen parti ${pid}`)
      const onceki = ittifakta.get(pid)
      if (onceki) hatalar.push(`${pid} hem ${onceki} hem ${itt.id} ittifakında`)
      ittifakta.set(pid, itt.id)
    }
  }
  return hatalar
}

function yukle(): Varsayimlar {
  const v = ham as unknown as Varsayimlar
  v.ekPartiler ??= []
  v.girmedigiBolgeler ??= []
  v.demografi ??= {}
  const hatalar: string[] = []
  if (!v.senaryolar?.length) hatalar.push('En az bir senaryo olmalı')
  const senaryoIds = new Set<string>()
  for (const sn of v.senaryolar ?? []) {
    if (senaryoIds.has(sn.id)) hatalar.push(`Tekrarlanan senaryo kimliği: ${sn.id}`)
    senaryoIds.add(sn.id)
    if (!/^[a-z0-9]+$/.test(sn.id)) hatalar.push(`Senaryo kimliği küçük harf ve rakam olmalı: ${sn.id}`)
    const ek = sn.ekli.map((id) => v.ekPartiler.find((p) => p.id === id))
    sn.ekli.forEach((id, j) => {
      if (!ek[j]) hatalar.push(`senaryo ${sn.id}: bilinmeyen ek parti ${id}`)
    })
    const partiler = [...v.partiler, ...ek.filter((p) => p !== undefined)]
    for (const h of dogrula(partiler, sn.ittifaklar)) hatalar.push(`senaryo ${sn.id}: ${h}`)
    for (const i of sn.ittifaklar) if (!/^[a-z0-9]+$/.test(i.id)) hatalar.push(`senaryo ${sn.id}: ittifak kimliği küçük harf ve rakam olmalı: ${i.id}`)
    for (const i of sn.ittifaklar) {
      if (!i.adPartilerden) continue
      // Ad, üyelerin sırasıyla "A–B–C İttifakı" olmalı: simülasyonda üyeler değişince ad buradan yeniden kurulur
      const parcalar = i.ad.endsWith(ITTIFAK_SONEKI) ? i.ad.slice(0, -ITTIFAK_SONEKI.length).split('–') : []
      if (parcalar.length !== i.partiler.length || parcalar.some((x) => !x.trim()))
        hatalar.push(`senaryo ${sn.id}: ${i.id} adı üyelerinden kurulmalı ("A–B İttifakı", ${i.partiler.length} parça)`)
    }
  }
  hatalar.push(...dogrula([...v.partiler, ...v.ekPartiler], []))
  v.varsayimlarimiz ??= []
  const yaziliIds = new Set<string>()
  for (const y of v.varsayimlarimiz) {
    if (yaziliIds.has(y.id)) hatalar.push(`Tekrarlanan varsayım kimliği: ${y.id}`)
    yaziliIds.add(y.id)
    if (!['ittifak', 'cografya', 'belirsizlik', 'kural'].includes(y.grup)) hatalar.push(`varsayım ${y.id}: bilinmeyen grup ${y.grup}`)
    for (const m of [y.baslik, y.ne, y.neden, y.etki, y.en?.baslik, y.en?.ne, y.en?.neden, y.en?.etki])
      if (!m?.trim()) hatalar.push(`varsayım ${y.id}: boş alan (Türkçe ve İngilizce baslik, ne, neden, etki gerekli)`)
  }
  const tabanMi = (k: string) => (TABAN_PARTILERI as readonly string[]).includes(k)
  for (const k of v.girmedigiBolgeler) {
    for (const x of [k.parti, ...k.benzer, ...k.kaynak]) if (!tabanMi(x)) hatalar.push(`girmedigiBolgeler: bilinmeyen 2023 kolonu ${x}`)
    if (!k.benzer.length || !k.kaynak.length) hatalar.push(`girmedigiBolgeler ${k.parti}: benzer ve kaynak boş olamaz`)
    if (k.kaynak.includes(k.parti) || k.benzer.includes(k.parti)) hatalar.push(`girmedigiBolgeler ${k.parti}: parti kendi kaynağı olamaz`)
    if (!(k.tavan > 0 && k.tavan <= 1)) hatalar.push(`girmedigiBolgeler ${k.parti}: tavan 0–1 arasında olmalı`)
    const a = k.profilAgirligi ?? 0
    if (!(a >= 0 && a <= 1)) hatalar.push(`girmedigiBolgeler ${k.parti}: profilAgirligi 0–1 arasında olmalı`)
    const ya = k.yerelAgirligi ?? 0
    if (!(ya >= 0 && ya <= 1)) hatalar.push(`girmedigiBolgeler ${k.parti}: yerelAgirligi 0–1 arasında olmalı`)
    for (const x of k.tasma ?? []) if (!tabanMi(x) || x === k.parti) hatalar.push(`girmedigiBolgeler ${k.parti}: geçersiz taşma partisi ${x}`)
    const tt = k.tasmaTavan ?? 0
    if (!(tt >= 0 && tt <= 1)) hatalar.push(`girmedigiBolgeler ${k.parti}: tasmaTavan 0–1 arasında olmalı`)
  }
  for (const [ad, d] of Object.entries(v.demografi)) {
    if (d.yas && d.yas.length !== 5) hatalar.push(`demografi ${ad}: yas 5 grup olmalı`)
    if (d.egitim && d.egitim.length !== 4) hatalar.push(`demografi ${ad}: egitim 4 grup olmalı`)
    if ([...(d.yas ?? []), ...(d.egitim ?? [])].some((x) => !(x > 0))) hatalar.push(`demografi ${ad}: oranlar pozitif olmalı`)
  }
  for (const p of [...v.partiler, ...v.ekPartiler]) {
    const t = p.taban
    if ((t.tur === 'bolunme' || t.tur === 'yeni') && t.demografi) {
      if (!v.demografi[t.demografi.kirilim]) hatalar.push(`${p.id}: bilinmeyen demografi kırılımı ${t.demografi.kirilim}`)
      if (!(t.demografi.guc >= 0 && t.demografi.guc <= 1)) hatalar.push(`${p.id}: demografi gücü 0–1 arasında olmalı`)
    }
  }
  for (const p of v.ekPartiler) {
    if (p.taban.tur !== 'yeni') hatalar.push(`${p.id}: ek parti yalnızca 'yeni' tabanlı olabilir`)
    if (!(p.baslangic >= 0 && p.baslangic <= 50)) hatalar.push(`${p.id}: geçersiz başlangıç oyu`)
    if (p.sd !== undefined && !(p.sd >= 0 && p.sd <= 10)) hatalar.push(`${p.id}: geçersiz sd`)
  }
  if (hatalar.length) throw new Error(`varsayimlar.json geçersiz:\n${hatalar.join('\n')}`)
  return v
}

/** data/varsayimlar/varsayimlar.json (derleme anında pakete gömülür). */
export const varsayimlar: Varsayimlar = yukle()
