// Modelin bugünkü sonucunu özetler: her senaryo için merkez hesap, Monte Carlo (uzlaşı meclisi, ortanca, %90 aralık)
// ve istenirse uzlaşı meclisinin tohuma duyarlılığı. Model değişikliklerinin etkisini ölçmek için; dosya yazmaz.
//
// Kullanım: npm run olcum [-- --tohum 10] [-- --json cikti.json] [-- --veri bolgeler.json]

import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { runnerImport } from 'vite'

const KOK = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..')
const arg = (ad) => {
  const i = process.argv.indexOf(ad)
  return i > 0 ? process.argv[i + 1] : undefined
}
const tohumSayisi = Number(arg('--tohum') ?? 0)
const jsonYolu = arg('--json')

async function yukle(goreli) {
  const { module } = await runnerImport(path.join(KOK, goreli), { configFile: false, root: KOK, logLevel: 'error' })
  return module
}
const [gecmis, kur, senaryo, taban, mc, proj] = await Promise.all([
  yukle('src/lib/gecmis.ts'),
  yukle('src/lib/projeksiyonKur.ts'),
  yukle('src/lib/varsayilanSenaryo.ts'),
  yukle('src/engine/taban.ts'),
  yukle('src/engine/montecarlo.ts'),
  yukle('src/engine/projeksiyon.ts'),
])
// --veri: başka bir bolgeler.json ile (ör. bir düzeltmeyi çıkarıp etkisini ölçmek için)
const t = taban.tabanHazirla(JSON.parse(fs.readFileSync(arg('--veri') ?? path.join(KOK, 'public/data/bolgeler.json'), 'utf8')))

const sonuc = {}
for (const sn of senaryo.SENARYOLAR) {
  const g = kur.projeksiyonGirdisi(sn.id)
  const merkez = proj.hesapla(g.senaryo, t)
  const m = mc.simuleEt(g.senaryo, t, g.secenek)
  const oz = gecmis.senaryoOzeti(m, g.senaryo.ittifaklar)
  const satir = { merkez: Object.fromEntries(merkez.partiler.map((id, k) => [id, merkez.sandalye[k]])), ...oz }
  if (tohumSayisi > 0) {
    const tohumlar = []
    for (let i = 0; i < tohumSayisi; i++) {
      const mi = mc.simuleEt(g.senaryo, t, { ...g.secenek, tohum: 1000 + i })
      tohumlar.push(gecmis.senaryoOzeti(mi, g.senaryo.ittifaklar))
    }
    satir.tohum = Object.fromEntries(
      oz.partiler.map((p) => {
        const s = tohumlar.map((x) => x.partiler.find((q) => q.id === p.id)?.s ?? 0)
        const o = tohumlar.map((x) => x.partiler.find((q) => q.id === p.id)?.ortanca ?? 0)
        return [p.id, { sMin: Math.min(...s), sMax: Math.max(...s), ortMin: Math.min(...o), ortMax: Math.max(...o) }]
      }),
    )
  }
  sonuc[sn.id] = satir
}

for (const [id, s] of Object.entries(sonuc)) {
  console.log(`\n== Senaryo ${id.toUpperCase()}`)
  console.log('Bloklar:  ' + s.bloklar.map((b) => `${b.ad.replace(/ İttifakı$/, '')} ${b.s} (ort ${b.ortanca}, ${b.alt}–${b.ust})`).join(' | '))
  console.log('Partiler: ' + s.partiler.filter((p) => p.s || p.ust).map((p) => `${p.id} ${p.s} (ort ${p.ortanca}, ${p.alt}–${p.ust}; merkez ${s.merkez[p.id]})`).join(' | '))
  if (s.tohum)
    console.log(
      `Tohum (${tohumSayisi}): ` +
        Object.entries(s.tohum)
          .filter(([, v]) => v.sMax > 0)
          .map(([p, v]) => `${p} uzlaşı ${v.sMin}–${v.sMax} / ort ${v.ortMin}–${v.ortMax}`)
          .join(' | '),
    )
}
if (jsonYolu) fs.writeFileSync(jsonYolu, JSON.stringify(sonuc, null, 1))
