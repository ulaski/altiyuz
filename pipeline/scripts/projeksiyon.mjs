// Projeksiyonu önceden hesaplar → dist/data/projeksiyon-<senaryo>.json (üretim derlemesinin son adımı)
//
// Projeksiyon sabit tohumla her ziyaretçide aynı sonucu verir; sayfa onu tarayıcıda yeniden hesaplamak yerine bu
// dosyadan okur ve doğru sayıları ilk anda gösterir (src/lib/ozetle.ts). Motor, gecmis.mjs'teki gibi Vite'ın modül
// yükleyicisiyle Node'da çalışır. Dosyada hesabın girdisi de yazılıdır; sayfadaki girdiyle tutmazsa kullanılmaz.
//
// Varsayılan senaryonun sonucu ayrıca dist/index.html'deki #statik bloğuna düz HTML olarak yazılır: JavaScript
// çalıştırmayan tarayıcı ve botlar (bazı arama motorları, SEO araçları) boş sayfa yerine başlık, açıklama ve
// güncel sandalye tablosunu görür. JavaScript açıkken blok görünmez ve uygulama açılınca silinir.
//
// Kullanım: npm run build (vite build'den sonra kendiliğinden çalışır)

import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { runnerImport } from 'vite'
import { sayfalariYaz } from './sayfalar.mjs'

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

const [kur, senaryo, taban, mc, ozetle, partilerMod, dhondtMod, adres] = await Promise.all([
  yukle('src/lib/projeksiyonKur.ts'),
  yukle('src/lib/varsayilanSenaryo.ts'),
  yukle('src/engine/taban.ts'),
  yukle('src/engine/montecarlo.ts'),
  yukle('src/lib/ozetle.ts'),
  yukle('src/lib/partiler.ts'),
  yukle('src/engine/dhondt.ts'),
  yukle('src/lib/sayfalar.ts'),
])

const veri = JSON.parse(fs.readFileSync(path.join(KOK, 'public/data/bolgeler.json'), 'utf8'))
const t = taban.tabanHazirla(veri)

let varsayilan = null
for (const sn of senaryo.SENARYOLAR) {
  const g = kur.projeksiyonGirdisi(sn.id)
  const bas = Date.now()
  const sonuc = mc.simuleEt(g.senaryo, t, g.secenek)
  const dosya = ozetle.onHesapPaketle(ozetle.ozetle(sonuc, g.senaryo.ittifaklar), JSON.stringify(g))
  if (sn.id === senaryo.VARSAYILAN_SENARYO) {
    statikYaz(sn, dosya.ozet)
    varsayilan = { sn, ozet: dosya.ozet }
  }
  const yol = path.join(CIKTI, `projeksiyon-${sn.id}.json`)
  fs.writeFileSync(yol, JSON.stringify(dosya))
  const kb = (fs.statSync(yol).size / 1024).toFixed(0)
  console.log(`projeksiyon ${sn.id}: ${((Date.now() - bas) / 1000).toFixed(1)} sn, ${kb} KB → ${path.relative(KOK, yol)}`)
}
aramaMotoru()
sayfalariYaz({
  KOK,
  site: siteAdresi(),
  veri,
  ozet: varsayilan.ozet,
  sn: varsayilan.sn,
  partiHaritasi: partilerMod.partiHaritasi,
  dhondt: dhondtMod.dhondt,
  adres,
  anketTarihi: senaryo.ANKET_TARIHI,
})

/**
 * Arama motorları için index.html'e JSON-LD (WebSite + Dataset; Dataset, Google Veri Kümesi Arama'da görünmek
 * için). JSON-LD çalıştırılan bir betik değildir, CSP özetlerine girmez. Öbür sayfalar ve sitemap.xml: sayfalar.mjs.
 */
function siteAdresi() {
  return (process.env.SITE_URL ?? JSON.parse(fs.readFileSync(path.join(KOK, 'site.json'), 'utf8')).url).replace(/\/$/, '')
}

function aramaMotoru() {
  const site = siteAdresi()
  const gun = senaryo.ANKET_TARIHI
  const kirilma = JSON.parse(fs.readFileSync(path.join(KOK, 'public/data/anketler.json'), 'utf8')).kirilma
  const ld = {
    '@context': 'https://schema.org',
    '@graph': [
      { '@type': 'WebSite', '@id': `${site}/#site`, name: 'Altıyüz', url: `${site}/`, inLanguage: 'tr' },
      {
        '@type': 'Dataset',
        name: 'Türkiye seçim anketleri ortalaması ve TBMM milletvekili dağılımı tahmini',
        description:
          "Türkiye genel seçimi için yayımlanan anketlerin ağırlıklı ortalaması (ev etkisi düzeltilmiş) ve bu ortalamayla 600 sandalyelik TBMM'nin 87 seçim bölgesinde D'Hondt ve %7 barajla hesaplanan tahmini milletvekili dağılımı. Belirsizlik 5.000 Monte Carlo turuyla; her parti ve ittifak için %90 olası aralık. Günde iki kez güncellenir.",
        url: `${site}/`,
        sameAs: 'https://github.com/ulaski/altiyuz',
        keywords: ['seçim anketi', 'anket ortalaması', 'milletvekili dağılımı', 'TBMM', 'D\'Hondt', 'seçim simülasyonu', 'Türkiye'],
        inLanguage: 'tr',
        isAccessibleForFree: true,
        license: 'https://creativecommons.org/licenses/by-sa/4.0/',
        creator: { '@type': 'Organization', name: 'Altıyüz', url: `${site}/` },
        dateModified: gun,
        temporalCoverage: `${kirilma}/${gun}`,
        spatialCoverage: { '@type': 'Place', name: 'Türkiye' },
        distribution: [
          { '@type': 'DataDownload', encodingFormat: 'application/json', contentUrl: `${site}/data/anketler.json` },
        ],
      },
    ],
  }
  const yol = path.join(KOK, 'dist/index.html')
  const sayfa = fs.readFileSync(yol, 'utf8')
  const betik = `<script type="application/ld+json">${JSON.stringify(ld).replace(/</g, '\\u003c')}</script>\n  </head>`
  fs.writeFileSync(yol, sayfa.replace('</head>', betik))
  console.log('arama motoru: JSON-LD → dist/index.html')
}

