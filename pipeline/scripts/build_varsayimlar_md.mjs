// Varsayımlarımız belgesini üretir → data/varsayimlar/VARSAYIMLAR.md
//
// Tek kaynak data/varsayimlar/varsayimlar.json (`senaryolar` ve `varsayimlarimiz`). Uygulamadaki
// "Varsayımlarımız" bölümü de aynı listeyi okur; belge elle düzenlenmez. Test (varsayimlarMd.test.ts)
// dosyanın güncel olduğunu denetler.
//
// Kullanım: npm run docs:varsayimlar

import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const KOK = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..')
export const KAYNAK = path.join(KOK, 'data/varsayimlar/varsayimlar.json')
export const HEDEF = path.join(KOK, 'data/varsayimlar/VARSAYIMLAR.md')

const GRUPLAR = [
  ['ittifak', 'İttifaklar'],
  ['cografya', 'Oyların bölgelere dağılımı'],
  ['belirsizlik', 'Belirsizlik'],
  ['kural', 'Kurallar ve veri'],
]

/** @param {any} v varsayimlar.json içeriği @returns {string} */
export function uret(v) {
  const ad = new Map([...v.partiler, ...(v.ekPartiler ?? [])].map((p) => [p.id, p.kisa ?? p.ad]))
  const s = []
  s.push('# Varsayımlarımız', '')
  s.push(
    '<!-- Bu dosya data/varsayimlar/varsayimlar.json dosyasından `npm run docs:varsayimlar` ile üretilir. Elle düzenlemeyin. -->',
    '',
  )
  s.push(
    'Bugünkü bilgimizle böyle olacağını düşünüyoruz; modeli bu yüzden böyle kurduk. Her birinin neden seçildiği ve değişirse sonucu nasıl etkilediği aşağıda. Gelişmelere göre güncellenir; değişiklikler gerekçeleriyle [DEGISIKLIKLER.md](DEGISIKLIKLER.md) dosyasındadır.',
    '',
  )
  s.push(
    `Son güncelleme: ${v.surum}. Etki rakamları o tarihteki anket ortalamasıyla hesaplandı: ittifaklarda sayfadaki tahminden (uzlaşı meclisi), öbürlerinde merkez hesaptan (Monte Carlo olmadan); aralıklar "seçim bugün yapılsa" anlamındadır.`,
    '',
  )

  const tek = v.senaryolar.length === 1
  s.push(tek ? '## Beklediğimiz ittifaklar' : '## İttifak senaryoları', '')
  s.push('İttifaklar yalnızca %7 barajında sayılır; sandalyeler her bölgede partinin kendi oyuyla dağıtılır. İttifak partilerin oyunu değiştirmez.', '')
  for (const sn of v.senaryolar) {
    if (!tek) s.push(`### ${sn.id.toUpperCase()}: ${sn.ad}${sn.id === v.senaryolar[0].id ? ' (varsayılan)' : ''}`, '')
    s.push(sn.aciklama, '')
    for (const i of sn.ittifaklar) s.push(`- **${i.ad}:** ${i.partiler.map((p) => ad.get(p) ?? p).join(', ')}`)
    if (sn.ekli?.length) s.push(`- **"Diğer"den ayrı gösterilen partiler:** ${sn.ekli.map((p) => ad.get(p) ?? p).join(', ')}`)
    s.push('')
  }

  for (const [g, baslik] of GRUPLAR) {
    const liste = v.varsayimlarimiz.filter((x) => x.grup === g)
    if (!liste.length) continue
    s.push(`## ${baslik}`, '')
    for (const x of liste) {
      s.push(`### ${x.baslik}`, '', `<a id="${x.id}"></a>`, '')
      s.push(x.ne, '', `**Neden:** ${x.neden}`, '', `**Değişirse:** ${x.etki}`, '')
    }
  }
  return s.join('\n').replace(/\n+$/, '\n')
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const v = JSON.parse(fs.readFileSync(KAYNAK, 'utf8'))
  fs.writeFileSync(HEDEF, uret(v))
  console.log(`yazıldı: ${path.relative(KOK, HEDEF)} (${v.varsayimlarimiz.length} varsayım, ${v.senaryolar.length} senaryo)`)
}
