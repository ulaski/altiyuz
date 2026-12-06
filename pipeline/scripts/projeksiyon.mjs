// Projeksiyonu önceden hesaplar → dist/data/projeksiyon-<senaryo>.json (üretim derlemesinin son adımı)
//
// Projeksiyon sabit tohumla her ziyaretçide aynı sonucu verir; sayfa onu tarayıcıda yeniden hesaplamak yerine bu
// dosyadan okur ve doğru sayıları ilk anda gösterir (src/lib/ozetle.ts). Motor, gecmis.mjs'teki gibi Vite'ın modül
// yükleyicisiyle Node'da çalışır. Dosyada hesabın girdisi de yazılıdır; sayfadaki girdiyle tutmazsa kullanılmaz.
//
// Kullanım: npm run build (vite build'den sonra kendiliğinden çalışır)

import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { runnerImport } from 'vite'

const KOK = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..')
const CIKTI = path.join(KOK, 'dist/data')

async function yukle(goreli) {
  const { module } = await runnerImport(path.join(KOK, goreli), { configFile: false, root: KOK, logLevel: 'error' })
  return module
}

if (!fs.existsSync(CIKTI)) {
  console.error('dist/data yok: önce vite build çalışmalı')
  process.exit(1)
}

const [kur, senaryo, taban, mc, ozetle] = await Promise.all([
  yukle('src/lib/projeksiyonKur.ts'),
  yukle('src/lib/varsayilanSenaryo.ts'),
  yukle('src/engine/taban.ts'),
  yukle('src/engine/montecarlo.ts'),
  yukle('src/lib/ozetle.ts'),
])

const veri = JSON.parse(fs.readFileSync(path.join(KOK, 'public/data/bolgeler.json'), 'utf8'))
const t = taban.tabanHazirla(veri)

for (const sn of senaryo.SENARYOLAR) {
  const g = kur.projeksiyonGirdisi(sn.id)
  const bas = Date.now()
  const sonuc = mc.simuleEt(g.senaryo, t, g.secenek)
  const dosya = ozetle.onHesapPaketle(ozetle.ozetle(sonuc, g.senaryo.ittifaklar), JSON.stringify(g))
  const yol = path.join(CIKTI, `projeksiyon-${sn.id}.json`)
  fs.writeFileSync(yol, JSON.stringify(dosya))
  const kb = (fs.statSync(yol).size / 1024).toFixed(0)
  console.log(`projeksiyon ${sn.id}: ${((Date.now() - bas) / 1000).toFixed(1)} sn, ${kb} KB → ${path.relative(KOK, yol)}`)
}