/** dist/index.html'deki <!--statik--> yerine varsayılan senaryonun düz HTML özetini koyar */
function statikYaz(sn, ozet) {
  const kac = (m) => String(m).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c])
  const ad = (id) => {
    const p = partilerMod.partiHaritasi[id]
    if (!p) return id
    return p.kisa && !p.ad.startsWith(p.kisa) ? `${p.ad} (${p.kisa})` : p.ad
  }
  const sandalye = Object.fromEntries(ozet.mc.partiler.map((id, k) => [id, ozet.mc.uzlasiSandalye[k]]))
  const satirlar = ozet.partiler
    .filter((p) => p.id !== 'diger' && p.sandalye.ust > 0)
    .sort((a, b) => sandalye[b.id] - sandalye[a.id] || b.sandalye.ust - a.sandalye.ust)
    .map((p) => `<tr><td>${kac(ad(p.id))}</td><td>${sandalye[p.id]}</td><td>${Math.round(p.sandalye.alt)}–${Math.round(p.sandalye.ust)}</td></tr>`)
  const ittifaklar = sn.ittifaklar
    .filter((i) => i.partiler.length > 1)
    .map((i) => `${kac(i.ad)} ${i.partiler.reduce((t, id) => t + (sandalye[id] ?? 0), 0)}`)
  const tarih = new Date(senaryo.ANKET_TARIHI).toLocaleDateString('tr-TR', { day: 'numeric', month: 'long', year: 'numeric' })
  const html = `
      <h1>Seçim anketleri ve milletvekili dağılımı tahmini</h1>
      <p>Altıyüz, son seçim anketlerinin ortalamasıyla bugün seçim yapılsa 600 sandalyelik Türkiye Büyük Millet Meclisi'nin nasıl dağılacağını tahmin eder. Ulusal oy oranları anket ortalamasından gelir; her anket şirketi 2023 seçimindeki isabetine ve örneklem büyüklüğüne göre ağırlıklandırılır. Bu oranlar 2023 seçim bölgesi sonuçlarıyla 87 seçim bölgesine indirilir, sandalyeler D'Hondt yöntemi ve %7 barajla dağıtılır. Anket hatası, bölgesel sapmalar ve katılım 5.000 Monte Carlo turuyla hesaba katılır; bu yüzden her partinin sandalyesi olası bir aralıkla birlikte verilir.</p>
      <h2>Güncel projeksiyon</h2>
      <p>${kac(tarih)} anket ortalaması, varsayılan ittifak senaryosu: ${kac(sn.aciklama)}</p>
      <table>
        <thead><tr><th>Parti</th><th>Sandalye</th><th>Olası aralık</th></tr></thead>
        <tbody>${satirlar.join('')}</tbody>
      </table>
      <p>İttifakların toplamı: ${ittifaklar.join(', ')}. Salt çoğunluk için 301, anayasa değişikliğini halkoylamasına götürmek için 360, doğrudan değiştirmek için 400 sandalye gerekir.</p>
      <h2>Kendi simülasyonun</h2>
      <p>Oy oranlarını, ittifakları, barajı ve katılımı değiştirip sonucu 87 seçim bölgesinin haritasında görebilir, kurduğun senaryoyu linkle paylaşabilirsin. <a href="/?mod=sim">Simülasyonu aç</a></p>
      <p><a href="/anketler">Son seçim anketleri ve anket ortalaması</a> · <a href="/bolgeler">87 seçim bölgesi: milletvekili sayıları, tahmin ve 2023 sonuçları</a></p>
      <p><a href="https://github.com/ulaski/altiyuz/blob/main/YONTEM.md">Yöntemin ayrıntısı</a> · <a href="https://github.com/ulaski/altiyuz">Kaynak kodu</a> (AGPL-3.0)</p>
      <noscript><p>Harita ve simülasyon JavaScript ile çalışır.</p></noscript>
    `
  const yol = path.join(KOK, 'dist/index.html')
  const sayfa = fs.readFileSync(yol, 'utf8')
  if (!sayfa.includes('<!--statik-->')) throw new Error('dist/index.html içinde <!--statik--> yok')
  fs.writeFileSync(yol, sayfa.replace('<!--statik-->', html))
  console.log(`statik özet: ${satirlar.length} parti → dist/index.html`)
}
