// Arama motorları için düz HTML sayfalar (projeksiyon.mjs çağırır; üretim derlemesinin son adımı)
//
// Uygulama tek adresli ve JavaScript ile açılıyor; arama motoru yalnız ana sayfayı dizine alabiliyor. İnsanların
// aradığı sorulara ("son seçim anketleri", "İstanbul 3. bölge seçim sonuçları") karşılık gelen sayfalar burada,
// JavaScript'siz, derleme anındaki verilerle üretilir:
//   dist/anketler.html        → /anketler   anket ortalaması ve ortalamaya giren bütün anketler
//   dist/bolgeler.html        → /bolgeler   87 seçim bölgesi, milletvekili sayıları ve tahmini dağılım
//   dist/bolge/<ad>.html      → /bolge/<ad> bölgenin tahmini, oy payı aralığı ve 2023 sonucu
//   dist/sitemap.xml
// Sayılar uygulamayla aynı kaynaktan gelir (Tek Meclis): milletvekili sayıları varsayılan senaryonun uzlaşı
// meclisinden, bölge oyları bütün turların ortanca payından (satır 1'e normalize, BolgeDetay ile aynı süzgeç).
// Sayfalar yalnız Türkçe. Satır içi betik yok (CSP): yalnız analitik betikleri (index.html'den) ve JSON-LD.

import fs from 'node:fs'
import path from 'node:path'

