// Seçim bölgesi ve büyükşehir ilçe yüzölçümleri (km²), geoBoundaries ADM2 (OSM, ODbL) poligonlarından.
// İlçe→il ataması pipeline/scripts/build_harita.mjs ile aynı (ilçe iç noktası → ADM1 poligonu).
// Kullanım (repo kökünden): node docs/arastirma/scripts-profil/profil_alan.mjs <cikti_csv>
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { createRequire } from 'node:module'
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..', '..')
const require = createRequire(path.join(ROOT, 'package.json'))
const mapshaper = require('mapshaper')
const GEO = path.join(ROOT, 'data', 'raw', 'geo')
const TANIM = JSON.parse(fs.readFileSync(path.join(ROOT, 'pipeline', 'secim_bolgeleri.json'), 'utf8'))
const ILCE_TAKMA = { eyup: 'eyupsultan', kazan: 'kahramankazan', princeislands: 'adalar' }
const norm = (s) => s.trim().replace(/İ/g, 'i').replace(/I/g, 'ı').toLowerCase().replace(/ı/g, 'i')
  .normalize('NFKD').replace(/[̀-ͯ]/g, '').replace(/[^a-z0-9]/g, '')
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'profil-alan-'))
const nokta = path.join(tmp, 'n.json')
await mapshaper.runCommands(`-i "${path.join(GEO, 'tur_adm2.geojson')}" -rename-fields ilce=shapeName -points inner ` +
  `-join "${path.join(GEO, 'tur_adm1.geojson')}" fields=shapeName -rename-fields il=shapeName -filter-fields shapeID,ilce,il -o "${nokta}" format=json`)
const alanF = path.join(tmp, 'a.json')
await mapshaper.runCommands(`-i "${path.join(GEO, 'tur_adm2.geojson')}" -each "km2=this.area/1e6" -filter-fields shapeID,km2 -o "${alanF}" format=json`)
const alan = new Map(JSON.parse(fs.readFileSync(alanF, 'utf8')).map((r) => [r.shapeID, r.km2]))
const bol = new Map()
for (const [il, d] of Object.entries(TANIM.bolunmus)) for (const [no, adlar] of Object.entries(d)) for (const a of adlar) bol.set(`${il}/${norm(a)}`, `${il}${no}`)
const satir = []
const top = new Map()
for (const r of JSON.parse(fs.readFileSync(nokta, 'utf8'))) {
  const il = norm(r.il)
  let ilce = norm(r.ilce); ilce = ILCE_TAKMA[ilce] ?? ilce
  const bolge = TANIM.bolunmus[il] ? bol.get(`${il}/${ilce}`) : il
  if (!bolge) throw new Error('eşlenmeyen ' + r.il + '/' + r.ilce)
  const km2 = alan.get(r.shapeID)
  top.set(bolge, (top.get(bolge) ?? 0) + km2)
  if (TANIM.bolunmus[il]) satir.push(['ilce', bolge, il, ilce, km2.toFixed(2)])
}
for (const [b, k] of [...top].sort()) satir.push(['bolge', b, '', '', k.toFixed(2)])
fs.writeFileSync(process.argv[2], 'tur,bolge,il,ilce_anahtar,km2\n' + satir.map((r) => r.join(',')).join('\n') + '\n')
console.log('bölge', top.size, 'satır', satir.length)
