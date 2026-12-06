// 87 seçim bölgesinin haritasını üretir → public/data/harita.topo.json
//
// Kaynak: geoBoundaries TUR ADM2 (ilçe, OpenStreetMap, ODbL) ve ADM1 (il, CC BY-SA 2.0).
// Tüm sınırlar tek kaynaktan (ilçe katmanından) türetilir; böylece komşu
// bölgeler arasında boşluk/çakışma olmaz. İl katmanı yalnızca her ilçenin
// hangi ile ait olduğunu bulmak için (ilçe iç noktası → il poligonu) kullanılır.
//
// Kullanım: node pipeline/scripts/build_harita.mjs

import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import mapshaper from 'mapshaper'

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..')
const GEO = path.join(ROOT, 'data', 'raw', 'geo')
const OUT = path.join(ROOT, 'public', 'data', 'harita.topo.json')
const TANIM = JSON.parse(fs.readFileSync(path.join(ROOT, 'pipeline', 'secim_bolgeleri.json'), 'utf8'))
const BOLGELER = JSON.parse(fs.readFileSync(path.join(ROOT, 'public', 'data', 'bolgeler.json'), 'utf8'))

// Kaynaktaki ilçe adı ile YSK adı farklı olanlar
const ILCE_TAKMA = {
  eyup: 'eyupsultan',
  kazan: 'kahramankazan',
  princeislands: 'adalar',
}

/** Türkçe adı ASCII anahtara çevirir (Python tarafındaki norm() ile aynı). */
function norm(s) {
  return s
    .trim()
    .replace(/İ/g, 'i')
    .replace(/I/g, 'ı')
    .toLowerCase()
    .replace(/ı/g, 'i')
    .normalize('NFKD')
    .replace(/[̀-ͯ]/g, '')
    .replace(/[^a-z0-9]/g, '')
}

const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'altiyuz-harita-'))
const run = (cmd) => mapshaper.runCommands(cmd)

// 1) Her ilçenin iç noktasını bul ve içinde kaldığı ili ekle
const noktalar = path.join(tmp, 'ilce_il.json')
await run(
  `-i "${path.join(GEO, 'tur_adm2.geojson')}" ` +
    `-rename-fields ilce=shapeName -points inner ` +
    `-join "${path.join(GEO, 'tur_adm1.geojson')}" fields=shapeName ` +
    `-rename-fields il=shapeName -filter-fields shapeID,ilce,il ` +
    `-o "${noktalar}" format=json`,
)
const kayitlar = JSON.parse(fs.readFileSync(noktalar, 'utf8'))

// 2) İlçe → seçim bölgesi
const bolunmus = new Map()
for (const [il, d] of Object.entries(TANIM.bolunmus)) {
  for (const [no, adlar] of Object.entries(d)) {
    for (const a of adlar) bolunmus.set(`${il}/${norm(a)}`, `${il}${no}`)
  }
}
// Harita bir sonraki seçimin sınırlarıyla çizilir (YSK 2026/109)
for (const d of TANIM.degisiklik2026 ?? []) bolunmus.set(`${d.il}/${norm(d.ilce)}`, `${d.il}${d.yeni}`)
const gecerli = new Set(BOLGELER.bolgeler.map((b) => b.id))
const eksik = []
const atama = kayitlar.map((r) => {
  if (!r.il) {
    eksik.push(`ili bulunamadı: ${r.ilce}`)
    return { shapeID: r.shapeID, bolge: '' }
  }
  const il = norm(r.il)
  let bolge = il
  if (TANIM.bolunmus[il]) {
    let ilce = norm(r.ilce)
    ilce = ILCE_TAKMA[ilce] ?? ilce
    bolge = bolunmus.get(`${il}/${ilce}`)
    if (!bolge) eksik.push(`eşlenmeyen ilçe: ${r.il}/${r.ilce}`)
  }
  if (bolge && !gecerli.has(bolge)) eksik.push(`bilinmeyen bölge: ${bolge}`)
  return { shapeID: r.shapeID, bolge: bolge ?? '' }
})
if (eksik.length) {
  console.error(eksik.join('\n'))
  process.exit(1)
}
const atamaDosya = path.join(tmp, 'atama.json')
fs.writeFileSync(atamaDosya, JSON.stringify(atama))

// 3) Bölgelere birleştir, sadeleştir, TopoJSON yaz
await run(
  `-i "${path.join(GEO, 'tur_adm2.geojson')}" ` +
    `-join "${atamaDosya}" keys=shapeID,shapeID fields=bolge ` +
    `-dissolve bolge name=bolgeler ` +
    `-simplify 4% weighted keep-shapes ` +
    `-filter-islands min-area=20km2 remove-empty ` +
    `-rename-fields id=bolge ` +
    `-o "${OUT}" format=topojson id-field=id quantization=20000 precision=0.0001`,
)

const topo = JSON.parse(fs.readFileSync(OUT, 'utf8'))
const ids = new Set(topo.objects.bolgeler.geometries.map((g) => g.id))
const yok = [...gecerli].filter((id) => !ids.has(id))
if (yok.length || ids.size !== 87) {
  console.error('Haritada eksik bölge:', yok, 'toplam', ids.size)
  process.exit(1)
}
fs.rmSync(tmp, { recursive: true, force: true })
console.log(`87 bölge → ${path.relative(ROOT, OUT)} (${(fs.statSync(OUT).size / 1024).toFixed(1)} KB)`)
