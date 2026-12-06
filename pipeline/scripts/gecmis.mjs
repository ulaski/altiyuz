// Tahminin geçmişine bugünkü kaydı ekler → public/data/gecmis.json, data/surumler/SURUMLER.md
//
// Uygulamanın kullandığı motoru (aynı senaryo kurulumu, aynı tohum, 5.000 tur) Node'da çalıştırır; TypeScript
// modülleri Vite'ın modül yükleyicisiyle (`runnerImport`) yüklenir, ayrı bir bağımlılık gerekmez.
// Kayıt anahtarı (anket ortalaması tarihi, güncel sürüm): aynısı varsa yerine yazılır, geçmiş kayıtlar değişmez.
//
// Kullanım: npm run gecmis:kaydet
//   Yeni sürüm: önce data/surumler/surumler.json'a kaydı ekle, sonra bu komutu çalıştır.

import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { runnerImport } from 'vite'

const KOK = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..')
const GECMIS = path.join(KOK, 'public/data/gecmis.json')
const BELGE = path.join(KOK, 'data/surumler/SURUMLER.md')
const ACIKLAMA =
  'Tahminin geçmişi: her anket ortalaması tarihi ve model sürümü için resmî projeksiyonun özeti. `npm run gecmis:kaydet` üretir; elle düzenlemeyin. s: o gün gösterilen sayı (v1 temsilî tur, v2 ve sonrası uzlaşı meclisi), alt/ust: %90 aralık.'

async function yukle(goreli) {
  const { module } = await runnerImport(path.join(KOK, goreli), { configFile: false, root: KOK, logLevel: 'error' })
  return module
}

const [gecmis, kur, senaryo, taban, mc] = await Promise.all([
  yukle('src/lib/gecmis.ts'),
  yukle('src/lib/projeksiyonKur.ts'),
  yukle('src/lib/varsayilanSenaryo.ts'),
  yukle('src/engine/taban.ts'),
  yukle('src/engine/montecarlo.ts'),
])

const veri = JSON.parse(fs.readFileSync(path.join(KOK, 'public/data/bolgeler.json'), 'utf8'))
const t = taban.tabanHazirla(veri)

const senaryolar = {}
for (const sn of senaryo.SENARYOLAR) {
  const g = kur.projeksiyonGirdisi(sn.id)
  const bas = Date.now()
  const sonuc = mc.simuleEt(g.senaryo, t, g.secenek)
  senaryolar[sn.id] = gecmis.senaryoOzeti(sonuc, g.senaryo.ittifaklar)
  console.log(`senaryo ${sn.id}: ${((Date.now() - bas) / 1000).toFixed(1)} sn`)
}

const kayit = {
  anketTarihi: senaryo.ANKET_TARIHI,
  surum: gecmis.GUNCEL_SURUM.id,
  hesapTarihi: new Date().toISOString().slice(0, 10),
  girdi: { ...senaryo.ANKET_ORTALAMASI },
  senaryolar,
}

const dosya = fs.existsSync(GECMIS) ? JSON.parse(fs.readFileSync(GECMIS, 'utf8')) : { kayitlar: [] }
const eski = dosya.kayitlar.find((k) => k.anketTarihi === kayit.anketTarihi && k.surum === kayit.surum)
const kayitlar = gecmis.kayitEkle(dosya.kayitlar, kayit)
const yeni = { $aciklama: ACIKLAMA, kayitlar }
const hata = gecmis.gecmisiDogrula(yeni)
if (hata.length) {
  console.error(`geçmiş geçersiz, yazılmadı:\n- ${hata.join('\n- ')}`)
  process.exit(1)
}
// Her kayıt ayrı satırda: yeni gün diff'te tek satır olarak görünür
fs.writeFileSync(
  GECMIS,
  `{"$aciklama":${JSON.stringify(ACIKLAMA)},"kayitlar":[\n${kayitlar.map((k) => JSON.stringify(k)).join(',\n')}\n]}\n`,
)

const adlar = Object.fromEntries(senaryo.SENARYOLAR.map((s) => [s.id, `${s.id.toUpperCase()} (${s.ad})`]))
fs.writeFileSync(BELGE, gecmis.surumlerMd(gecmis.SURUMLER, kayitlar, adlar))

const ozet = Object.entries(senaryolar)
  .map(([id, s]) => `${id}: ${s.bloklar.map((b) => `${b.ad} ${b.s}`).join(', ')}`)
  .join(' | ')
console.log(`${eski ? 'güncellendi' : 'eklendi'}: ${kayit.anketTarihi} / ${kayit.surum} (${kayitlar.length} kayıt)\n${ozet}`)