const kac = (m) => String(m).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c])
const sayi = (v, b = 0) => v.toLocaleString('tr-TR', { minimumFractionDigits: b, maximumFractionDigits: b })
/** Yüzde, Türkçe yazımla: %30,9 */
const yuzde = (p, b = 1) => `%${sayi(p * 100, b)}`
const kisaTarih = (g) => new Date(g).toLocaleDateString('tr-TR', { day: 'numeric', month: 'short', year: '2-digit', timeZone: 'UTC' })
const tarihYaz = (g) => new Date(g).toLocaleDateString('tr-TR', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' })

/** 2023 seçimindeki adlar (bolgeler.json partiler sırası); YSP bugünkü DEM'in o seçimdeki listesi */
const AD_2023 = {
  akp: 'AK Parti', chp: 'CHP', mhp: 'MHP', iyi: 'İYİ Parti', ysp: 'Yeşil Sol Parti', yrp: 'Yeniden Refah',
  zafer: 'Zafer Partisi', tip: 'TİP', bbp: 'BBP', memleket: 'Memleket Partisi', diger: 'Diğer',
}
const RENK_2023 = { ysp: 'dem', memleket: 'diger' }

const CSS = `
:root{color-scheme:light dark;--zemin:#f5f5f2;--yuzey:#fff;--murekkep:#16181d;--ikincil:#575c66;--cizgi:#e2e2dc;--cizgi-guclu:#c9c9c1}
@media (prefers-color-scheme:dark){:root{--zemin:#121417;--yuzey:#1a1d21;--murekkep:#eceef1;--ikincil:#a9aeb7;--cizgi:#2a2e34;--cizgi-guclu:#3a3f46}}
*{box-sizing:border-box}
body{margin:0;background:var(--zemin);color:var(--murekkep);font:16px/1.55 system-ui,-apple-system,'Segoe UI',sans-serif;-webkit-text-size-adjust:100%}
header,main,footer{max-width:60rem;margin:0 auto;padding:0 16px}
header{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 20px;padding-top:16px;padding-bottom:12px;border-bottom:1px solid var(--cizgi)}
header .marka{font-weight:750;font-size:1.15rem;text-decoration:none;color:inherit;margin-right:auto}
nav{display:flex;flex-wrap:wrap;gap:4px 16px;font-size:.94rem}
nav a{color:var(--ikincil);text-decoration:none}nav a:hover,nav a[aria-current]{color:var(--murekkep)}
nav a[aria-current]{font-weight:650}
main{padding-top:8px;padding-bottom:40px}
.iz{font-size:.85rem;color:var(--ikincil);margin:16px 0 0}.iz a{color:inherit}
h1{font-size:clamp(1.5rem,4vw,2rem);line-height:1.2;letter-spacing:-.01em;margin:8px 0 12px;text-wrap:balance}
h2{font-size:1.2rem;margin:36px 0 8px}
p{margin:0 0 12px;max-width:72ch}
.ozet{font-size:1.06rem}
.not{font-size:.88rem;color:var(--ikincil)}
a{color:inherit}
.kaydir{overflow-x:auto;margin:8px 0 12px;-webkit-overflow-scrolling:touch}
table{border-collapse:collapse;font-variant-numeric:tabular-nums;font-size:.94rem}
th,td{padding:7px 14px 7px 0;border-bottom:1px solid var(--cizgi);text-align:right;white-space:nowrap;vertical-align:baseline}
thead th{font-size:.8rem;font-weight:600;color:var(--ikincil);border-bottom-color:var(--cizgi-guclu)}
th:first-child,td:first-child{text-align:left}
tbody th{font-weight:600;text-align:left}
td b{font-weight:750}
.p{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:8px;transform:translateY(1px)}
.genis td,.genis th{padding-right:10px}
.genis th:first-child{position:sticky;left:0;background:var(--zemin);padding-right:12px;max-width:9.5rem;overflow:hidden;text-overflow:ellipsis}
.bolgeler td:last-child{white-space:normal;text-align:left;color:var(--ikincil);min-width:16rem}
ul.liste{columns:14rem;padding:0;margin:8px 0;list-style:none}ul.liste li{padding:2px 0}
.dugme{display:inline-block;margin:8px 0 4px;padding:10px 16px;border:1px solid var(--cizgi-guclu);border-radius:10px;background:var(--yuzey);font-weight:650;text-decoration:none}
footer{padding-top:16px;padding-bottom:32px;border-top:1px solid var(--cizgi);font-size:.85rem;color:var(--ikincil)}
footer p{max-width:none}
`

/**
 * @param {object} g
 * @param {string} g.KOK proje kökü
 * @param {string} g.site https://altiyuz.app
 * @param {object} g.veri public/data/bolgeler.json
 * @param {object} g.ozet varsayılan senaryonun önceden hesaplanmış özeti (ozetle.ts)
 * @param {object} g.sn varsayılan ittifak senaryosu
 * @param {Record<string, any>} g.partiHaritasi
 * @param {(v: ArrayLike<number>, s: number) => number[]} g.dhondt
 * @param {{ bolgeYolu: (id: string) => string, bolgeUzunAd: (b: any) => string, ANKETLER_YOLU: string, BOLGELER_YOLU: string }} g.adres
 * @param {string} g.anketTarihi
 */
export function sayfalariYaz(g) {
  const { KOK, site, veri, ozet, sn, partiHaritasi, dhondt, adres, anketTarihi } = g
  const DIST = path.join(KOK, 'dist')
  const anketler = JSON.parse(fs.readFileSync(path.join(KOK, 'public/data/anketler.json'), 'utf8'))
  const tarih = tarihYaz(anketTarihi)

  // Ana sayfadaki analitik betikleri (Umami, Cloudflare): sayfa görüntülemeleri bu sayfalarda da sayılsın
  const ana = fs.readFileSync(path.join(DIST, 'index.html'), 'utf8')
  const analitik = [...ana.matchAll(/<script\b[^>]*\bsrc="https:\/\/[^"]+"[^>]*><\/script>/g)].map((m) => m[0]).join('\n')

  const ad = (id) => partiHaritasi[id]?.kisa ?? partiHaritasi[id]?.ad ?? id
  const renk = (id) => partiHaritasi[id]?.renk ?? '#B4B8BF'
  const kutu = (r) => `<i class="p" style="background:${r}"></i>`

  /** Uygulamaya geçiş linklerinin Umami olayı (README → Yayın): hangi düz sayfadan, sayfanın neresinden */
  const gecis = (tur, yer) => ` data-umami-event="uygulamaya-gecis" data-umami-event-sayfa="${tur}" data-umami-event-yer="${yer}"`
  const dugme = (tur, metin) => `<p><a class="dugme" href="/"${gecis(tur, 'dugme')}>${metin}</a></p>`

  const sayfa = ({ yol, baslik, aciklama, h1, iz, govde, secili, tur }) => {
    const url = `${site}${yol}`
    const ld = {
      '@context': 'https://schema.org',
      '@type': 'BreadcrumbList',
      itemListElement: [{ ad: 'Altıyüz', yol: '/' }, ...iz].map((x, n) => ({
        '@type': 'ListItem',
        position: n + 1,
        name: x.ad,
        item: `${site}${x.yol}`,
      })),
    }
    const menu = [
      ['/', 'Meclis tahmini'],
      [adres.ANKETLER_YOLU, 'Anketler'],
      [adres.BOLGELER_YOLU, 'Seçim bölgeleri'],
    ]
      .map(([y, a]) => `<a href="${y}"${y === secili ? ' aria-current="page"' : ''}${y === '/' ? gecis(tur, 'menu') : ''}>${a}</a>`)
      .join('')
    const izHtml = iz.length
      ? `<p class="iz"><a href="/">Altıyüz</a>${iz.map((x, n) => ` › ${n === iz.length - 1 ? kac(x.ad) : `<a href="${x.yol}">${kac(x.ad)}</a>`}`).join('')}</p>`
      : ''
    return `<!doctype html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<title>${kac(baslik)}</title>
<meta name="description" content="${kac(aciklama)}">
<link rel="canonical" href="${url}">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="theme-color" content="#f5f5f2">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Altıyüz">
<meta property="og:locale" content="tr_TR">
<meta property="og:title" content="${kac(baslik)}">
<meta property="og:description" content="${kac(aciklama)}">
<meta property="og:url" content="${url}">
<meta property="og:image" content="${site}/og.png?v=${anketTarihi}">
<meta name="twitter:card" content="summary_large_image">
${analitik}
<style>${CSS}</style>
<script type="application/ld+json">${JSON.stringify(ld).replace(/</g, '\\u003c')}</script>
</head>
<body>
<header><a class="marka" href="/"${gecis(tur, 'marka')}>Altıyüz</a><nav aria-label="Sayfalar">${menu}</nav></header>
<main>
${izHtml}
<h1>${kac(h1)}</h1>
${govde}
</main>
<footer>
<p>Anket ortalaması: ${kac(tarih)}. Sayılar <a href="/"${gecis(tur, 'altbilgi')}>Altıyüz</a>'deki meclis tahminiyle aynı hesaptan gelir ve anket ortalaması güncellendikçe yenilenir.</p>
<p><a href="https://github.com/ulaski/altiyuz/blob/main/YONTEM.md">Yöntem</a> · <a href="https://github.com/ulaski/altiyuz">Kaynak kodu</a> (AGPL-3.0) · Anket verisi: Türkçe Vikipedi (CC BY-SA 4.0) ve siyasetmarkt.com · 2023 sonuçları: YSK</p>
</footer>
</body>
</html>
`
  }

  const yaz = (goreli, html) => {
    const dosya = path.join(DIST, goreli)
    fs.mkdirSync(path.dirname(dosya), { recursive: true })
    fs.writeFileSync(dosya, html)
  }

  // ── Bölge tahminleri (BolgeDetay ile aynı hesap)
  const mc = ozet.mc
  const K = mc.partiler.length
  const bolgeler = veri.bolgeler
  const tahmin = bolgeler.map((b, i) => {
    let toplam = 0
    for (let k = 0; k < K; k++) toplam += mc.bolgePayOrtanca[i * K + k]
    return mc.partiler
      .map((id, k) => ({
        id,
        pay: toplam > 0 ? mc.bolgePayOrtanca[i * K + k] / toplam : 0,
        ortanca: mc.bolgePayOrtanca[i * K + k],
        alt: mc.bolgePayAlt[i * K + k],
        ust: mc.bolgePayUst[i * K + k],
        vekil: mc.uzlasiBolgeSandalye[i * K + k],
        beklenen: mc.bolgeOrtSandalye[i * K + k],
      }))
      .filter((s) => s.vekil > 0 || s.beklenen >= 0.05 || s.pay >= 0.03 || s.ortanca >= 0.02)
      .sort((a, b) => b.pay - a.pay || b.vekil - a.vekil)
  })
  const dagilimYazi = (satir) =>
    satir
      .filter((s) => s.vekil > 0)
      .sort((a, b) => b.vekil - a.vekil || b.pay - a.pay)
      .map((s) => `${ad(s.id)} ${s.vekil}`)
      .join(', ')
  const aralik = (alt, ust) => {
    const b = ust < 0.1 ? 1 : 0
    return `%${sayi(alt * 100, b)}–${sayi(ust * 100, b)}`
  }

  // ── 2023 sonuçları: resmî sandalyeleri birebir veren hesap (veri.test.ts ile aynı; 298 md. 94/B + ittifak barajı)
  const P = veri.partiler
  const ittifak2023 = [['akp', 'mhp', 'yrp', 'bbp'], ['chp', 'iyi'], ['ysp', 'tip'], ['zafer']]
  const genel = P.map((_, j) => veri.ulusal2023.yurtici[j] + veri.yurtdisi.oy[j])
  const G = genel.reduce((a, v) => a + v, 0)
  const gecen = new Set()
  for (const itt of ittifak2023) {
    if (itt.reduce((a, p) => a + genel[P.indexOf(p)] / G, 0) >= 0.07) itt.forEach((p) => gecen.add(p))
  }
  const W = bolgeler.reduce((a, b) => a + b.oy.reduce((x, y) => x + y, 0), 0)
  const sonuc2023 = bolgeler.map((b) => {
    const gecerli = b.oy.reduce((x, y) => x + y, 0)
    const mv = dhondt(
      P.map((p, j) => (gecen.has(p) ? b.oy[j] + (veri.yurtdisi.oy[j] * gecerli) / W : 0)),
      b.sandalye2023,
    )
    if (mv.slice(0, 5).some((v, j) => v !== b.mv2023[j])) throw new Error(`${b.id}: 2023 sandalyeleri resmî sonuçla tutmuyor`)
    // %1'in altındaki sandalyesiz partiler Diğer'e
    let diger = 0
    const satir = []
    P.forEach((p, j) => {
      if (p !== 'diger' && (mv[j] > 0 || b.oy[j] / gecerli >= 0.01)) satir.push({ id: p, oy: b.oy[j], vekil: mv[j] })
      else diger += b.oy[j]
    })
    satir.sort((a, c) => c.oy - a.oy)
    if (diger > 0) satir.push({ id: 'diger', oy: diger, vekil: 0 })
    return { gecerli, satir, katilim: b.kullanan2023 / b.secmen2023 }
  })

  const uzunAd = (b) => adres.bolgeUzunAd(b)
  const yollar = [adres.ANKETLER_YOLU, adres.BOLGELER_YOLU]

  // ── /bolge/<ad>
  bolgeler.forEach((b, i) => {
    const yol = adres.bolgeYolu(b.id)
    yollar.push(yol)
    const t = tahmin[i]
    const s23 = sonuc2023[i]
    const uzun = uzunAd(b)
    const cokBolgeli = uzun !== b.ad
    const fark = b.sandalye - b.sandalye2023
    const farkYazi = fark === 0 ? `2023'te de ${b.sandalye2023}` : `2023'te ${b.sandalye2023}; ${fark > 0 ? `${fark} artış` : `${-fark} azalış`}`
    const kardes = bolgeler.filter((x) => x.il === b.il && x.id !== b.id)
    const benzer = (b.benzer ?? []).map((id) => bolgeler.find((x) => x.id === id)).filter(Boolean)
    const bag = (x) => `<a href="${adres.bolgeYolu(x.id)}">${kac(uzunAd(x))}</a>`
    const kazanan23 = s23.satir.filter((s) => s.vekil > 0).map((s) => `${AD_2023[s.id]} ${s.vekil}`).join(', ')
    const govde = `
<p class="ozet">${kac(b.ad)}${cokBolgeli ? ` (${kac(uzun)})` : ''} seçim bölgesi bir sonraki genel seçimde <b>${b.sandalye} milletvekili</b> seçecek (${farkYazi}). ${kac(tarih)} anket ortalamasıyla tahmini dağılım: <b>${kac(dagilimYazi(t))}</b>.</p>
<h2>Bugün seçim yapılsa: tahmin</h2>
<div class="kaydir"><table>
<thead><tr><th scope="col">Parti</th><th scope="col">Tahmini oy</th><th scope="col">Olası aralık (%90)</th><th scope="col">Milletvekili</th></tr></thead>
<tbody>${t
      .map(
        (s) =>
          `<tr><th scope="row">${kutu(renk(s.id))}${kac(ad(s.id))}</th><td>${yuzde(s.pay)}</td><td>${aralik(s.alt, s.ust)}</td><td><b>${s.vekil}</b></td></tr>`,
      )
      .join('')}</tbody>
</table></div>
<p class="not">Tahmini oy: bölgedeki oy payının 5.000 simülasyondaki ortancası (yurt dışı oyları dahil); aralık, simülasyonların %90'ının düştüğü bölge. Milletvekili sayıları 87 bölgeyi birlikte hesaplayan meclis tahmininden: aynı bölgede oyu yüksek parti daha az milletvekili almaz, sayılar ülke toplamlarıyla tutarlıdır. İttifak varsayımı: ${kac(sn.aciklama)}</p>
<h2>2023 seçim sonucu</h2>
<p>14 Mayıs 2023 milletvekili genel seçiminde ${kac(b.ad)} ${b.sandalye2023} milletvekili seçti: ${kac(kazanan23)}. Katılım ${yuzde(s23.katilim)}.</p>
<div class="kaydir"><table>
<thead><tr><th scope="col">Parti</th><th scope="col">Oy</th><th scope="col">Oy oranı</th><th scope="col">Milletvekili</th></tr></thead>
<tbody>${s23.satir
      .map(
        (s) =>
          `<tr><th scope="row">${kutu(renk(RENK_2023[s.id] ?? s.id))}${kac(AD_2023[s.id] ?? s.id)}</th><td>${sayi(s.oy)}</td><td>${yuzde(s.oy / s23.gecerli)}</td><td><b>${s.vekil}</b></td></tr>`,
      )
      .join('')}</tbody>
</table></div>
<p class="not">Yurt içi geçerli oylar (YSK). Milletvekili dağılımında yurt dışı oyları da bölgelere geçerli oyları oranında eklenir (298 sayılı Kanun md. 94/B); Yeşil Sol Parti bugünkü DEM Parti'nin 2023'teki listesidir.</p>
${cokBolgeli && kardes.length ? `<h2>${kac(b.ilAd)}'nin öbür seçim bölgeleri</h2><p>${kardes.map(bag).join(' · ')}</p>` : ''}
${benzer.length ? `<h2>Benzer seçim bölgeleri</h2><p>${benzer.map(bag).join(' · ')}</p>` : ''}
${dugme('bolge', 'Haritada ve meclis tahmininde gör')}
<p class="not"><a href="${adres.BOLGELER_YOLU}">Bütün seçim bölgeleri</a> · <a href="${adres.ANKETLER_YOLU}">Son seçim anketleri</a></p>`
    yaz(
      `${yol.slice(1)}.html`,
      sayfa({
        yol,
        baslik: `${uzun} milletvekili dağılımı tahmini ve 2023 seçim sonuçları · Altıyüz`,
        aciklama: `${b.ad} seçim bölgesi ${b.sandalye} milletvekili seçecek. Son anket ortalamasıyla tahmini dağılım: ${dagilimYazi(t)}. 2023 sonucu: ${kazanan23}.`,
        h1: `${uzun} milletvekili dağılımı tahmini ve 2023 seçim sonuçları`,
        iz: [{ ad: 'Seçim bölgeleri', yol: adres.BOLGELER_YOLU }, { ad: b.ad, yol }],
        govde,
        secili: adres.BOLGELER_YOLU,
        tur: 'bolge',
      }),
    )
  })

  // ── /bolgeler
  const sirali = bolgeler.map((b, i) => ({ b, i })).sort((x, y) => x.b.ad.localeCompare(y.b.ad, 'tr'))
  const toplam = bolgeler.reduce((a, b) => a + b.sandalye, 0)
  const enCok = [...bolgeler].sort((a, b) => b.sandalye - a.sandalye).slice(0, 3)
  yaz(
    'bolgeler.html',
    sayfa({
      yol: adres.BOLGELER_YOLU,
      baslik: `Seçim bölgeleri ve milletvekili sayıları: 87 bölge, ${toplam} milletvekili · Altıyüz`,
      aciklama: `Türkiye'nin 87 seçim bölgesi, her bölgenin çıkaracağı milletvekili sayısı ve son anket ortalamasıyla tahmini milletvekili dağılımı. Bölgelerin 2023 seçim sonuçları.`,
      h1: 'Seçim bölgeleri ve milletvekili sayıları',
      iz: [{ ad: 'Seçim bölgeleri', yol: adres.BOLGELER_YOLU }],
      secili: adres.BOLGELER_YOLU,
      govde: `
<p class="ozet">Türkiye Büyük Millet Meclisi'nin ${toplam} milletvekili 87 seçim bölgesinden seçilir. En çok milletvekili çıkaran bölgeler ${enCok.map((b) => `${kac(b.ad)} (${b.sandalye})`).join(', ')}. Tabloda her bölgenin bir sonraki seçimdeki milletvekili sayısı ve ${kac(tarih)} anket ortalamasıyla tahmini dağılımı var; bölgeye tıklayınca oy tahmini ve 2023 sonucu açılır.</p>
<div class="kaydir"><table class="bolgeler">
<thead><tr><th scope="col">Seçim bölgesi</th><th scope="col">Milletvekili</th><th scope="col">2023</th><th scope="col">Tahmini dağılım</th></tr></thead>
<tbody>${sirali
        .map(
          ({ b, i }) =>
            `<tr><th scope="row"><a href="${adres.bolgeYolu(b.id)}">${kac(b.ad)}</a></th><td><b>${b.sandalye}</b></td><td>${b.sandalye2023}</td><td>${kac(dagilimYazi(tahmin[i]))}</td></tr>`,
        )
        .join('')}</tbody>
</table></div>
<p class="not">Milletvekili sayıları: YSK 2026/109 (ADNKS 31.12.2025). Tahmini dağılım, sitedeki meclis tahminiyle aynı hesaptan (varsayılan ittifak senaryosu).</p>
${dugme('bolgeler', 'Haritada ve meclis tahmininde gör')}`,
      tur: 'bolgeler',
    }),
  )

  // ── /anketler
  const ort = anketler.partiler
  const sira = Object.keys(ort).filter((p) => p !== 'diger').sort((a, b) => ort[b].ort - ort[a].ort)
  const sutun = [...sira, 'diger']
  const sirketAd = (q) => anketler.sirketler[q.sirket]?.ad ?? q.sirket
  const liste = [...anketler.anketler].sort((a, b) => b.bitis.localeCompare(a.bitis))
  const ortYazi = sira.slice(0, 6).map((p) => `${ad(p)} ${yuzde(ort[p].ort / 100)}`).join(', ')
  const degisim = (p) => {
    const f = ort[p].ort - ort[p].otuzGunOnce
    if (!Number.isFinite(f)) return '–'
    return Math.abs(f) < 0.05 ? '0,0' : `${f > 0 ? '+' : '−'}${sayi(Math.abs(f), 1)}`
  }
  yaz(
    'anketler.html',
    sayfa({
      yol: adres.ANKETLER_YOLU,
      baslik: `Son seçim anketleri ve anket ortalaması (${tarih}) · Altıyüz`,
      aciklama: `${anketler.anketSayisi} anketin ağırlıklı ortalaması, ${tarih}: ${ortYazi}. Bütün anketler tarih, şirket ve örneklemle; günde iki kez güncellenir.`,
      h1: 'Son seçim anketleri ve anket ortalaması',
      iz: [{ ad: 'Anketler', yol: adres.ANKETLER_YOLU }],
      secili: adres.ANKETLER_YOLU,
      govde: `
<p class="ozet">${kac(tarih)} itibarıyla ${anketler.sirketSayisi} şirketin ${anketler.anketSayisi} anketinin ağırlıklı ortalaması: <b>${kac(ortYazi)}</b>.</p>
<h2>Anket ortalaması</h2>
<div class="kaydir"><table>
<thead><tr><th scope="col">Parti</th><th scope="col">Ortalama</th><th scope="col">30 gün önce</th><th scope="col">Değişim (puan)</th></tr></thead>
<tbody>${sutun
        .map(
          (p) =>
            `<tr><th scope="row">${kutu(renk(p))}${kac(ad(p))}</th><td><b>${yuzde(ort[p].ort / 100)}</b></td><td>${Number.isFinite(ort[p].otuzGunOnce) ? yuzde(ort[p].otuzGunOnce / 100) : '–'}</td><td>${degisim(p)}</td></tr>`,
        )
        .join('')}</tbody>
</table></div>
<p class="not">Her anket, şirketin 2023 seçimindeki isabetine ve örneklem büyüklüğüne göre ağırlıklandırılır; şirketlerin bir partiyi sistematik olarak yüksek ya da düşük ölçmesi (ev etkisi) düzeltilir. Kararsızlar dağıtılmış oranlar. Bu ortalamanın meclise nasıl yansıdığı: <a href="/"${gecis('anketler', 'metin')}>meclis tahmini</a>, <a href="${adres.BOLGELER_YOLU}">seçim bölgeleri</a>.</p>
<h2>Bütün anketler</h2>
<p>Ortalamaya giren ${liste.length} anket, yeniden eskiye (${kac(tarihYaz(anketler.kirilma))} sonrası). Şirket adı anketin yayımlandığı yere bağlanır.</p>
<div class="kaydir"><table class="genis">
<thead><tr><th scope="col">Şirket</th><th scope="col">Bitiş</th><th scope="col">Örneklem</th>${sutun.map((p) => `<th scope="col">${kac(ad(p))}</th>`).join('')}</tr></thead>
<tbody>${liste
        .map((q) => {
          const ilk = sutun.reduce((e, p) => ((q.oylar[p] ?? -1) > (q.oylar[e] ?? -1) ? p : e), sutun[0])
          const sirket = q.url ? `<a href="${kac(q.url)}" rel="nofollow noopener">${kac(sirketAd(q))}</a>` : kac(sirketAd(q))
          return `<tr><th scope="row">${sirket}</th><td>${kac(kisaTarih(q.bitis))}</td><td>${q.orneklem ? sayi(q.orneklem) : '–'}</td>${sutun
            .map((p) => (q.oylar[p] === undefined ? '<td>–</td>' : `<td>${p === ilk ? '<b>' : ''}${sayi(q.oylar[p], 1)}${p === ilk ? '</b>' : ''}</td>`))
            .join('')}</tr>`
        })
        .join('')}</tbody>
</table></div>
${dugme('anketler', 'Bu ortalamayla meclis tahminini gör')}`,
      tur: 'anketler',
    }),
  )

  // ── sitemap.xml
  const adresler = ['/', ...yollar]
  fs.writeFileSync(
    path.join(DIST, 'sitemap.xml'),
    `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${adresler
      .map((y) => `  <url><loc>${site}${y}</loc><lastmod>${anketTarihi}</lastmod></url>`)
      .join('\n')}\n</urlset>\n`,
  )
  console.log(`sayfalar: ${yollar.length} sayfa (anketler, bölgeler, ${bolgeler.length} bölge), sitemap.xml ${adresler.length} adres`)
}
